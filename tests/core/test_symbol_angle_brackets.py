from pangu import space_text


def test_handle_symbols_as_angle_brackets():
    assert space_text("前面<中文123漢字>後面") == "前面 <中文 123 漢字> 後面"
    assert space_text("前面<中文123>後面") == "前面 <中文 123> 後面"
    assert space_text("前面<123漢字>後面") == "前面 <123 漢字> 後面"
    assert space_text("前面<中文123> tail") == "前面 <中文 123> tail"
    assert space_text("head <中文123漢字>後面") == "head <中文 123 漢字> 後面"
    assert space_text("head <中文123漢字> tail") == "head <中文 123 漢字> tail"


def test_handle_symbols_as_html_tags():
    assert space_text("<p>一行文本</p>") == "<p>一行文本</p>"
    assert space_text("<p>文字<strong>加粗</strong></p>") == "<p>文字<strong>加粗</strong></p>"
    assert space_text("<div>測試<span>內容</span>結束</div>") == "<div>測試<span>內容</span>結束</div>"
    assert space_text('<a href="#">連結</a>') == '<a href="#">連結</a>'
    assert space_text('<img src="test.jpg" alt="測試圖片">') == '<img src="test.jpg" alt="測試圖片">'

    # Attribute values stay intact in either quote style
    assert space_text('<input value="測試123">') == '<input value="測試123">'
    assert space_text("<input value='測試123'>") == "<input value='測試123'>"
    assert space_text("<div data-title='測試123'>") == "<div data-title='測試123'>"
    assert space_text("""<input value='say "測試123"'>""") == """<input value='say "測試123"'>"""

    # Multiple tags
    assert space_text("<p>第一段</p><p>第二段</p>") == "<p>第一段</p><p>第二段</p>"
    assert space_text("<h1>標題</h1><p>內容</p>") == "<h1>標題</h1><p>內容</p>"

    # Nested tags
    assert space_text("<div><p>嵌套<strong>測試</strong></p></div>") == "<div><p>嵌套<strong>測試</strong></p></div>"

    # <br> or <hr> must stay untouched
    assert space_text("文字<br>換行") == "文字<br>換行"
    assert space_text("文字<br />換行") == "文字<br />換行"
    assert space_text("第一段<hr>第二段") == "第一段<hr>第二段"
    assert space_text("第一段<hr />第二段") == "第一段<hr />第二段"

    # Real-world markup stays untouched
    assert space_text("<ul><li>第一項</li><li>第二項</li></ul>") == "<ul><li>第一項</li><li>第二項</li></ul>"
    assert space_text("<button disabled>送出表單</button>") == "<button disabled>送出表單</button>"
    assert space_text('<img src="photo.jpg">上面是圖片') == '<img src="photo.jpg">上面是圖片'

    assert (
        space_text("<attackOnJava>那一天，人類終於回想起了，曾經一度被XML所支配的恐懼</attackOnJava> <!-- 進擊的Java -->")
        == "<attackOnJava>那一天，人類終於回想起了，曾經一度被 XML 所支配的恐懼</attackOnJava> <!-- 進擊的 Java -->"
    )


def test_keep_fragment_links_and_targets_intact():
    page = """<a href="guide.html#路線A">查看A線</a><h2 id='路線A'>路線A</h2>"""
    spaced = """<a href="guide.html#路線A">查看 A 線</a><h2 id='路線A'>路線 A</h2>"""
    assert space_text(page) == spaced
    assert space_text(spaced) == spaced


def test_space_text_only_outside_html_tags():
    assert space_text('<p title="查閱https://example.org/map">查閱https://example.org/map</p>') == '<p title="查閱https://example.org/map">查閱 https://example.org/map</p>'
    assert space_text("<trail-map data-label='路線A&amp;B'>開啟GPS地圖</trail-map>") == "<trail-map data-label='路線A&amp;B'>開啟 GPS 地圖</trail-map>"


def test_handle_symbols_as_tag_mention():
    assert space_text("在這裡插入一個<div>標籤") == "在這裡插入一個 <div> 標籤"
    assert space_text("型別是List<String>的容器") == "型別是 List<String> 的容器"
    assert space_text("把文字包在<span>裡面") == "把文字包在 <span> 裡面"
    assert space_text("每個<li>代表一個列表項目") == "每個 <li> 代表一個列表項目"
    assert space_text("用<table>排版是過時的做法") == "用 <table> 排版是過時的做法"
    assert space_text("HTML的<head>放的是metadata") == "HTML 的 <head> 放的是 metadata"
    assert space_text("<html>是整份文件的根元素") == "<html> 是整份文件的根元素"
    assert space_text("這裡放<Spinner />元件") == "這裡放 <Spinner /> 元件"
    assert space_text("請用<trail-map>標籤") == "請用 <trail-map> 標籤"
    assert space_text("步道<trail-map>查閱GPS圖</trail-map>詳情") == "步道<trail-map>查閱 GPS 圖</trail-map>詳情"

    # Generic type parameters read as tag mentions too
    assert space_text("回傳Promise<string>就好") == "回傳 Promise<string> 就好"
    assert space_text("用Vec<u8>儲存位元組") == "用 Vec<u8> 儲存位元組"
    assert space_text("先引入<iostream>標頭檔") == "先引入 <iostream> 標頭檔"

    # A mention next to real markup: only the mention is spaced
    assert space_text("<p>用<code>標記程式碼</p>") == "<p>用 <code> 標記程式碼</p>"
