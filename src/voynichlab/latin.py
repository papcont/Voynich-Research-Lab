"""Hypothesis-neutral extraction of Latin control texts (E008b).

- Perseus TEI (e.g. Pliny, Naturalis Historia): running text of selected
  book divs. Critical apparatus (<note>), headings (<head>) and bibliographic
  elements (<bibl>) are dropped, and their tails kept.
- CoNLL-U (Universal Dependencies): the FORM of every word line (integer
  IDs only; multiword ranges and empty nodes skipped), in file order.

Normalization (identical for both): ligatures æ/œ -> ae/oe, Unicode NFKD, combining marks removed,
lowercased, tokens = maximal runs of a-z. Line-break hyphenation "-\\n" is
joined first (TEI only). No source text is written to the repository.
"""
from __future__ import annotations

import re
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable

SKIP_TAGS = {"note", "head", "bibl"}
_TOKEN = re.compile(r"[a-z]+")
_LIGATURES = {"æ": "ae", "Æ": "ae", "œ": "oe", "Œ": "oe"}


def normalize_tokens(text: str) -> list[str]:
    t = "".join(_LIGATURES.get(ch, ch) for ch in text)
    t = unicodedata.normalize("NFKD", t)
    t = "".join(ch for ch in t if not unicodedata.combining(ch)).lower()
    return _TOKEN.findall(t)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _walk(el, out: list[str]) -> None:
    if _local(el.tag) in SKIP_TAGS:
        if el.tail:
            out.append(el.tail)
        return
    if el.text:
        out.append(el.text)
    for ch in el:
        _walk(ch, out)
    if el.tail:
        out.append(el.tail)


def tei_book_tokens(path: str | Path, books: Iterable[int]) -> list[str]:
    want = {str(b) for b in books}
    root = ET.parse(str(path)).getroot()
    tokens: list[str] = []
    for div in root.iter():
        if _local(div.tag) != "div":
            continue
        if div.get("subtype") == "book" and div.get("n") in want:
            parts: list[str] = []
            for ch in div:  # the div's own tail is outside the book
                _walk(ch, parts)
            text = "".join(parts).replace("-\n", "")
            tokens.extend(normalize_tokens(text))
    return tokens


def conllu_tokens(path: str | Path) -> list[str]:
    tokens: list[str] = []
    with Path(path).open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip() or line.startswith("#"):
                continue
            cols = line.split("\t")
            if len(cols) < 2 or not cols[0].isdigit():
                continue
            tokens.extend(normalize_tokens(cols[1]))
    return tokens


def pour_into_layout(tokens: list[str], layout: dict[str, list[int]], start: int = 0):
    """Fill folio->line token counts with consecutive tokens. Returns (text, next_index)."""
    out: dict[str, list[list[str]]] = {}
    i = start
    for f, ns in layout.items():
        lines = []
        for n in ns:
            if i + n > len(tokens):
                raise ValueError("not enough tokens to fill layout")
            lines.append(tokens[i:i + n])
            i += n
        out[f] = lines
    return out, i
