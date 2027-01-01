"""Command-line interface: flag-parity with pangu.js (src/node/cli.ts), including its stdin rules.

Stdin rules, shared with the js CLI (the rules pangu.js issue #309 adopts): an explicit ``-`` always
means stdin — under ``-f`` too (cf. ``tar -f -``) — a missing argument falls back to stdin only when
input is piped, an explicit argument wins over piped stdin, and ``-c`` composes with stdin.

Files and stdin must be UTF-8: anything else is reported in one line with exit 1, never spaced.

Deliberate deviations from the js CLI, all user-facing:

- usage errors exit 2 (argparse convention) where js exits 1
"""

from __future__ import annotations

import argparse
import contextlib
import io
import os
import sys
from typing import TYPE_CHECKING, TextIO

from pangu._core import space_file, space_text

if TYPE_CHECKING:
    from collections.abc import Generator, Sequence

_DESCRIPTION = """
pangu.py v{version} -- Paranoid text spacing for good readability, to automatically insert whitespace between CJK and half-width characters (alphabetical letters, numerical digits and symbols).
"""

_EPILOG = """
notes:
  - an explicit argument wins over piped stdin; stdin is read only when no argument is given
  - an explicit - argument always means stdin
"""


def _build_parser() -> argparse.ArgumentParser:
    from pangu import __version__  # noqa: PLC0415 import-outside-top-level — the package root imports this module, so the top level would be circular

    parser = argparse.ArgumentParser(
        prog="pangu",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=_DESCRIPTION.format(version=__version__),
        epilog=_EPILOG,
    )
    # self-identifying so `pangu -v` disambiguates from pangu.js when both are installed
    parser.add_argument("-v", "--version", action="version", version=f"pangu.py {__version__}")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("-t", "--text", action="store_true", dest="is_text", help="treat the input as text (default)")
    mode.add_argument("-f", "--file", action="store_true", dest="is_file", help="treat the input as a file path (pass - to read from stdin)")
    mode.add_argument("-c", "--check", action="store_true", dest="is_check", help="check whether the input already has proper spacing (exit 0 if yes, 1 if no)")
    parser.add_argument("text_or_path", nargs="?", help="the text or file path to apply spacing; omit it to read stdin when input is piped")
    return parser


def _use_utf8_stdin() -> bool:
    # The locale picks the encoding otherwise: one that can decode any byte, or surrogateescape (the C and POSIX locales), would pass input that is not UTF-8 through silently
    if not isinstance(sys.stdin, io.TextIOWrapper):
        return False
    try:
        sys.stdin.reconfigure(encoding="utf-8", errors="strict")
    except io.UnsupportedOperation:
        # A caller that already read part of stdin has settled its encoding
        return False
    return True


@contextlib.contextmanager
def _utf8_output(stream: TextIO, *, enabled: bool) -> Generator[None]:
    # UTF-8 in, UTF-8 out: a legacy code page cannot print the CJK text that was just decoded. The stream belongs to the caller, so its encoding is put back
    if not (enabled and isinstance(stream, io.TextIOWrapper)):
        yield
        return
    encoding, errors = stream.encoding, stream.errors
    stream.reconfigure(encoding="utf-8", errors=errors)
    try:
        yield
    finally:
        stream.reconfigure(encoding=encoding, errors=errors)


def _report_decode_error(error: UnicodeDecodeError, source: str) -> int:
    print(f"pangu: error: {error}: {source}", file=sys.stderr)
    return 1


def _print_spacing(text: str, *, end: str = "\n", as_utf8: bool = False) -> int:
    try:
        with _utf8_output(sys.stdout, enabled=as_utf8):
            print(text, end=end)
    except BrokenPipeError:
        # `pangu -f big.txt | head` — point stdout at devnull so the interpreter's
        # shutdown flush does not raise a second time and stack-trace
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
        return 1
    return 0


def cli(argv: Sequence[str] | None = None) -> int:
    """Run the pangu CLI and return its exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.is_file and not args.text_or_path:
        # An empty string is what -f "$EMPTY_VAR" expands to, so it counts as a missing path rather than a file to open
        parser.error("argument --file: expected a file path")

    is_utf8_stdin = False
    if args.text_or_path == "-" or (args.text_or_path is None and not sys.stdin.isatty()):
        # An explicit - always means stdin, under -f too (cf. tar -f -): the text itself arrives on stdin, so there is no file to open
        # print() puts the trailing newline back, so dropping one here passes piped input through unchanged
        try:
            is_utf8_stdin = _use_utf8_stdin()
            source = sys.stdin.read()
        except UnicodeDecodeError as error:
            return _report_decode_error(error, "<stdin>")
        if source.endswith("\n"):
            source = source[:-1]
        is_file = False
    elif args.text_or_path is not None:
        source = args.text_or_path
        is_file = args.is_file
    else:
        parser.error("the following arguments are required: text_or_path (or pipe text via stdin)")

    try:
        new_text = space_file(source) if is_file else space_text(source)
    except UnicodeDecodeError as error:
        return _report_decode_error(error, repr(source))

    if args.is_check:
        if new_text == source:
            return 0
        with _utf8_output(sys.stderr, enabled=is_utf8_stdin):
            print(f"Corrected: {new_text}", file=sys.stderr)
        return 1

    # File mode only does spacing: the file's own EOF newlines (or lack of one) pass through untouched, so nothing extra is appended
    return _print_spacing(new_text, end="" if is_file else "\n", as_utf8=is_utf8_stdin)
