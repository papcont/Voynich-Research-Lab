"""Pure E013 metric kernels. No I/O, data loading, RNG or experiment entry point."""
from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from math import fsum, log

_TOL = 1e-12


@dataclass(frozen=True)
class EndContrast:
    jsd_nats: float
    pooled_entropy_nats: float
    normalized: float | None


@dataclass(frozen=True)
class MatchedEnds:
    last: Counter[str]
    penultimate: Counter[str]
    eligible: int
    too_short: int
    invalid_end: int


def matched_ends(lines: Iterable[Sequence[str | None]]) -> MatchedEnds:
    """Count end pairs from already tokenized lines; never move past an invalid position."""
    last, penultimate = Counter(), Counter()
    eligible = too_short = invalid_end = 0
    for line in lines:
        if len(line) < 2:
            too_short += 1
            continue
        p, q = line[-1], line[-2]
        if not (isinstance(p, str) and p and isinstance(q, str) and q):
            invalid_end += 1
            continue
        last[p[-1]] += 1
        penultimate[q[-1]] += 1
        eligible += 1
    return MatchedEnds(last, penultimate, eligible, too_short, invalid_end)


def _validate(counts: Mapping[str, int]) -> None:
    for glyph, count in counts.items():
        if not isinstance(glyph, str) or len(glyph) != 1:
            raise ValueError("glyph must be a single code point")
        if type(count) is not int or count < 0:
            raise ValueError("counts must be nonnegative integers")


def _entropy(probs: Sequence[float]) -> float:
    return fsum(-p * log(p) for p in probs if p > 0)


def end_contrast(last: Mapping[str, int], other: Mapping[str, int]) -> EndContrast | None:
    """Equal-weight plug-in JSD (not historical I4), normalized by pooled entropy."""
    _validate(last)
    _validate(other)
    a, b = sum(last.values()), sum(other.values())
    if not a or not b:
        return None
    alphabet = sorted(set(last) | set(other))
    p = tuple(last.get(g, 0) / a for g in alphabet)
    q = tuple(other.get(g, 0) / b for g in alphabet)
    h = _entropy(tuple((x + y) / 2 for x, y in zip(p, q)))
    if h == 0:
        return EndContrast(0.0, 0.0, None)
    jsd = h - (_entropy(p) + _entropy(q)) / 2
    normalized = jsd / h
    if jsd < -_TOL or not -_TOL <= normalized <= 1 + _TOL:
        raise ArithmeticError("JSD or normalized contrast outside its mathematical bounds")
    return EndContrast(max(0.0, jsd), h, min(1.0, max(0.0, normalized)))
