"""E012 — line-preserving natural-language controls (frozen PLAN.md).

Imports E011 run.py, and through it E008 run.py, unchanged.

Run:      python experiments/E012_line_preserving_natural_controls/run.py
Selftest: python experiments/E012_line_preserving_natural_controls/run.py --selftest
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import platform
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from voynichlab.alto import page_lines  # noqa: E402

_spec = importlib.util.spec_from_file_location("e011run", ROOT / "experiments/E011_calibrated_selfcitation_line_end/run.py")
E11 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E11)
E8 = E11.E8

CORPORA = {"LAT": "CREMMA-Medieval-LAT", "FRO": "cremma-medieval"}
MANIFEST = {"LAT": (242, "416e12f7865ff933c2a9808e9ff58d08b10920aea77e16b145ae700637875f67"),
            "FRO": (558, "48e6213b9daa3a5d6798c3ce1b35d0d87d7273ab076fca5a2213815d1fbab429")}
TARGET_TOKENS = 25564
GEN_SEEDS = tuple(20261320 + s for s in range(5))
BOOT_SEED = 20261325
B = 2000
ITEMS = ("I1_EDGE_MI", "I3_LINE_START_JSD", "I4_LINE_END_JSD", "I5_LEN_MEAN", "I6_EXACT_REPEAT", "I7_NEAR_REPEAT")
ALPHA_SC = 0.05 / len(ITEMS)
ALPHA_H = 0.05 / 4
ENTRANTS = ("G0_bag", "G1_2", "G1_2E", "G5_calibrated_selfcitation_closure")
THRESH = {"I4_LINE_END_JSD": 0.0322 / 2, "I3_LINE_START_JSD": 0.0505 / 2}
HYPHENS = ("-", "⸗", "=", "¬")


def h(s):
    return int(hashlib.sha256(s.encode()).hexdigest(), 16)


def manifest(base):
    rows = sorted(f"{p.relative_to(base).as_posix()}\t{E8.git_blob_sha1(p.read_bytes())}\n" for p in base.rglob("*.xml"))
    return len(rows), hashlib.sha256("".join(rows).encode()).hexdigest()


def load_pages(name, choco=True):
    base = ROOT / "data/raw/htr" / name
    pages, raws = {}, {}
    for p in sorted(base.rglob("*.xml")):
        if (".chocomufin." in p.name) != choco:
            continue
        rel = p.relative_to(base).as_posix()  # amendment 001: unique page id
        pid = rel[: -len(".chocomufin.xml")] if choco else rel[: -len(".xml")]
        lines, raw = page_lines(p)
        if lines:
            assert pid not in pages, pid
            pages[pid], raws[pid] = lines, raw
    return pages, raws


def sample(corpus, pages):
    order = sorted(pages, key=lambda pid: (h(f"E012:{corpus}:{pid}"), pid))
    chosen, n = [], 0
    for pid in order:
        if n >= TARGET_TOKENS:
            break
        chosen.append(pid)
        n += sum(len(x) for x in pages[pid])
    return sorted(chosen), n


def arms(folios):
    tr = [f for f in folios if h(f"E012-SPLIT:{f}") % 5 in (3, 4)]
    ev = [f for f in folios if h(f"E012-SPLIT:{f}") % 5 not in (3, 4)]
    return tr, ev


def point_items(text):
    folios = sorted(text)
    rows = E8.folio_counts(text, folios)
    arr = E8.to_arrays(rows, E8.categories([rows]))
    return {k: float(v[0]) for k, v in E8.items_from(arr, np.ones((1, len(folios)))).items()}


def compare(corpus_L):
    trf, evf = arms(sorted(corpus_L))
    train = {f: corpus_L[f] for f in trf}
    real = {f: corpus_L[f] for f in evf}
    layout = {f: [len(ln) for ln in real[f]] for f in evf}
    closure = E11.Closure()
    closure.fit(train)
    makers = {"G0_bag": lambda: E8.G0(), "G1_2": lambda: E8.G1(2),
              "G1_2E": lambda: E11.WithClosure(E8.G1(2), closure),
              "G5_calibrated_selfcitation_closure": lambda: E11.G5(closure)}
    gens, cal = {}, None
    for e in ENTRANTS:
        g = makers[e]()
        g.fit(train)
        if e.startswith("G5"):
            cal = g.calibration
        reps = []
        for seed in GEN_SEEDS:
            out = g.generate(layout, np.random.default_rng(seed))
            assert all([len(x) for x in out[f]] == layout[f] for f in evf)
            reps.append(out)
        gens[e] = reps
    real_rows = E8.folio_counts(real, evf)
    train_rows = E8.folio_counts(train, trf)
    gen_rows = {e: [E8.folio_counts(r, evf) for r in v] for e, v in gens.items()}
    cats = E8.categories([real_rows, train_rows] + [r for v in gen_rows.values() for r in v])
    real_arr, train_arr = E8.to_arrays(real_rows, cats), E8.to_arrays(train_rows, cats)
    gen_arr = {e: [E8.to_arrays(r, cats) for r in v] for e, v in gen_rows.items()}
    F = len(evf)
    one = np.ones((1, F))
    rng = np.random.default_rng(BOOT_SEED)
    draws = rng.integers(0, F, size=(B, F))
    W = np.stack([np.bincount(d, minlength=F) for d in draws]).astype(float)
    real_pt = {k: float(v[0]) for k, v in E8.items_from(real_arr, one).items()}
    train_pt = {k: float(v[0]) for k, v in E8.items_from(train_arr, np.ones((1, len(trf)))).items()}
    real_bs = E8.items_from(real_arr, W)
    gen_pt = {e: [E8.items_from(a, one) for a in v] for e, v in gen_arr.items()}
    gen_bs = {e: [E8.items_from(a, W) for a in v] for e, v in gen_arr.items()}
    lo_q, hi_q = 100 * ALPHA_SC / 2, 100 * (1 - ALPHA_SC / 2)
    out = {"train_folios": len(trf), "eval_folios": F, "train_tokens": sum(len(x) for v in train.values() for x in v),
           "eval_tokens": sum(sum(v) for v in layout.values()), "eval_lines": sum(len(v) for v in layout.values()),
           "alpha": ALPHA_SC, "g5_calibration": cal, "real_ci_H": {}, "items": {}}
    for k in ("I3_LINE_START_JSD", "I4_LINE_END_JSD"):
        x = real_bs[k][np.isfinite(real_bs[k])]
        out["real_ci_H"][k] = [float(np.percentile(x, 100 * ALPHA_H / 2)),
                               float(np.percentile(x, 100 * (1 - ALPHA_H / 2))), int(B - len(x))]
    for k in ITEMS:
        c_ref = train_pt[k] - real_pt[k]
        rec = {"real": real_pt[k], "train_real": train_pt[k], "C_ref": c_ref, "entrants": {}}
        for e in ENTRANTS:
            pts = [float(p[k][0]) for p in gen_pt[e]]
            gen_undef = any(math.isnan(x) for x in pts)
            if gen_undef or math.isnan(real_pt[k]):
                rec["entrants"][e] = {"gen_undefined": gen_undef, "D": None, "ci": [None, None], "discarded": None,
                                      "unstable": False, "gen_mean": None,
                                      "fail": bool(gen_undef and not math.isnan(real_pt[k]))}
                continue
            D = float(np.mean(pts)) - real_pt[k]
            d_b = np.mean(np.stack([b[k] for b in gen_bs[e]]), axis=0) - real_bs[k]
            ok = np.isfinite(d_b)
            disc = int((~ok).sum())
            unstable = disc > E8.UNSTABLE_FRAC * B
            lo, hi = float(np.percentile(d_b[ok], lo_q)), float(np.percentile(d_b[ok], hi_q))
            fail = bool(((lo > 0) or (hi < 0)) and abs(D) > abs(c_ref)) and not unstable
            rec["entrants"][e] = {"gen_mean": float(np.mean(pts)), "gen_reps": pts, "D": D, "ci": [lo, hi],
                                  "discarded": disc, "unstable": bool(unstable), "gen_undefined": False, "fail": fail}
        out["items"][k] = rec
    verdicts = {}
    for e in ENTRANTS:
        fails = [k for k in ITEMS if out["items"][k]["entrants"][e]["fail"]]
        verdicts[e] = {"verdict": "REJECTED" if fails else "NOT_REJECTED", "failed_items": fails}
    out["verdicts"] = verdicts
    g5 = verdicts["G5_calibrated_selfcitation_closure"]["verdict"] == "REJECTED"
    g0 = verdicts["G0_bag"]["verdict"] == "REJECTED"
    out["label"] = "SPECIFIC" if g5 else ("UNDERPOWERED" if not g0 else "NOT_SPECIFIC")
    out["line_effect_tests"] = {}
    for k, thr in THRESH.items():
        lo, hi, _ = out["real_ci_H"][k]
        out["line_effect_tests"][k] = {"value": real_pt[k], "threshold": thr, "ci": [lo, hi],
                                       "passes": bool(real_pt[k] >= thr and (lo > 0 or hi < 0))}
    return out


def tri(flags):
    return "SUPPORTED" if all(flags) else ("FALSIFIED" if not any(flags) else "MIXED")


def descriptives(text, raws, pages_full, pages_orig, sel):
    trf, evf = arms(sel)
    ev = {f: text[f] for f in evf}
    last_final, last_other = Counter(), Counter()
    for lines in ev.values():
        for ln in lines:
            for i, t in enumerate(ln):
                (last_final if i == len(ln) - 1 else last_other)[t[-1]] += 1

    def H(c):
        n = sum(c.values())
        return -sum(v / n * math.log(v / n) for v in c.values() if v)
    n_lines = sum(len(raws[f]) for f in sel)
    hyph = sum(1 for f in sel for s in raws[f] if s.rstrip().endswith(HYPHENS))
    full = point_items(pages_full)
    orig_sel = {f: pages_orig[f] for f in sel if f in pages_orig}
    orig = point_items({f: orig_sel[f] for f in evf if f in orig_sel})
    return {"hyphen_final_line_fraction": hyph / n_lines,
            "eval_last_glyph_entropy_nats": {"line_final": H(last_final), "non_final": H(last_other)},
            "full_corpus_I3_I4": {k: full[k] for k in ("I3_LINE_START_JSD", "I4_LINE_END_JSD")},
            "original_version_eval_I3_I4": {k: orig[k] for k in ("I3_LINE_START_JSD", "I4_LINE_END_JSD")},
            "original_version_pages_matched": len(orig_sel)}


def selftest():
    rng = np.random.default_rng(11)
    vocab = ["dominus", "et", "in", "quia", "deus", "spiritus", "sanctus", "gloria", "tibi", "qui"]
    pages = {f"p{i:03d}": [[vocab[int(rng.integers(len(vocab)))] for _ in range(int(rng.integers(3, 9)))]
                           for _ in range(int(rng.integers(8, 20)))] for i in range(60)}
    sel, n = sample("LAT", pages)
    assert n >= min(TARGET_TOKENS, sum(len(x) for v in pages.values() for x in v)) or len(sel) == len(pages)
    tr, ev = arms(sel)
    assert set(tr) | set(ev) == set(sel) and not set(tr) & set(ev)
    res = compare({f: pages[f] for f in sel})
    assert set(res["verdicts"]) == set(ENTRANTS) and res["label"] in ("SPECIFIC", "UNDERPOWERED", "NOT_SPECIFIC")
    assert tri([True, True]) == "SUPPORTED" and tri([False, False]) == "FALSIFIED" and tri([True, False]) == "MIXED"
    print("E012 run.selftest OK (synthetic only)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    if ap.parse_args().selftest:
        selftest()
        return 0
    per, src = {}, {}
    for c, name in CORPORA.items():
        base = ROOT / "data/raw/htr" / name
        if manifest(base) != MANIFEST[c]:
            raise SystemExit(f"{name} manifest mismatch")
        pages, raws = load_pages(name, choco=True)
        pages_orig, _ = load_pages(name, choco=False)
        sel, ntok = sample(c, pages)
        text = {f: pages[f] for f in sel}
        res = compare(text)
        res["descriptive"] = descriptives(text, raws, pages, pages_orig, sel)
        per[c] = res
        src[c] = {"dataset": name, "manifest": list(MANIFEST[c]), "pages_total": len(pages),
                  "pages_sampled": len(sel), "tokens_sampled": ntok,
                  "glyph_inventory_sampled": len({ch for f in sel for ln in pages[f] for t in ln for ch in t})}
        print(c, res["label"], {e: v["failed_items"] for e, v in res["verdicts"].items()},
              {k: (round(v["value"], 4), [round(x, 4) for x in v["ci"]], v["passes"])
               for k, v in res["line_effect_tests"].items()}, flush=True)
    hyp = {
        "H019": tri([per[c]["line_effect_tests"]["I4_LINE_END_JSD"]["passes"] for c in CORPORA]),
        "H020": tri([per[c]["line_effect_tests"]["I3_LINE_START_JSD"]["passes"] for c in CORPORA]),
        "H021": tri([per[c]["items"]["I4_LINE_END_JSD"]["entrants"]["G1_2"]["fail"] for c in CORPORA]),
    }
    labs = [per[c]["label"] for c in CORPORA]
    hyp["H022"] = ("SUPPORTED" if all(x == "SPECIFIC" for x in labs) else
                   "FALSIFIED" if all(x == "NOT_SPECIFIC" for x in labs) else
                   "INCONCLUSIVE" if "UNDERPOWERED" in labs else "MIXED")
    out = {"experiment_id": "E012", "evidence_class": "FROZEN_CONTROL",
           "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "code_commit_at_run": E8.head(),
           "sources": src, "reused_code": {"E008_run": "c1529a4", "E011_run": "15c935f"},
           "items": list(ITEMS), "entrants": list(ENTRANTS), "alpha_scorecard": ALPHA_SC, "alpha_line_tests": ALPHA_H,
           "thresholds": THRESH, "seeds": {"generation": list(GEN_SEEDS), "bootstrap": BOOT_SEED, "B": B,
                                           "calibration": list(E11.CAL_SEEDS)},
           "software": {"python": platform.python_version(), "numpy": np.__version__},
           "hypotheses": hyp, "corpora": per}
    E8.jdump(EXP / "results.json", out)
    print(json.dumps(hyp, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
