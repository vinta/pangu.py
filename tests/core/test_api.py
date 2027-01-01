import time

import pytest

from pangu import has_proper_spacing, space_text


# spaceText()
def test_space_text():
    assert space_text("聽說Hadoop工程師睡不著的時候都會MapReduce羊") == "聽說 Hadoop 工程師睡不著的時候都會 MapReduce 羊"

    assert space_text("遇到了一個問題，決定用 thread 來解決，嗯，在現有我兩個問了題") == "遇到了一個問題，決定用 thread 來解決，嗯，在現有我兩個問了題"


# Synthetic input. The limit sits far from both sides: linear matching takes well under 400 ms on each line, slower matching takes over 5 seconds
@pytest.mark.parametrize(
    "text",
    [
        # Punctuation and closing parentheses after a URL
        pytest.param("中https://a" + ")" * 100_000, id="url-closing-parentheses"),
        pytest.param("中https://a" + "." * 100_000 + "a", id="url-dots"),
        pytest.param("中https://a" + ".)" * 50_000, id="url-dots-and-closing-parentheses"),
        # Punctuation
        pytest.param("中" + ";" * 100_000, id="semicolons"),
        pytest.param("中" + "." * 100_000, id="dots"),
        # Unclosed tags
        pytest.param("中<a" + " " * 100_000, id="unclosed-tag-spaces"),
        pytest.param("中" + "<a " * 100_000, id="unclosed-tags"),
        # Letters and compound words
        pytest.param("中" + "a" * 100_000, id="letters"),
        pytest.param("中 " + "a" * 50_000 + "-" + "a" * 50_000 + "_", id="compound-word"),
        pytest.param("中+" + "a-b+" * 25_000, id="compound-words-and-pluses"),
        # File paths
        pytest.param("中 " + "/home" * 20_000, id="absolute-file-path"),
        pytest.param("中 " + "src/" * 25_000, id="relative-file-path"),
        # Spaces after a quote or a bracket. The short runs catch cubic matching, which already takes seconds there, and 30,000 spaces catch quadratic matching
        pytest.param('中"' + " " * 1_500, id="straight-quote-spaces-short"),
        pytest.param("中”" + " " * 2_500, id="curly-quote-spaces-short"),
        pytest.param('中"' + " " * 30_000, id="straight-quote-spaces"),
        pytest.param("中”" + " " * 30_000, id="curly-quote-spaces"),
        pytest.param('中"a' + " " * 100_000 + 'a"', id="spaces-in-straight-quotes"),
        pytest.param("中”a" + " " * 100_000 + "a”", id="spaces-in-curly-quotes"),
        pytest.param("中a(" + " " * 100_000, id="bracket-spaces"),
        pytest.param("中(a" + " " * 100_000 + "a)", id="spaces-in-brackets"),
    ],
)
def test_take_linear_time_on_a_long_run(text):
    started_at = time.perf_counter()
    space_text(text)
    assert time.perf_counter() - started_at < 2


def test_space_text_is_idempotent():
    # Formatter contract: a second pass never changes the output, so format-then-check always passes
    for text in ['"字+"', '"字|"', '你好"字+"世界', '多行"字+"\n下行"字|"', "聽說Hadoop工程師睡不著的時候都會MapReduce羊"]:
        once = space_text(text)
        assert space_text(once) == once
        assert has_proper_spacing(once) is True


# hasProperSpacing()
def test_detect_proper_spacing():
    assert has_proper_spacing("♫ 每條大街小巷，每個工程師的嘴裡，見面第一句話，就是不要在過年前 Deploy ♫") is True
    assert has_proper_spacing("♫每條大街小巷，每個工程師的嘴裡，見面第一句話，就是不要在過年前Deploy♫") is False
