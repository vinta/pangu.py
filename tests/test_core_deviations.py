import time

import pytest

from pangu import _core, space_text


def test_name_suffix_max_length_covers_every_listed_name():
    parser = pytest.importorskip("re._parser")  # private CPython module, Python 3.11+
    assert parser.parse(_core.NAME_SUFFIX).getwidth()[1] <= _core.NAME_SUFFIX_MAX_LENGTH


def test_space_attribute_values_that_hold_hidden_content():
    # A URL or backtick content is already a placeholder when space_text() reaches the attribute value that holds it
    assert space_text('<a title="用`x`測試A">中</a>') == '<a title="用 `x` 測試 A">中</a>'
    assert space_text('<a href="https://a.b/c" title="用https://a.b 測試A">中</a>') == '<a href="https://a.b/c" title="用 https://a.b 測試 A">中</a>'


def test_take_linear_time_on_a_long_word_in_a_tag():
    # Synthetic input
    started_at = time.perf_counter()
    space_text("中<a " + "x" * 100_000 + ">")
    assert time.perf_counter() - started_at < 2
