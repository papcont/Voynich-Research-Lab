"""E008b — Latin specificity control for the E008/E011 scorecard (frozen PLAN.md).

Imports experiments/E008_mechanism_competition/run.py (items, generators) and
experiments/E011_calibrated_selfcitation_line_end/run.py (closure, G5) unchanged.
VMS ZL3b is used for the layout only (folios, lines, tokens per line).

Run:      python experiments/E008b_latin_specificity_control/run.py
Selftest: python experiments/E008b_latin_specificity_control/run.py --selftest
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from voynichlab.latin import conllu_tokens, pour_into_layout, tei_book_tokens  # noqa: E402


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E8 = _load("e008run", "experiments/E008_mechanism_competition/run.py")
E11 = _load("e011run", "experiments/E011_calibrated_selfcitation_line_end/run.py")

GEN_SEEDS = tuple(20261240 + s for s in range(5))
BOOT_SEED = 20261245
B = 2000
ALPHA_TOTAL = 0.05
ITEMS = ("I1_EDGE_MI", "I3_LINE_START_JSD", "I4_LINE_END_JSD", "I5_LEN_MEAN", "I6_EXACT_REPEAT", "I7_NEAR_REPEAT")
ALPHA = ALPHA_TOTAL / (len(ITEMS) * len(E8.LANGS))
ENTRANTS = ("G0_bag", "G1_2", "G3S_selfcitation_place_rules", "G1_2E", "G5_calibrated_selfcitation_closure")
PLINY_BOOKS = tuple(range(20, 28))
SOURCES = {
    "PLINY": (ROOT / "data/raw/phi0978.phi001.perseus-lat2.xml", "01c917eafaec4a75da3704c86c97274dee82bdbc"),
    "ITTB": (ROOT / "data/raw/la_ittb-ud-train.conllu", "710eb569fcc14184ad8340dfb0a92759b666275d"),
}


def extract(name):
    path, _ = SOURCES[name]
    return tei_book_tokens(path, PLINY_BOOKS) if name == "PLINY" else conllu_tokens(path)


def pour(tokens, vms):
    """A layout then B layout, all folios in sorted order, consecutive tokens from index 0."""
    out, i = {}, 0
    for L in E8.LANGS:
        layout = {f: [len(ln) for ln in vms[L][f]] for f in sorted(vms[L])}
        out[L], i = pour_into_layout(tokens, layout, i)
    return out, i


def compare(corpus_L, alpha):
    trf, evf = E11.arms(corpus_L)
    train = {f: corpus_L[f] for f in trf}
    real = {f: corpus_L[f] for f in evf}
    layout = {f: [len(ln) for ln in real[f]] for f in evf}
    closure = E11.Closure()
    closure.fit(train)
    makers = {
        "G0_bag": lambda: E8.G0(),
        "G1_2": lambda: E8.G1(2),
        "G3S_selfcitation_place_rules": lambda: E8.G3(True),
        "G1_2E": lambda: E11.WithClosure(E8.G1(2), closure),
        "G5_calibrated_selfcitation_closure": lambda: E11.G5(closure),
    }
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

    lo_q, hi_q = 100 * alpha / 2, 100 * (1 - alpha / 2)
    out = {"train_folios": len(trf), "eval_folios": F, "train_tokens": sum(len(x) for v in train.values() for x in v),
           "eval_lines": sum(len(v) for v in layout.values()), "eval_tokens": sum(sum(v) for v in layout.values()),
           "alpha": alpha, "real": {k: real_pt[k] for k in ITEMS}, "train_real": {k: train_pt[k] for k in ITEMS},
           "excluded_item_I2_real_descriptive": real_pt["I2_EDGE_Y_QO"],
           "g5_calibration": cal, "items": {}}
    for k in ITEMS:
        c_ref = train_pt[k] - real_pt[k]
        rec = {"real": real_pt[k], "train_real": train_pt[k], "C_ref": c_ref,
               "real_undefined": math.isnan(real_pt[k]), "entrants": {}}
        for e in ENTRANTS:
            pts = [float(p[k][0]) for p in gen_pt[e]]
            gen_undef = any(math.isnan(x) for x in pts)
            if gen_undef or math.isnan(real_pt[k]):
                rec["entrants"][e] = {"gen_undefined": gen_undef, "D": None, "ci": [None, None],
                                      "discarded": None, "unstable": False, "gen_mean": None,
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
                                  "discarded": disc, "unstable": bool(unstable), "gen_undefined": False,
                                  "fail": fail}
        out["items"][k] = rec
    return out


def label(verdicts):
    if verdicts["G5_calibrated_selfcitation_closure"]["verdict"] == "REJECTED":
        return "SPECIFIC"
    if verdicts["G0_bag"]["verdict"] == "NOT_REJECTED":
        return "UNDERPOWERED"
    return "NOT_SPECIFIC"


def h015(labels):
    a, b = labels["PLINY"], labels["ITTB"]
    if "UNDERPOWERED" in (a, b):
        return "INCONCLUSIVE"
    if a == b == "SPECIFIC":
        return "SUPPORTED"
    if a == b == "NOT_SPECIFIC":
        return "FALSIFIED"
    return "MIXED"


def analyse_corpus(text):
    per = {L: compare(text[L], ALPHA) for L in E8.LANGS}
    verdicts = {}
    for e in ENTRANTS:
        fails = [[L, k] for L in E8.LANGS for k in ITEMS if per[L]["items"][k]["entrants"][e]["fail"]]
        verdicts[e] = {"verdict": "REJECTED" if fails else "NOT_REJECTED", "failed_pairs": fails,
                       "n_failed": len(fails), "n_pairs": len(ITEMS) * len(E8.LANGS)}
    return {"verdicts": verdicts, "label": label(verdicts), "per_layout": per}


def selftest():
    assert len(ITEMS) * len(E8.LANGS) == 12 and abs(ALPHA - 0.05 / 12) < 1e-15
    v = lambda g5, g0: {"G5_calibrated_selfcitation_closure": {"verdict": g5}, "G0_bag": {"verdict": g0}}  # noqa: E731
    assert label(v("REJECTED", "NOT_REJECTED")) == "SPECIFIC"
    assert label(v("NOT_REJECTED", "NOT_REJECTED")) == "UNDERPOWERED"
    assert label(v("NOT_REJECTED", "REJECTED")) == "NOT_SPECIFIC"
    assert h015({"PLINY": "NOT_SPECIFIC", "ITTB": "NOT_SPECIFIC"}) == "FALSIFIED"
    assert h015({"PLINY": "SPECIFIC", "ITTB": "SPECIFIC"}) == "SUPPORTED"
    assert h015({"PLINY": "SPECIFIC", "ITTB": "NOT_SPECIFIC"}) == "MIXED"
    assert h015({"PLINY": "UNDERPOWERED", "ITTB": "SPECIFIC"}) == "INCONCLUSIVE"
    rng = np.random.default_rng(5)
    words = ["et", "in", "est", "herba", "folia", "radix", "cum", "aqua", "vino", "sanat", "dolores", "quae"]
    toks = [words[int(rng.integers(len(words)))] for _ in range(4000)]
    vms = {L: {"f%d%s" % (i // 2 + 1, "rv"[i % 2]): [[None] * int(rng.integers(2, 9)) for _ in range(5)]
               for i in range(40)} for L in E8.LANGS}
    text, n = pour(toks, vms)
    flat = [t for L in E8.LANGS for f in text[L] for ln in text[L][f] for t in ln]
    assert flat == toks[:n]
    res = analyse_corpus(text)
    assert set(res["verdicts"]) == set(ENTRANTS)
    print("E008b run.selftest OK (synthetic only)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    if ap.parse_args().selftest:
        selftest()
        return 0
    raw = E8.DATA.read_bytes()
    if E8.git_blob_sha1(raw) != E8.EXPECTED_BLOB:
        raise SystemExit("VMS source identity mismatch")
    vms = E8.load_corpus(E8.DATA)
    src_meta, corpora = {}, {}
    for name, (path, blob) in SOURCES.items():
        data = path.read_bytes()
        if E8.git_blob_sha1(data) != blob:
            raise SystemExit(f"{name} source identity mismatch")
        toks = extract(name)
        text, used = pour(toks, vms)
        src_meta[name] = {"path": str(path.relative_to(ROOT)), "git_blob_sha1": blob,
                          "sha256": hashlib.sha256(data).hexdigest(), "tokens_extracted": len(toks),
                          "tokens_used": used, "alphabet": "".join(sorted(set("".join(toks))))}
        corpora[name] = text
    results = {name: analyse_corpus(text) for name, text in corpora.items()}
    labels = {n: r["label"] for n, r in results.items()}
    out = {"experiment_id": "E008b", "evidence_class": "FROZEN_CONTROL",
           "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "code_commit_at_run": E8.head(),
           "vms_layout_source": {"git_blob_sha1": E8.git_blob_sha1(raw), "sha256": hashlib.sha256(raw).hexdigest()},
           "sources": src_meta, "reused_code": {"E008_run": "c1529a4", "E011_run": "15c935f"},
           "items": list(ITEMS), "entrants": list(ENTRANTS), "alpha": ALPHA,
           "seeds": {"generation": list(GEN_SEEDS), "bootstrap": BOOT_SEED, "calibration": list(E11.CAL_SEEDS),
                     "B": B},
           "software": {"python": platform.python_version(), "numpy": np.__version__},
           "labels": labels, "H015": h015(labels), "corpora": results}
    E8.jdump(EXP / "results.json", out)
    print(json.dumps({"labels": labels, "H015": out["H015"],
                      "verdicts": {n: {e: (v["verdict"], v["failed_pairs"]) for e, v in r["verdicts"].items()}
                                   for n, r in results.items()}}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
