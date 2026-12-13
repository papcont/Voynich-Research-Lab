"""Independent validator for E012 results.json.

Imports no run.py and not voynichlab.alto. It:
- re-reads every ALTO page with its own parser and tokeniser;
- re-derives the page sample and the TRAIN/EVAL split;
- recomputes the real EVAL/TRAIN items with E008's independent `items()`;
- recomputes the I3/I4 hypothesis CIs from its own folio bootstrap (same seed);
- checks the FAIL arithmetic, verdicts, labels and H019-H022.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("e008val", ROOT / "experiments/E008_mechanism_competition/validate.py")
V8 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V8)

CORPORA = {"LAT": ("CREMMA-Medieval-LAT", 242, "416e12f7865ff933c2a9808e9ff58d08b10920aea77e16b145ae700637875f67"),
           "FRO": ("cremma-medieval", 558, "48e6213b9daa3a5d6798c3ce1b35d0d87d7273ab076fca5a2213815d1fbab429")}
ITEMS = ["I1_EDGE_MI", "I3_LINE_START_JSD", "I4_LINE_END_JSD", "I5_LEN_MEAN", "I6_EXACT_REPEAT", "I7_NEAR_REPEAT"]
ENTRANTS = ["G0_bag", "G1_2", "G1_2E", "G5_calibrated_selfcitation_closure"]
THR = {"I4_LINE_END_JSD": 0.0161, "I3_LINE_START_JSD": 0.02525}
errs: list[str] = []


def check(c, m):
    if not c:
        errs.append(m)


def close(a, b, tol=1e-9):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) < tol


def sha_int(s):
    return int.from_bytes(hashlib.sha256(s.encode("utf-8")).digest(), "big")


def blob(b):
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def toks(s):
    keep = []
    for ch in unicodedata.normalize("NFD", s):
        keep.append(ch if unicodedata.category(ch)[0] in "LMS" else " ")
    out = []
    for t in "".join(keep).split():
        t = t.lstrip("".join({c for c in t if unicodedata.combining(c)}))
        if t:
            out.append(t)
    return out


def read_page(path):
    root = ET.parse(path).getroot()
    lab = {}
    for e in root.iter():
        if e.tag.endswith("OtherTag"):
            lab[e.attrib.get("ID")] = e.attrib.get("LABEL") or ""
    lines = []
    for blk in root.iter():
        if not blk.tag.endswith("}TextBlock"):
            continue
        refs = blk.attrib.get("TAGREFS", "").split()
        if not (refs and lab.get(refs[0], "").startswith("MainZone")):
            continue
        for tl in blk.iter():
            if not tl.tag.endswith("}TextLine"):
                continue
            refs = tl.attrib.get("TAGREFS", "").split()
            if refs and lab.get(refs[0]) not in (None, "DefaultLine"):
                continue
            words = [s.attrib.get("CONTENT", "") for s in tl.iter() if s.tag.endswith("}String")]
            tk = toks(" ".join(words))
            if tk:
                lines.append(tk)
    return lines


def Hmm_rows(M):
    n = M.sum(axis=1)
    k = (M > 0).sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        p = np.where(M > 0, M / n[:, None], 1.0)
        H = -(np.where(M > 0, p * np.log(p), 0.0)).sum(axis=1) + (k - 1) / (2 * n)
    return H, n


def boot_jsd(ev, fl, which, W):
    cats = sorted({t[0] if which == "first" else t[-1] for f in fl for ln in ev[f] for t in ln})
    idx = {c: i for i, c in enumerate(cats)}
    A = np.zeros((len(fl), len(cats)))
    Bm = np.zeros((len(fl), len(cats)))
    for r, f in enumerate(fl):
        for ln in ev[f]:
            for i, t in enumerate(ln):
                g = t[0] if which == "first" else t[-1]
                pos = (i == 0) if which == "first" else (i == len(ln) - 1)
                (A if pos else Bm)[r, idx[g]] += 1
    a, b = W @ A, W @ Bm
    Ha, na = Hmm_rows(a)
    Hb, nb = Hmm_rows(b)
    Hab, _ = Hmm_rows(a + b)
    return Hab - (na * Ha + nb * Hb) / (na + nb)


def main():
    r = json.loads((EXP / "results.json").read_text(encoding="utf-8"))
    check(abs(r["alpha_scorecard"] - 0.05 / 6) < 1e-15, "alpha scorecard")
    check(abs(r["alpha_line_tests"] - 0.05 / 4) < 1e-15, "alpha line tests")
    check(r["seeds"]["generation"] == [20261320 + s for s in range(5)] and r["seeds"]["bootstrap"] == 20261325
          and r["seeds"]["B"] == 2000, "seeds")
    check(r["items"] == ITEMS and r["entrants"] == ENTRANTS, "items/entrants")
    passes = {"I3_LINE_START_JSD": [], "I4_LINE_END_JSD": []}
    g1fail, labels = [], []
    for c, (name, n_want, dig) in CORPORA.items():
        base = ROOT / "data/raw/htr" / name
        files = sorted(base.rglob("*.xml"))
        rows = sorted(f"{p.relative_to(base).as_posix()}\t{blob(p.read_bytes())}\n" for p in files)
        check((len(rows), hashlib.sha256("".join(rows).encode()).hexdigest()) == (n_want, dig), f"{c} manifest")
        pages = {}
        for p in files:
            if not p.name.endswith(".chocomufin.xml"):
                continue
            lines = read_page(p)
            if lines:
                pages[p.relative_to(base).as_posix()[: -len(".chocomufin.xml")]] = lines
        R = r["corpora"][c]
        S = r["sources"][c]
        check(S["pages_total"] == len(pages), f"{c} pages_total {S['pages_total']} vs {len(pages)}")
        sel, n = [], 0
        for pid in sorted(pages, key=lambda x: (sha_int(f"E012:{c}:{x}"), x)):
            if n >= 25564:
                break
            sel.append(pid)
            n += sum(map(len, pages[pid]))
        check(S["pages_sampled"] == len(sel) and S["tokens_sampled"] == n, f"{c} sample")
        tr = {f: pages[f] for f in sel if sha_int(f"E012-SPLIT:{f}") % 5 in (3, 4)}
        ev = {f: pages[f] for f in sel if sha_int(f"E012-SPLIT:{f}") % 5 not in (3, 4)}
        check(R["eval_folios"] == len(ev) and R["train_folios"] == len(tr), f"{c} split")
        check(R["eval_tokens"] == sum(len(l) for v in ev.values() for l in v), f"{c} eval tokens")
        check(R["train_tokens"] == sum(len(l) for v in tr.values() for l in v), f"{c} train tokens")
        check(R["eval_lines"] == sum(len(v) for v in ev.values()), f"{c} eval lines")
        ri, ti = V8.items(ev), V8.items(tr)
        for k in ITEMS:
            rec = R["items"][k]
            check(close(rec["real"], ri[k]), f"{c} {k} real {rec['real']} vs {ri[k]}")
            check(close(rec["train_real"], ti[k]), f"{c} {k} train")
            check(close(rec["C_ref"], ti[k] - ri[k]), f"{c} {k} C_ref")
            for e in ENTRANTS:
                x = rec["entrants"][e]
                if x["gen_undefined"]:
                    check(x["fail"] is True, f"{c} {k} {e} undefined must fail")
                    continue
                lo, hi = x["ci"]
                exp = ((lo > 0) or (hi < 0)) and abs(x["D"]) > abs(rec["C_ref"]) and not x["unstable"]
                check(x["fail"] == exp, f"{c} {k} {e} fail arithmetic")
                check(close(x["D"], x["gen_mean"] - rec["real"]), f"{c} {k} {e} D")
                check(close(x["gen_mean"], float(np.mean(x["gen_reps"]))), f"{c} {k} {e} gen mean")
                check(x["unstable"] == (x["discarded"] > 0.05 * 2000), f"{c} {k} {e} unstable")
        for e in ENTRANTS:
            fl = [k for k in ITEMS if R["items"][k]["entrants"][e]["fail"]]
            check(R["verdicts"][e]["failed_items"] == fl, f"{c} {e} failed list")
            check(R["verdicts"][e]["verdict"] == ("REJECTED" if fl else "NOT_REJECTED"), f"{c} {e} verdict")
        g5 = R["verdicts"]["G5_calibrated_selfcitation_closure"]["verdict"] == "REJECTED"
        g0 = R["verdicts"]["G0_bag"]["verdict"] == "REJECTED"
        lab = "SPECIFIC" if g5 else ("UNDERPOWERED" if not g0 else "NOT_SPECIFIC")
        check(R["label"] == lab, f"{c} label")
        labels.append(lab)
        g1fail.append(R["items"]["I4_LINE_END_JSD"]["entrants"]["G1_2"]["fail"])
        # independent bootstrap for the hypothesis CIs
        fl = sorted(ev)
        F = len(fl)
        draws = np.random.default_rng(20261325).integers(0, F, size=(2000, F))
        W = np.stack([np.bincount(d, minlength=F) for d in draws]).astype(float)
        for k, which in (("I3_LINE_START_JSD", "first"), ("I4_LINE_END_JSD", "last")):
            j = boot_jsd(ev, fl, which, W)
            j = j[np.isfinite(j)]
            lo, hi = np.percentile(j, 100 * 0.0125 / 2), np.percentile(j, 100 * (1 - 0.0125 / 2))
            got = R["line_effect_tests"][k]
            check(close(got["ci"][0], float(lo), 1e-8) and close(got["ci"][1], float(hi), 1e-8),
                  f"{c} {k} CI {got['ci']} vs {[lo, hi]}")
            check(close(got["value"], ri[k]), f"{c} {k} value")
            check(close(got["threshold"], THR[k], 1e-12), f"{c} {k} threshold")
            ok = ri[k] >= THR[k] and (lo > 0 or hi < 0)
            check(got["passes"] == ok, f"{c} {k} passes")
            passes[k].append(ok)

    def tri(x):
        return "SUPPORTED" if all(x) else ("FALSIFIED" if not any(x) else "MIXED")
    H = r["hypotheses"]
    check(H["H019"] == tri(passes["I4_LINE_END_JSD"]), "H019")
    check(H["H020"] == tri(passes["I3_LINE_START_JSD"]), "H020")
    check(H["H021"] == tri(g1fail), "H021")
    h22 = ("SUPPORTED" if all(x == "SPECIFIC" for x in labels) else
           "FALSIFIED" if all(x == "NOT_SPECIFIC" for x in labels) else
           "INCONCLUSIVE" if "UNDERPOWERED" in labels else "MIXED")
    check(H["H022"] == h22, "H022")
    if errs:
        print("FAIL")
        for e in errs:
            print(" -", e)
        return 1
    print("E012 validate: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
