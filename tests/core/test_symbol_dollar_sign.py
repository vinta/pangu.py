import pytest

from pangu import space_text


def test_handle_symbol():
    assert space_text("前面$後面") == "前面 $ 後面"
    assert space_text("前面 $ 後面") == "前面 $ 後面"
    assert space_text("前面$100後面") == "前面 $100 後面"


# https://symbl.cc/en/unicode-table/#currency-symbols
def test_handle_currency_symbols():
    # https://zh.wikivoyage.org/wiki/%E5%B7%B4%E9%BB%8E
    assert space_text("地鐵及區域快鐵：每趟€2.55") == "地鐵及區域快鐵：每趟 €2.55"
    assert space_text("公車及輕軌：每趟€2.05") == "公車及輕軌：每趟 €2.05"
    assert space_text("每十分鐘一班車，單程票價是€10。") == "每十分鐘一班車，單程票價是 €10。"

    # https://zh.wikivoyage.org/wiki/%E9%A6%96%E5%B0%94
    assert space_text("成人₩ 700") == "成人 ₩ 700"

    # https://zh.wikivoyage.org/wiki/%E8%80%81%E6%8C%9D
    assert space_text("泰國฿10 ≈ 7,000基普") == "泰國 ฿10 ≈ 7,000 基普"

    # https://zh.wikivoyage.org/wiki/%E6%9B%BC%E5%BD%BB%E6%96%AF%E7%89%B9
    assert space_text("票價於£1起跳，且必須在官網線上預訂。") == "票價於 £1 起跳，且必須在官網線上預訂。"

    # https://zh.wikivoyage.org/wiki/%E5%A5%88%E8%89%AF
    assert space_text("行程需要80-90分鐘，費用為¥980。") == "行程需要 80-90 分鐘，費用為 ¥980。"

    # https://zh.wikipedia.org/wiki/%E8%B4%A7%E5%B8%81%E7%AC%A6%E5%8F%B7
    assert space_text("如果国内没有传统标准，那么默认把€放在金额前面。") == "如果国内没有传统标准，那么默认把 € 放在金额前面。"


@pytest.mark.parametrize("symbol", ["$", "¢", "£", "¤", "¥", "฿", *(chr(code_point) for code_point in range(0x20A0, 0x20D0))])
def test_currency_symbol_cjk_boundaries(symbol):
    assert space_text(f"中文{symbol}") == f"中文 {symbol}"
    assert space_text(f"{symbol}中文") == f"{symbol} 中文"
    assert space_text(f"中文{symbol}中文") == f"中文 {symbol} 中文"
    assert space_text(f"中文 {symbol} 中文") == f"中文 {symbol} 中文"
    assert space_text(f"中文\u00a0{symbol}\u00a0中文") == f"中文\u00a0{symbol}\u00a0中文"
    assert space_text(f"price{symbol}10 中文") == f"price{symbol}10 中文"


@pytest.mark.parametrize("symbol", ["＄", "￥", "￦"])
def test_full_width_currency_symbols_stay_tight(symbol):
    assert space_text(f"中文{symbol}中文") == f"中文{symbol}中文"
