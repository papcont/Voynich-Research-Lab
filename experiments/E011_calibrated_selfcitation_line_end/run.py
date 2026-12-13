"""E011 — calibrated self-citation + line-end closure (frozen PLAN.md).

Reuses E008's frozen items, FAIL rule ingredients and generators by importing
experiments/E008_mechanism_competition/run.py unchanged.

Run:      python experiments/E011_calibrated_selfcitation_line_end/run.py
Selftest: python experiments/E011_calibrated_selfcitation_line_end/run.py --selftest
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import math
import platform
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("e008run", ROOT / "experiments/E008_mechanism_competition/run.py")
E8 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E8)

DATA = E8.DATA
EXPECTED_BLOB = E8.EXPECTED_BLOB
GEN_SEEDS = tuple(20261220 + s for s in range(5))
BOOT_SEED = 20261225
CAL_SEEDS = tuple(20261230 + i for i in range(8))
B = 2000
ALPHA = 0.05
CLASSES = ("initial", "internal", "final")
ENTRANTS = ("G1_2", "G3S_selfcitation_place_rules", "G1_2E", "G5_calibrated_selfcitation_closure")
E008_STAGE1 = ROOT / "experiments/E008_mechanism_competition/stage1.json"


# --------------------------------------------------------------------------- #
# line-end closure
# --------------------------------------------------------------------------- #
class Closure:
    def fit(self, folios):
        cond, marg = E8.defaultdict(Counter), Counter()
        for lines in folios.values():
            for ln in lines:
                if len(ln) < 2:
                    continue
                t = ln[-1]
                marg[t[-1]] += 1
                if len(t) >= 2:
                    cond[t[-2]][t[-1]] += 1
        self.cond_counts = cond
        self.marg = E8.Dist(marg)
        self.cond = {c: E8.Dist(v) for c, v in cond.items() if sum(v.values()) >= E8.BACKOFF_MIN}
        self.tables = {"marginal": dict(sorted(marg.items())),
                       "conditional": {c: dict(sorted(v.items())) for c, v in sorted(cond.items())}}

    def apply(self, out, rng):
        res = {}
        for f, lines in out.items():
            new = []
            for ln in lines:
                ln = list(ln)
                if len(ln) >= 2:
                    t = ln[-1]
                    if len(t) >= 2:
                        d = self.cond.get(t[-2], self.marg)
                        ln[-1] = t[:-1] + d.sample(rng)
                    else:
                        ln[-1] = self.marg.sample(rng)
                new.append(ln)
            res[f] = new
        return res


class WithClosure:
    def __init__(self, base, closure):
        self.base, self.closure = base, closure

    def fit(self, folios):
        self.base.fit(folios)

    def generate(self, layout, rng):
        return self.closure.apply(self.base.generate(layout, rng), rng)


# --------------------------------------------------------------------------- #
# calibrated self-citation (G5)
# --------------------------------------------------------------------------- #
def class_shares(text):
    """Per-class (n_window, n_exact, n_near) using E008's window definition."""
    n = {c: [0, 0, 0] for c in CLASSES + ("pool",)}
    for f in sorted(text):
        for _li, _i, t, win, cls in E8.windows(text[f]):
            if not win:
                continue
            for k in (cls, "pool"):
                n[k][0] += 1
            if t in win:
                for k in (cls, "pool"):
                    n[k][1] += 1
            elif any(E8.lev1(w, t) for w in win):
                for k in (cls, "pool"):
                    n[k][2] += 1
    return n


def _shares(n, c):
    key = c if n[c][0] >= E8.BACKOFF_MIN else "pool"
    w = n[key][0]
    return (n[key][1] / w, n[key][2] / w) if w else (0.0, 0.0)


class G5:
    def __init__(self, closure):
        self.closure = closure

    def _set(self, eq):
        self.eq = eq
        self.g.rates = {c: (e, (q / (1 - e)) if e < 1 else 0.0) for c, (e, q) in eq.items()}

    def fit(self, folios):
        self.g = E8.G3(place=True)
        self.g.fit(folios)
        layout = {f: [len(ln) for ln in folios[f]] for f in folios}
        nreal = class_shares(folios)
        target = {c: _shares(nreal, c) for c in CLASSES}
        eq = dict(target)
        trace = []
        for seed in CAL_SEEDS:
            self._set(eq)
            out = self.generate(layout, np.random.default_rng(seed))
            ngen = class_shares(out)
            meas = {c: _shares(ngen, c) for c in CLASSES}
            new = {}
            for c in CLASSES:
                e = min(max(eq[c][0] + target[c][0] - meas[c][0], 0.0), 0.95)
                q = min(max(eq[c][1] + target[c][1] - meas[c][1], 0.0), 0.95)
                if e + q > 0.95:
                    s = 0.95 / (e + q)
                    e, q = e * s, q * s
                new[c] = (e, q)
            trace.append({"seed": seed, "measured": meas, "params_before": eq})
            eq = new
        self._set(eq)
        self.calibration = {"target": target, "final_params_e_q": eq, "trace": trace,
                            "residual_last_iteration": {c: [target[c][0] - trace[-1]["measured"][c][0],
                                                            target[c][1] - trace[-1]["measured"][c][1]]
                                                        for c in CLASSES}}

    def generate(self, layout, rng):
        return self.closure.apply(self.g.generate(layout, rng), rng)


# --------------------------------------------------------------------------- #
def arms(corpus_L):
    folios = list(corpus_L)
    tr = [f for f in folios if E8.f8(f) in (3, 4)]
    ev = [f for f in folios if E8.f8(f) in (0, 1, 2)]
    return tr, ev


def compare(corpus_L, pairs_L, alpha):
    trf, evf = arms(corpus_L)
    train = {f: corpus_L[f] for f in trf}
    real = {f: corpus_L[f] for f in evf}
    layout = {f: [len(ln) for ln in real[f]] for f in evf}
    closure = Closure()
    closure.fit(train)
    makers = {
        "G1_2": lambda: E8.G1(2),
        "G3S_selfcitation_place_rules": lambda: E8.G3(True),
        "G1_2E": lambda: WithClosure(E8.G1(2), closure),
        "G5_calibrated_selfcitation_closure": lambda: G5(closure),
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
    out = {"train_folios": len(trf), "eval_folios": F, "eval_lines": sum(len(v) for v in layout.values()),
           "eval_tokens": sum(sum(v) for v in layout.values()), "alpha": alpha, "real": real_pt,
           "train_real": train_pt, "closure_tables": closure.tables, "g5_calibration": cal,
           "informative_items": sorted(pairs_L), "items": {}}
    for k in E8.ITEMS:
        c_ref = train_pt[k] - real_pt[k]
        rec = {"real": real_pt[k], "C_ref": c_ref, "informative": k in pairs_L, "entrants": {}}
        for e in ENTRANTS:
            pts = [float(p[k][0]) for p in gen_pt[e]]
            if any(math.isnan(x) for x in pts):
                rec["entrants"][e] = {"gen_undefined": True, "fail": True, "D": None, "ci": [None, None],
                                      "discarded": None, "unstable": False, "gen_mean": None}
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


def analyse(corpus, pairs):
    alpha = ALPHA / len(pairs)
    per = {L: compare(corpus[L], {k for (LL, k) in pairs if LL == L}, alpha) for L in E8.LANGS}
    verdicts = {}
    for e in ENTRANTS:
        fails = [[L, k] for (L, k) in pairs if per[L]["items"][k]["entrants"][e]["fail"]]
        verdicts[e] = {"verdict": "REJECTED" if fails else "NOT_REJECTED", "failed_pairs": fails,
                       "n_failed": len(fails), "n_pairs": len(pairs)}
    rej = [e for e in ENTRANTS if verdicts[e]["verdict"] == "REJECTED"]
    outcome = "ALL_REJECTED" if len(rej) == len(ENTRANTS) else ("NONE_REJECTED" if not rej else "DISCRIMINATING")
    h013 = "FALSIFIED" if "G5_calibrated_selfcitation_closure" in rej else "NOT_FALSIFIED"
    i4_fail = [L for L in E8.LANGS if per[L]["items"]["I4_LINE_END_JSD"]["entrants"]["G1_2E"]["fail"]]
    h014 = "FALSIFIED" if i4_fail else "NOT_FALSIFIED"
    return {"alpha": alpha, "pairs": [list(p) for p in pairs], "verdicts": verdicts, "outcome": outcome,
            "H013": h013, "H014": h014, "H014_I4_fail_languages": i4_fail, "per_language": per}


def selftest():
    rng = np.random.default_rng(3)
    vocab = ["qokeedy", "chol", "daiin", "otaram", "shedy", "okal", "qokal", "chey", "ar", "or", "y", "cthy", "dam"]
    corpus_L = {}
    for f in range(60):
        name = "f%d%s" % (f // 2 + 1, "rv"[f % 2])
        corpus_L[name] = [[vocab[int(rng.integers(len(vocab)))] for _ in range(int(rng.integers(1, 9)))]
                          for _ in range(int(rng.integers(3, 9)))]
    tr, ev = arms(corpus_L)
    cl = Closure()
    cl.fit({f: corpus_L[f] for f in tr})
    out = cl.apply({f: corpus_L[f] for f in ev}, np.random.default_rng(0))
    for f in ev:
        for a, b in zip(corpus_L[f], out[f]):
            assert len(a) == len(b) and a[:-1] == b[:-1]
            if len(a) >= 2 and len(a[-1]) >= 2:
                assert b[-1][:-1] == a[-1][:-1]
    res = compare(corpus_L, set(E8.ITEMS), 0.05 / 13)
    cal = res["g5_calibration"]
    assert set(cal["final_params_e_q"]) == set(CLASSES)
    for e, q in cal["final_params_e_q"].values():
        assert 0 <= e <= 0.95 and 0 <= q <= 0.95 and e + q <= 0.95 + 1e-12
    print("E011 run.selftest OK (synthetic only)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    raw = DATA.read_bytes()
    if E8.git_blob_sha1(raw) != EXPECTED_BLOB:
        raise SystemExit("source identity mismatch")
    s1 = json.loads(E008_STAGE1.read_text(encoding="utf-8"))
    pairs = [tuple(p) for p in s1["informative_pairs"]]
    assert len(pairs) == 13, pairs
    corpus = E8.load_corpus(DATA)
    res = analyse(corpus, pairs)
    out = {"experiment_id": "E011", "evidence_class": "FROZEN_HOLDOUT (role-swapped)",
           "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "code_commit_at_run": E8.head(),
           "source": {"git_blob_sha1": E8.git_blob_sha1(raw), "sha256": hashlib.sha256(raw).hexdigest()},
           "reused_E008_code_commit": "c1529a4",
           "seeds": {"generation": list(GEN_SEEDS), "bootstrap": BOOT_SEED, "calibration": list(CAL_SEEDS), "B": B},
           "software": {"python": platform.python_version(), "numpy": np.__version__}, **res}
    E8.jdump(EXP / "results.json", out)
    print(json.dumps({"outcome": res["outcome"], "H013": res["H013"], "H014": res["H014"],
                      "verdicts": {e: (v["verdict"], v["failed_pairs"]) for e, v in res["verdicts"].items()}},
                     indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
