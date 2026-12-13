from voynichlab.alto import page_lines, tokens_of

ALTO = """<?xml version="1.0" encoding="UTF-8"?>
<alto xmlns="http://www.loc.gov/standards/alto/ns-v4#"><Tags>
<OtherTag ID="B1" LABEL="MainZone"/><OtherTag ID="B2" LABEL="MarginTextZone"/>
<OtherTag ID="L1" LABEL="DefaultLine"/><OtherTag ID="L2" LABEL="HeadingLine"/></Tags>
<Layout><Page><PrintSpace>
<TextBlock TAGREFS="B1"><TextLine TAGREFS="L2"><String CONTENT="Incipit"/></TextLine>
<TextLine TAGREFS="L1"><String CONTENT="Gloria tibi dñe.qui natus"/></TextLine>
<TextLine TAGREFS="L1"><String CONTENT="sancto spiri-"/></TextLine>
<TextLine><String CONTENT="tu 12 ."/></TextLine></TextBlock>
<TextBlock TAGREFS="B2"><TextLine TAGREFS="L1"><String CONTENT="nota"/></TextLine></TextBlock>
</PrintSpace></Page></Layout></alto>"""


def test_tokens():
    t = tokens_of("dñe.qui 3 a̾")
    assert [len(x) for x in t] == [4, 3, 2] and t[1] == "qui"


def test_page_lines(tmp_path):
    p = tmp_path / "p.xml"
    p.write_text(ALTO, encoding="utf-8")
    lines, raw = page_lines(p)
    assert len(lines) == 3 and lines[1] == ["sancto", "spiri"] and lines[2] == ["tu"]
    assert lines[0][:2] == ["Gloria", "tibi"] and raw[1].endswith("-")
