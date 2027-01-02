import io
import os
import subprocess
import sys

import pytest

from pangu import __version__, cli

# CJK CJK A A A in Big5, which is not valid UTF-8
BIG5_BYTES = b"\xa4\xa4\xa4\xe5abc"


def _run_cli(*args, stdin, **env):
    # a real process, because how stdin is decoded depends on the interpreter's locale setup
    return subprocess.run([sys.executable, "-m", "pangu", *args], input=stdin, capture_output=True, env={**os.environ, **env}, check=False)


class _TtyStringIO(io.StringIO):
    def isatty(self):
        return True


# Ported from pangu.js tests/node/cli.test.ts
def test_handle_help_message_display(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli(["--help"])
    assert excinfo.value.code == 0
    output = capsys.readouterr().out
    assert "usage: pangu" in output
    assert "Paranoid text spacing" in output
    assert f"pangu.py v{__version__} --" in output
    # the stdin behavior note lives in the help epilog, not the README
    assert "argument wins over piped stdin" in output


def test_handle_text_from_command_line(capsys):
    assert cli(["-t", "你從什麼時候開始產生了我沒使用Monkey Patch的錯覺？"]) == 0
    assert capsys.readouterr().out.strip() == "你從什麼時候開始產生了我沒使用 Monkey Patch 的錯覺？"


def test_handle_file_content(tmp_path, capsys):
    temp_file = tmp_path / "temp_test.txt"
    temp_file.write_text("老婆餅裡面沒有老婆，JavaScript裡面也沒有Java", encoding="utf-8")
    assert cli(["-f", str(temp_file)]) == 0
    assert capsys.readouterr().out.strip() == "老婆餅裡面沒有老婆，JavaScript 裡面也沒有 Java"


def test_file_mode_preserves_eof_newlines_exactly(tmp_path, capsys):
    # File mode only does spacing: no newline appended, the file's own EOF newlines (zero, one, or many) pass through untouched
    no_eof = tmp_path / "no-eof.txt"
    no_eof.write_bytes("中文abc".encode())
    assert cli(["-f", str(no_eof)]) == 0
    assert capsys.readouterr().out == "中文 abc"

    one_newline = tmp_path / "one-newline.txt"
    one_newline.write_bytes("中文abc\n".encode())
    assert cli(["-f", str(one_newline)]) == 0
    assert capsys.readouterr().out == "中文 abc\n"

    two_newlines = tmp_path / "two-newlines.txt"
    two_newlines.write_bytes("中文abc\n\n".encode())
    assert cli(["-f", str(two_newlines)]) == 0
    assert capsys.readouterr().out == "中文 abc\n\n"


def test_file_mode_preserves_line_endings_on_redirected_windows_stdout(tmp_path, monkeypatch):
    path = tmp_path / "mixed.txt"
    path.write_bytes("中文abc\r\n中文def\n中文ghi\r\n".encode())
    output = io.BytesIO()
    with io.TextIOWrapper(output, encoding="utf-8", newline="\r\n") as stdout:
        monkeypatch.setattr(sys, "stdout", stdout)
        assert cli(["-f", str(path)]) == 0
        stdout.flush()
        assert output.getvalue() == "中文 abc\r\n中文 def\n中文 ghi\r\n".encode()


def test_handle_text_by_default(capsys):
    assert cli(["中文abc"]) == 0
    assert capsys.readouterr().out.strip() == "中文 abc"


def test_handle_version(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli(["--version"])
    assert excinfo.value.code == 0
    # self-identifying so users can tell pangu.py from pangu.js when both are installed
    assert capsys.readouterr().out.strip() == f"pangu.py {__version__}"


def test_check_proper_spacing_exits_zero(capsys):
    assert cli(["-c", "中文 abc"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_check_improper_spacing_exits_one_with_corrected_on_stderr(capsys):
    assert cli(["-c", "中文abc"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "Corrected: 中文 abc\n"


# Stdin behavior, same rules as the pangu.js CLI since its v9.1
def test_stdin_is_used_when_no_argument(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("中文abc"))
    assert cli([]) == 0
    assert capsys.readouterr().out == "中文 abc\n"


def test_stdin_composes_with_text_flag(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("測試CLI參數\n"))
    assert cli(["-t"]) == 0
    assert capsys.readouterr().out == "測試 CLI 參數\n"


def test_dash_argument_always_means_stdin(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("老婆餅裡面沒有老婆\n"))
    assert cli(["-"]) == 0
    assert capsys.readouterr().out == "老婆餅裡面沒有老婆\n"


def test_preserve_line_structure_of_multiline_stdin(monkeypatch, capsys):
    # print() restores the one trailing newline that reading stdin dropped, so piped input passes through byte for byte
    monkeypatch.setattr(sys, "stdin", io.StringIO("第一行有bug\n第二行有Java\n"))
    assert cli([]) == 0
    assert capsys.readouterr().out == "第一行有 bug\n第二行有 Java\n"


def test_argument_wins_over_piped_stdin(monkeypatch, capsys):
    # v5 behavior change from v4 (stdin used to win): the rule pangu.js#309 adopts
    monkeypatch.setattr(sys, "stdin", io.StringIO("stdin中文abc"))
    assert cli(["-t", "引數中文abc"]) == 0
    assert capsys.readouterr().out == "引數中文 abc\n"


def test_check_composes_with_stdin(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("中文abc"))
    assert cli(["-c"]) == 1
    assert capsys.readouterr().err == "Corrected: 中文 abc\n"

    monkeypatch.setattr(sys, "stdin", io.StringIO("中文 abc"))
    assert cli(["-c"]) == 0


def test_file_mode_dash_reads_stdin(monkeypatch, capsys):
    # -f - is the conventional spelling for "the file is stdin" (cf. tar -f -)
    monkeypatch.setattr(sys, "stdin", io.StringIO("老婆餅裡面沒有老婆，JavaScript裡面也沒有Java\n"))
    assert cli(["-f", "-"]) == 0
    assert capsys.readouterr().out == "老婆餅裡面沒有老婆，JavaScript 裡面也沒有 Java\n"


def test_reject_file_flag_without_path_even_when_piped(monkeypatch, capsys):
    # a missing path is a usage error instead of a stdin fallback
    monkeypatch.setattr(sys, "stdin", io.StringIO("/some/path.txt"))
    with pytest.raises(SystemExit) as excinfo:
        cli(["-f"])
    assert excinfo.value.code == 2
    assert "argument --file: expected a file path" in capsys.readouterr().err


def test_reject_file_flag_with_empty_path_without_crashing(monkeypatch, capsys):
    # an empty string is what -f "$EMPTY_VAR" expands to: a missing path, not a file to open
    monkeypatch.setattr(sys, "stdin", io.StringIO("中文abc"))
    with pytest.raises(SystemExit) as excinfo:
        cli(["-f", ""])
    assert excinfo.value.code == 2
    err = capsys.readouterr().err
    assert "argument --file: expected a file path" in err
    assert "Traceback" not in err


def test_no_input_on_a_tty_is_a_usage_error(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", _TtyStringIO())
    with pytest.raises(SystemExit) as excinfo:
        cli([])
    assert excinfo.value.code == 2
    assert "usage: pangu" in capsys.readouterr().err


def test_mutually_exclusive_modes_are_a_usage_error():
    with pytest.raises(SystemExit) as excinfo:
        cli(["-t", "-f", "x"])
    assert excinfo.value.code == 2


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        cli(["-f", str(tmp_path / "no-such-file.txt")])


def test_preserve_a_leading_bom_of_stdin():
    result = _run_cli(stdin="\ufeff與PM戰鬥的人\n".encode(), PYTHONIOENCODING="utf-8")
    assert result.returncode == 0
    assert result.stdout.decode().splitlines() == ["\ufeff與 PM 戰鬥的人"]


def test_report_a_file_that_is_not_utf8_in_one_line_naming_the_path(tmp_path, capsys):
    path = tmp_path / "big5.txt"
    path.write_bytes(BIG5_BYTES)
    assert cli(["-f", str(path)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("pangu: error: 'utf-8' codec can't decode")
    assert captured.err.endswith(f": {str(path)!r}\n")
    assert captured.err.count("\n") == 1


@pytest.mark.parametrize("args", [[], ["-"], ["-t"], ["-c"], ["-f", "-"]])
@pytest.mark.parametrize("encoding", ["utf-8:surrogateescape", "latin-1"])
def test_report_stdin_that_is_not_utf8_in_one_line(args, encoding):
    # surrogateescape is what UTF-8 mode gives stdin; latin-1 stands in for a locale that can decode any byte
    result = _run_cli(*args, stdin=BIG5_BYTES, PYTHONIOENCODING=encoding)
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr.startswith(b"pangu: error: 'utf-8' codec can't decode")
    assert result.stderr.decode().splitlines()[0].endswith(": <stdin>")
    assert result.stderr.count(b"\n") == 1


@pytest.mark.parametrize("encoding", ["cp1252", "cp1252:replace", "latin-1", "ascii"])
def test_utf8_stdin_is_printed_as_utf8_whatever_the_locale(encoding):
    result = _run_cli(stdin="中文abc\n".encode(), PYTHONIOENCODING=encoding)
    assert result.returncode == 0
    assert result.stdout.decode().splitlines() == ["中文 abc"]
    assert result.stderr == b""

    result = _run_cli("-c", stdin="中文abc\n".encode(), PYTHONIOENCODING=encoding)
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr.decode().splitlines() == ["Corrected: 中文 abc"]


@pytest.mark.parametrize("encoding", ["cp950", "cp1252"])
def test_file_is_printed_as_utf8_whatever_the_locale(tmp_path, encoding):
    path = tmp_path / "input.txt"
    path.write_bytes("中文abc".encode())
    result = _run_cli("-f", str(path), stdin=b"", PYTHONIOENCODING=encoding)
    assert result.returncode == 0
    assert result.stdout == "中文 abc".encode()
    assert result.stderr == b""


def test_text_argument_after_the_caller_read_part_of_stdin():
    script = "import sys, pangu; sys.stdin.readline(); sys.exit(pangu.cli(sys.argv[1:]))"
    result = subprocess.run([sys.executable, "-c", script, "中文abc"], input=b"A\nB\n", capture_output=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, check=False)
    assert result.returncode == 0
    assert result.stdout.decode().splitlines() == ["中文 abc"]


def test_broken_pipe_does_not_stack_trace(tmp_path):
    # `pangu -f big.txt | head` must not stack-trace: force a real SIGPIPE with
    # output far larger than the OS pipe buffer
    big_file = tmp_path / "big.txt"
    big_file.write_text("中文abc\n" * 100_000, encoding="utf-8")
    script = f'"{sys.executable}" -m pangu -f "{big_file}" | head -c 8'
    result = subprocess.run(["sh", "-c", script], capture_output=True, text=True, check=False)
    assert result.returncode == 0
    assert "Traceback" not in result.stderr
