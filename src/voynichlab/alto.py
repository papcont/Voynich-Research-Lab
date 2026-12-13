"""Hypothesis-neutral reader for line-level ALTO ground truth (E012).

Population rule:
- lines whose TextBlock tag LABEL starts with "MainZone";
- and whose TextLine tag is "DefaultLine", or which carry no line tag.

Text of a line = the CONTENT of its String elements, joined by spaces.

Tokenisation is identical for every corpus:
- Unicode NFD, so each combining mark (for example an abbreviation tilde)
  is one glyph;
- every character of Unicode category P* (punctuation), N* (digits),
  Z* or C* becomes a space;
- tokens are the whitespace-separated runs, with leading combining marks
  stripped;
- case is kept.

Line-final hyphens are punctuation and are therefore removed. The word
fragment stays, as it is on the page.
"""
from __future__ import annotations

import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path


def _loc(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def tokens_of(text: str) -> list[str]:
    s = unicodedata.normalize("NFD", text)
    s = "".join(" " if unicodedata.category(ch)[0] in "PNZC" else ch for ch in s)
    out = []
    for t in s.split():
        i = 0
        while i < len(t) and unicodedata.combining(t[i]):
            i += 1
        t = t[i:]
        if t:
            out.append(t)
    return out


def page_lines(path: str | Path) -> tuple[list[list[str]], list[str]]:
    """Return (token lines, raw line strings) for the main-text lines of one ALTO page."""
    root = ET.parse(str(path)).getroot()
    tags = {e.get("ID"): e.get("LABEL") for e in root.iter() if _loc(e.tag) == "OtherTag"}
    lines, raw = [], []
    for b in root.iter():
        if _loc(b.tag) != "TextBlock":
            continue
        bl = tags.get((b.get("TAGREFS") or "").split(" ")[0], "")
        if not (bl or "").startswith("MainZone"):
            continue
        for ln in b.iter():
            if _loc(ln.tag) != "TextLine":
                continue
            lt = tags.get((ln.get("TAGREFS") or "").split(" ")[0])
            if lt not in (None, "DefaultLine"):
                continue
            s = " ".join(x.get("CONTENT", "") for x in ln.iter() if _loc(x.tag) == "String")
            toks = tokens_of(s)
            if toks:
                lines.append(toks)
                raw.append(s)
    return lines, raw
