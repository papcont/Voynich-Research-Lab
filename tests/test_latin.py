from voynichlab.latin import conllu_tokens, normalize_tokens, pour_into_layout, tei_book_tokens

TEI = """<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><div type="edition">
<div type="textpart" subtype="book" n="1"><head>LIBER I</head><p>Alpha</p></div>
<div type="textpart" subtype="book" n="2"><head>LIBER II</head>
<p>Herba<note place="x">herbae <hi>E</hi> v.</note> est vir-
tus, Rosa et Æsculapius 12.</p></div>
</div></body></text></TEI>"""


def test_normalize():
    assert normalize_tokens("Æsculapius, rosä 12 et") == ["aesculapius", "rosa", "et"]


def test_tei_books(tmp_path):
    p = tmp_path / "t.xml"
    p.write_text(TEI, encoding="utf-8")
    assert tei_book_tokens(p, [2]) == ["herba", "est", "virtus", "rosa", "et", "aesculapius"]
    assert tei_book_tokens(p, [1]) == ["alpha"]


def test_conllu(tmp_path):
    p = tmp_path / "t.conllu"
    p.write_text("# sent_id = 1\n1\tDeus\tdeus\n2-3\tnobiscum\t_\n2\tnobis\t_\n3\tcum\t_\n4\t.\t.\n\n", encoding="utf-8")
    assert conllu_tokens(p) == ["deus", "nobis", "cum"]


def test_pour():
    text, nxt = pour_into_layout(list("abcdefg"), {"f1r": [2, 1], "f1v": [3]})
    assert text == {"f1r": [["a", "b"], ["c"]], "f1v": [["d", "e", "f"]]} and nxt == 6
