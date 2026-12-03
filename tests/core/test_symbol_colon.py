import pytest

from pangu import space_text


def test_handle_symbol_as_label():
    assert space_text("前面:後面") == "前面: 後面"
    assert space_text("前面:I have no idea後面") == "前面: I have no idea 後面"
    assert space_text("電話:123456789") == "電話: 123456789"
    assert space_text("壞處:DYK質量可能無人檢查") == "壞處: DYK 質量可能無人檢查"
    assert space_text("補充:Pektiong老師表示大遠百附近") == "補充: Pektiong 老師表示大遠百附近"

    # DO NOT change if already spacing
    assert space_text("前面 : 後面") == "前面 : 後面"
    assert space_text("前面: 後面") == "前面: 後面"
    assert space_text("前面 :後面") == "前面 :後面"
    assert space_text("前面: I have no idea後面") == "前面: I have no idea 後面"


# FIXME: A parenthesis that closes on the same line opens a parenthetical
@pytest.mark.xfail(strict=True, reason="FIXME: it.fails upstream")
def test_handle_symbol_as_label_before_parenthetical():
    assert space_text("求證某個編輯在蘇煥智頁面的摘要表示:(正確台文寫法)，這個表述是否正確") == "求證某個編輯在蘇煥智頁面的摘要表示: (正確台文寫法)，這個表述是否正確"
    assert space_text("綜合有五點意見值得參考:(1)在全球化的趨勢下，保持和發揚中華文化") == "綜合有五點意見值得參考: (1) 在全球化的趨勢下，保持和發揚中華文化"
    assert space_text("最好不要翻成毙敌数:(1)body count包括非軍事中的") == "最好不要翻成毙敌数: (1) body count 包括非軍事中的"


def test_handle_symbol_as_emoticon():
    assert space_text("前面:)後面") == "前面 :) 後面"
    assert space_text("他只回一個:)就已讀了") == "他只回一個 :) 就已讀了"
    assert space_text("呵呵没事就会上来逛逛:)") == "呵呵没事就会上来逛逛 :)"
    assert space_text("如果你愿意的话，可以动手写:)。") == "如果你愿意的话，可以动手写 :)。"
    assert space_text("我也碰到同样的问题:(") == "我也碰到同样的问题 :("
    assert space_text("郁闷的是这些办法都不行:(我先寄希望于别写有这两个子的条目") == "郁闷的是这些办法都不行 :( 我先寄希望于别写有这两个子的条目"
    assert space_text("我想只維持一個中文版本的維基百科已經是共識了:-)現在所謂的繁簡問題") == "我想只維持一個中文版本的維基百科已經是共識了 :-) 現在所謂的繁簡問題"
    assert space_text("他傳了一個:P給我") == "他傳了一個 :P 給我"
    assert space_text("下次到花蓮辦吧:P") == "下次到花蓮辦吧 :P"
    assert space_text("很喜欢这里:p。") == "很喜欢这里 :p。"
    assert space_text("12/10，地點都可以:D。") == "12/10，地點都可以 :D。"

    # DO NOT change if already spacing
    assert space_text("關於 MozTW 社群的回饋我也有興趣知道 :)") == "關於 MozTW 社群的回饋我也有興趣知道 :)"

    # A parenthesis that closes on the same line starts a parenthetical
    assert space_text("最好不要翻成毙敌数:(1)body count包括非軍事中的") == "最好不要翻成毙敌数:(1) body count 包括非軍事中的"


# FIXME: But rare cases, I suppose?
@pytest.mark.xfail(strict=True, reason="FIXME: it.fails upstream")
def test_handle_symbol_as_separator():
    assert space_text("前面:後面:再後面") == "前面:後面:再後面"
    assert space_text("前面:後面:再後面:更後面") == "前面:後面:再後面:更後面"
    assert space_text("前面:後面:再後面:更後面:超後面") == "前面:後面:再後面:更後面:超後面"
