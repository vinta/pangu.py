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
        pytest.param("中+" + "a-b+" * 10_000, id="compound-words-and-pluses"),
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


def test_leave_text_that_holds_an_internal_placeholder_as_written():
    # Synthetic input, one line per placeholder. Each line also holds the content that restoring would copy into it
    assert space_text("用`Hadoop`工程師\ue000BACKTICK_CONTENT_0\ue001") == "用`Hadoop`工程師\ue000BACKTICK_CONTENT_0\ue001"
    assert space_text('用<b class="a">工程師\ue002HTML_TAG_PLACEHOLDER_0\ue003') == '用<b class="a">工程師\ue002HTML_TAG_PLACEHOLDER_0\ue003'
    assert space_text("用<div>工程師\ue004HTML_TAG_MENTION_0\ue005") == "用<div>工程師\ue004HTML_TAG_MENTION_0\ue005"
    assert space_text("用'工程師'Hadoop\ue006SINGLE_QUOTE_CJK_PLACEHOLDER_0\ue007") == "用'工程師'Hadoop\ue006SINGLE_QUOTE_CJK_PLACEHOLDER_0\ue007"
    assert space_text("用GPT-5工程師\ue008COMPOUND_WORD_PLACEHOLDER_0\ue009") == "用GPT-5工程師\ue008COMPOUND_WORD_PLACEHOLDER_0\ue009"
    assert space_text("用https://a.b 工程師\ue00aHTTP_URL_PLACEHOLDER_0\ue00b") == "用https://a.b 工程師\ue00aHTTP_URL_PLACEHOLDER_0\ue00b"


def test_space_text_that_holds_other_private_use_characters():
    # Synthetic input, private use characters as an icon font has them
    assert space_text("\ue000聽說Hadoop工程師") == "\ue000聽說 Hadoop 工程師"
    assert space_text("\ue000A1\ue001聽說Hadoop工程師") == "\ue000A1\ue001聽說 Hadoop 工程師"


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
