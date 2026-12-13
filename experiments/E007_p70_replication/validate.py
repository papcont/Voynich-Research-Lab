"""Independent validator for E007 results.json.

Does NOT import run.py, voynichlab.p70 or voynichlab.mdl. It re-implements the
layer-A parser (regex) and the KT + char-escape coder from the frozen text, and
re-derives population, sigma, R1 headline values and the global prequential
bits/token of A0, P70, A2 and A3. Then it checks the gate arithmetic and the
outcome label against the reported numbers. Exits non-zero on any failure.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from voynichlab.ivtff import parse_ivtff, tokenize_surface  # noqa: E402  (hypothesis-neutral reader)

EXP = Path(__file__).resolve().parent
DATA = ROOT / "data" / "raw" / "ZL3b-n.txt"
EXPECTED_BLOB = "2a4533ab9bdfa85db9bad602d590978953055df1"
TOL = 1e-6

PFX = ["qo", "ch", "sh", "o", "y", "d", "s"]
GAL = ["ckh", "cth", "cph", "cfh", "k", "t", "p", "f"]
SUF = ["y", "edy", "ey", "eey", "eedy", "dy", "ody", "chy", "shy", "aiin", "ain", "iin", "n", "aiiin",
       "iiin", "oiin", "oiiin", "ol", "al", "l", "ar", "or", "r", "ir", "am", "m", "g", "he", "ee", "b",
       "ai", "a", "e", "s"]
RE_P = re.compile("^(" + "|".join(sorted(PFX, key=len, reverse=True)) + ")")
RE_G = re.compile("^(" + "|".join(sorted(GAL, key=len, reverse=True)) + ")")
SUF_BY_LEN = sorted(SUF, key=len, reverse=True)

errors: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        errors.append(msg)


def p70(t: str):
    m = RE_P.match(t)
    p = m.group(1) if m else ""
    r = t[len(p):]
    m = RE_G.match(r)
    g = m.group(1) if m else ""
    r = r[len(g):]
    s = next((x for x in SUF_BY_LEN if r.endswith(x)), "")
    return p, g, r[: len(r) - len(s)], s


def a2(t: str):
    s = next((x for x in SUF_BY_LEN if t.endswith(x)), "")
    return t[: len(t) - len(s)], s


def a3(t: str):
    return ("", t, "") if len(t) < 3 else (t[0], t[1:-1], t[-1])


def kt_bits(tokens, seg, sigma: int) -> float:
    lc = math.log2(sigma + 1)
    tab: dict = {}
    total = 0.0
    for t in tokens:
        sl = seg(t)
        for i, v in enumerate(sl):
            key = (i,) + tuple(sl[:i])
            st = tab.setdefault(key, [0, {}])
            n, cnt = st
            d = n + 0.5 * (len(cnt) + 1)
            if v in cnt:
                total += -math.log2((cnt[v] + 0.5) / d)
            else:
                total += -math.log2(0.5 / d) + (len(v) + 1) * lc
            cnt[v] = cnt.get(v, 0) + 1
            st[0] = n + 1
    return total


def H(c: Counter) -> float:
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def main() -> int:
    res = json.loads((EXP / "results.json").read_text(encoding="utf-8"))
    raw = DATA.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    check(blob == EXPECTED_BLOB, "source blob mismatch")
    check(res["source"]["git_blob_sha1"] == EXPECTED_BLOB, "results blob mismatch")

    fr = res["frozen"]
    check(fr["a8_seed"] == 20260907, "A8 seed changed")
    check(fr["margin_bpt"] == 0.05 and fr["fold_wins_needed"] == 4, "gate margins changed")
    check(fr["dev_folds"] == [0, 1, 2] and fr["holdout_folds"] == [3, 4], "split changed")
    check(fr["competitors"] == ["A1", "A2", "A3", "A5", "A6", "A7", "A8"], "competitor set changed")
    check("A4" in fr["deferred"] and "A4" not in res["models"], "A4 must stay deferred")

    # population (independent loop: running text = locus-type letters start with P)
    recs = []
    for line in parse_ivtff(DATA):
        loc = (line.locator or "").lstrip("@+*=&~/!")
        running = re.sub(r"[0-9]+$", "", loc).startswith("P")
        for tok in tokenize_surface(line.raw_text):
            if tok.value and not tok.uncertain:
                recs.append((line.folio, len(recs), tok.value, running))
    allN = len(recs)
    run = sorted([r for r in recs if r[3]], key=lambda r: (r[0], r[1]))
    toks = [r[2] for r in run]
    check(res["population"]["all_strict_tokens"] == allN, "all-strict count mismatch")
    check(res["population"]["running_text_strict_tokens"] == len(toks), "running count mismatch")
    sigma = sorted({c for t in toks for c in t})
    check(res["sigma"]["size"] == len(sigma) and res["sigma"]["chars"] == "".join(sigma), "sigma mismatch")
    nf = sum(int(hashlib.sha256(("E007:" + r[0].lower()).encode()).hexdigest(), 16) % 5 in (3, 4) for r in run)
    check(res["population"]["holdout_tokens"] == nf, "holdout token count mismatch")

    # R1 headline values
    parses = [p70(t) for t in toks]
    check(all("".join(p) == t for p, t in zip(parses, toks)), "independent parser not lossless")
    r1 = res["r1"]["primary_running_text"]
    n = len(parses)
    nondeg = 100 * sum(1 for p in parses if p[0] or p[1] or p[3]) / n
    empty = 100 * sum(1 for p in parses if p[2] == "") / n
    tot = H(Counter(parses))
    check(abs(r1["nondegenerate_pct"] - nondeg) < TOL, f"nondeg {r1['nondegenerate_pct']} vs {nondeg}")
    check(abs(r1["empty_core_pct"] - empty) < TOL, f"empty core {r1['empty_core_pct']} vs {empty}")
    check(abs(r1["total_chain_entropy_bits"] - tot) < TOL, f"total H {r1['total_chain_entropy_bits']} vs {tot}")
    check(abs(r1["chain_rule_residual_bits"]) < 1e-9, "chain-rule residual should be an identity (~0)")
    fail = nondeg < 85 or (not (42.7 <= empty <= 62.7) and not (9.311 <= tot <= 11.311))
    check(res["r1"]["decision"] == ("REPRODUCTION_FAILURE" if fail else "REPRODUCED"), "R1 decision mismatch")

    # independent prequential codelengths
    ind = {"A0": lambda t: (t,), "P70": p70, "A2": a2, "A3": a3}
    for m, seg in ind.items():
        bpt = kt_bits(toks, seg, len(sigma)) / len(toks)
        rep = res["models"][m]["data_bits_per_token"]
        check(abs(bpt - rep) < TOL, f"{m} bpt {rep} vs independent {bpt}")

    # gate arithmetic from reported numbers
    M = res["models"]
    bpt = {m: M[m]["data_bits_per_token"] for m in fr["gate_models"]}
    g = res["gates"]
    check(g["G2_beats_A0"]["pass"] == (bpt["A0"] - bpt["P70"] >= 0.05), "G2 arithmetic")
    g3 = True
    for c in fr["competitors"]:
        wins = sum(a < b for a, b in zip(M["P70"]["fold_scores"], M[c]["fold_scores"]))
        ok = (bpt[c] - bpt["P70"] >= 0.05) or wins >= 4
        check(g["G3_beats_competitors"]["detail"][c]["pass"] == ok, f"G3 arithmetic {c}")
        check(g["G3_beats_competitors"]["detail"][c]["fold_wins"] == wins, f"G3 wins {c}")
        g3 &= ok
    check(g["G3_beats_competitors"]["pass"] == g3, "G3 aggregate")
    check(g["G4_not_complexity_artefact"]["pass"] ==
          (M["P70"]["total_bits_per_token"] < M["A0"]["total_bits_per_token"]), "G4 arithmetic")
    for m in M:
        check(abs(M[m]["total_bits"] - M[m]["data_bits"] - M[m]["model_bits"]) < 1e-6, f"total bits {m}")
    major = sorted(s for s, v in res["sections"].items() if s != "?" and v["tokens"] >= 2000 and v["folios"] >= 8)
    check(g["G5_directional_stability"]["major_sections"] == major, "major sections rule")

    def lowest(sub):
        return all(sub["P70"] < sub[m] for m in fr["gate_models"] if m != "P70")

    g5 = all(lowest(res["currier"][L]["bpt"]) for L in ("A", "B")) and all(
        lowest(res["sections"][s]["bpt"]) for s in major) and bool(major)
    check(g["G5_directional_stability"]["pass"] == g5, "G5 arithmetic")
    allpass = all(g[k]["pass"] for k in g)
    expected = ("REPRODUCTION_FAILURE" if res["r1"]["decision"] == "REPRODUCTION_FAILURE"
                else "STRUCTURAL_SUPPORT" if allpass else "REPRODUCED_BUT_NOT_VALIDATED")
    check(res["outcome"] == expected, f"outcome {res['outcome']} vs expected {expected}")

    for m in M:
        for k in ("data_bits_per_token", "holdout_bits_per_token"):
            check(math.isfinite(M[m][k]) and M[m][k] > 0, f"non-finite {m}.{k}")
        check(len(M[m]["fold_scores"]) == 5, f"fold count {m}")

    if errors:
        print("E007 VALIDATION FAILED")
        for e in errors:
            print(" -", e)
        return 1
    print("E007 VALIDATION PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
