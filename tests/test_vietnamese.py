import unicodedata

from voynichlab.vietnamese import conllu_vi_tokens, glyph_tokens


def test_glyph_tokens():
    toks = glyph_tokens("Việt Nam, đồng_bào 2024 quốc")
    assert [unicodedata.normalize("NFC", t) for t in toks] == ["VIỆT", "NAM", "ĐỒNG", "BÀO", "QUỐC"]
    assert len(toks[0]) == 6  # V I E + circumflex + dot below + T
    assert all(not t.startswith("QO") for t in toks)


def test_conllu_vi(tmp_path):
    p = tmp_path / "t.conllu"
    p.write_text("# text = x\n1\thọc sinh\t_\n2\t.\t.\n3\tđi\t_\n\n", encoding="utf-8")
    assert len(conllu_vi_tokens([p])) == 3
