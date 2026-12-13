"""Hypothesis-neutral extraction of a Vietnamese natural-language control (E008d).

Source: UD_Vietnamese-VTB (CoNLL-U). The FORM of every integer-ID word line is
read in file order. Multi-syllable forms are split into syllables.

Normalization:
- lowercase, then Unicode NFD, so tone and vowel-quality diacritics become
  separate combining marks;
- a token is a maximal run that starts with a base letter (a-z or đ) and
  continues with base letters or combining marks (U+0300-U+036F);
- base letters are then upper-cased. Combining marks are kept, each as one
  glyph.

Each written diacritic therefore counts as one glyph. No source text is
written to the repository.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Iterable

_TOKEN = re.compile("[a-zđ][a-zđ̀-ͯ]*")


def glyph_tokens(text: str) -> list[str]:
    t = unicodedata.normalize("NFD", text.lower())
    return [m.upper() for m in _TOKEN.findall(t)]


def conllu_vi_tokens(paths: Iterable[str | Path]) -> list[str]:
    out: list[str] = []
    for path in paths:
        with Path(path).open(encoding="utf-8") as fh:
            for line in fh:
                cols = line.split("\t")
                if len(cols) >= 2 and cols[0].isdigit():
                    out.extend(glyph_tokens(cols[1]))
    return out
