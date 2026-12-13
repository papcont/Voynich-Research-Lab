"""E008e — G5 artefact repair (frozen PLAN.md + PREFLIGHT_AMENDMENT_001.md).

R1: shrink the boundary tables toward the marginal first-glyph distribution,
    with λ chosen by leave-one-folio-out on TRAIN.
R2: apply the line-end closure only to newly generated line-final words.

Run:      python experiments/E008e_g5_artefact_repair/run.py
Selftest: python experiments/E008e_g5_artefact_repair/run.py --selftest
"""
from __future__ import annotations

import argparse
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
sys.path.insert(0, str(ROOT / "src"))
from voynichlab.vietnamese import conllu_vi_tokens  # noqa: E402

_spec = importlib.util.spec_from_file_location("e008drun", ROOT / "experiments/E008d_dense_neighbourhood_controls/run.py")
ED = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ED)
EC, EB, E8, E11 = ED.EC, ED.EB, ED.E8, ED.E11

GEN_SEEDS = tuple(20261300 + s for s in range(5))
BOOT_SEED = 20261305
B = 2000
LAMBDAS = (0, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500)
ENTRANTS = ("G0_bag", "G5", "G5B", "G5C", "G5R")
VARIANTS = ("G5", "G5B", "G5C", "G5R")
CTRL_ITEMS = tuple(EB.ITEMS)
MECHS = {"PLAIN": ("PLINY", "ITTB"), "C1_HOMOPHONIC": ("PLINY", "ITTB"), "C2_VERBOSE": ("PLINY", "ITTB"),
         "C3_ABBREV": ("PLINY", "ITTB"), "D1_CONTRACT_HOMO": ("PLINY", "ITTB"), "D2_ABJAD": ("PLINY", "ITTB"),
         "D3_VIETNAMESE": ("VI1", "VI2")}


# --------------------------------------------------------------------------- #
# provenance-tracking G3 (RNG call sequence identical to E008 G3)
# --------------------------------------------------------------------------- #
class TrackedG3(E8.G3):
    def generate_tracked(self, layout, rng):
        out, flags = {}, {}
        for f, ns in layout.items():
            lines, fl, prev = [], [], []
            for n in ns:
                ln: list[str] = []
                last_new = False
                for i in range(n):
                    cls = "initial" if i == 0 else ("final" if i == n - 1 else "internal")
                    win = prev + ln
                    pe, pn = self.rates[cls]
                    tok = None
                    if win:
                        u = rng.random()
                        if u < pe:
                            tok = win[int(rng.integers(len(win)))]
                        elif self.ops is not None and rng.random() < pn:
                            tok = self._mutate(win[int(rng.integers(len(win)))], rng)
                    is_new = tok is None
                    if is_new:
                        tok = self._new_word(cls, ln[-1] if (ln and self.place) else None, rng)
                    ln.append(tok)
                    last_new = is_new
                lines.append(ln)
                fl.append(last_new)
                prev = ln
            out[f], flags[f] = lines, fl
        return out, flags

    def generate(self, layout, rng):
        return self.generate_tracked(layout, rng)[0]


# --------------------------------------------------------------------------- #
# R1 boundary shrinkage
# --------------------------------------------------------------------------- #
def boundary_counts(lines_list):
    c = defaultdict(Counter)
    for lines in lines_list:
        for ln in lines:
            for a, b in zip(ln, ln[1:]):
                c[a[-1]][b[0]] += 1
    return c


def shrunk(counts, lam):
    marg = Counter()
    for v in counts.values():
        marg.update(v)
    tot = sum(marg.values())
    p = {f: marg[f] / tot for f in marg if marg[f] > 0}
    table = {}
    for l, v in counts.items():
        n = sum(v.values())
        if n == 0:
            continue
        table[l] = {f: (v.get(f, 0) + lam * p[f]) / (n + lam) for f in p}
    return table, p


def choose_lambda(folios):
    names = sorted(folios)
    per = {h: boundary_counts([folios[h]]) for h in names}
    total = boundary_counts([folios[h] for h in names])
    score = {lam: 0.0 for lam in LAMBDAS}
    excl_l = excl_f = scored = 0
    for h in names:
        rest = defaultdict(Counter)
        for l, v in total.items():
            rest[l] = v - per[h].get(l, Counter())
        rest = {l: v for l, v in rest.items() if sum(v.values()) > 0}
        tabs = {lam: shrunk(rest, lam) for lam in LAMBDAS}
        p = tabs[LAMBDAS[0]][1]
        for l, v in per[h].items():
            for f, k in v.items():
                if l not in rest:
                    excl_l += k
                    continue
                if f not in p:
                    excl_f += k
                    continue
                scored += k
                for lam in LAMBDAS:
                    q = tabs[lam][0][l][f]
                    score[lam] += k * math.log(q) if q > 0 else -math.inf
    best = max(LAMBDAS, key=lambda lam: (score[lam], -lam))
    return best, {"lambda": best, "loglik": {str(k): v for k, v in score.items()}, "pairs_scored": scored,
                  "excluded_unseen_prev": excl_l, "excluded_zero_marginal_first": excl_f}


def shrunk_dists(folios, lam):
    table, _ = shrunk(boundary_counts([folios[f] for f in sorted(folios)]), lam)
    return {l: E8.Dist(Counter(v)) for l, v in table.items()}


# --------------------------------------------------------------------------- #
# G5 variants
# --------------------------------------------------------------------------- #
def apply_masked(closure, out, flags, rng):
    res = {}
    for f, lines in out.items():
        new = []
        for li, ln in enumerate(lines):
            ln = list(ln)
            if len(ln) >= 2 and flags[f][li]:
                t = ln[-1]
                if len(t) >= 2:
                    d = closure.cond.get(t[-2], closure.marg)
                    ln[-1] = t[:-1] + d.sample(rng)
                else:
                    ln[-1] = closure.marg.sample(rng)
            new.append(ln)
        res[f] = new
    return res


class G5V(E11.G5):
    def __init__(self, closure, shrink, new_only, force_lambda=None):
        super().__init__(closure)
        self.shrink, self.new_only, self.force_lambda = shrink, new_only, force_lambda

    def fit(self, folios):
        self.g = TrackedG3(place=True)
        self.g.fit(folios)
        self.lambda_info = None
        if self.shrink:
            if self.force_lambda is None:
                lam, self.lambda_info = choose_lambda(folios)
            else:
                lam, self.lambda_info = self.force_lambda, {"lambda": self.force_lambda, "forced": True}
            self.g.bnd = shrunk_dists(folios, lam)
        # calibration: identical to E011 G5.fit
        layout = {f: [len(ln) for ln in folios[f]] for f in folios}
        nreal = E11.class_shares(folios)
        target = {c: E11._shares(nreal, c) for c in E11.CLASSES}
        eq = dict(target)
        trace = []
        for seed in E11.CAL_SEEDS:
            self._set(eq)
            out = self.generate(layout, np.random.default_rng(seed))
            ngen = E11.class_shares(out)
            meas = {c: E11._shares(ngen, c) for c in E11.CLASSES}
            new = {}
            for c in E11.CLASSES:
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
                                                        for c in E11.CLASSES},
                            "lambda": self.lambda_info}

    def generate(self, layout, rng):
        out, flags = self.g.generate_tracked(layout, rng)
        if self.new_only:
            return apply_masked(self.closure, out, flags, rng)
        return self.closure.apply(out, rng)


def makers(closure):
    return {"G0_bag": lambda: E8.G0(),
            "G5": lambda: E11.G5(closure),
            "G5B": lambda: G5V(closure, shrink=True, new_only=False),
            "G5C": lambda: G5V(closure, shrink=False, new_only=True),
            "G5R": lambda: G5V(closure, shrink=True, new_only=True)}


# --------------------------------------------------------------------------- #
# compare (E008b compare logic, parameterised by entrants and items)
# --------------------------------------------------------------------------- #
def compare(corpus_L, items, alpha):
    trf, evf = E11.arms(corpus_L)
    train = {f: corpus_L[f] for f in trf}
    real = {f: corpus_L[f] for f in evf}
    layout = {f: [len(ln) for ln in real[f]] for f in evf}
    closure = E11.Closure()
    closure.fit(train)
    mk = makers(closure)
    gens, cal = {}, {}
    for e in ENTRANTS:
        g = mk[e]()
        g.fit(train)
        if e != "G0_bag":
            cal[e] = g.calibration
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
           "eval_tokens": sum(sum(v) for v in layout.values()), "alpha": alpha, "calibration": cal, "items": {}}
    for k in items:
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
    return out


def label(rej, v):
    if rej[v]:
        return "SPECIFIC"
    return "UNDERPOWERED" if not rej["G0_bag"] else "NOT_SPECIFIC"


def analyse(text, pairs, alpha):
    items = sorted({k for _, k in pairs}, key=E8.ITEMS.index)
    per = {L: compare(text[L], [k for k in items if [L, k] in pairs], alpha) for L in E8.LANGS}
    verdicts, rej = {}, {}
    for e in ENTRANTS:
        fails = [[L, k] for (L, k) in pairs if per[L]["items"][k]["entrants"][e]["fail"]]
        verdicts[e] = {"verdict": "REJECTED" if fails else "NOT_REJECTED", "failed_pairs": fails,
                       "n_failed": len(fails), "n_pairs": len(pairs)}
        rej[e] = bool(fails)
    return {"pairs": pairs, "alpha": alpha, "verdicts": verdicts,
            "labels": {v: label(rej, v) for v in VARIANTS}, "per_layout": per}


def outcome(vms_rej, labels, v):
    if vms_rej:
        return "VMS_FIT_LOST"
    if any(all(labels[m][c][v] == "NOT_SPECIFIC" for c in cs) for m, cs in MECHS.items()):
        return "COLLAPSES"
    return "SURVIVES"


# --------------------------------------------------------------------------- #
def streams_all():
    plain = {n: EB.extract(n) for n in ("PLINY", "ITTB")}
    vi = conllu_vi_tokens(ED.VI_FILES)
    s = {}
    for c in ("PLINY", "ITTB"):
        s[("PLAIN", c)] = plain[c]
        for sch in EC.SCHEMES:
            s[(sch, c)] = EC.encode(sch, plain[c], c)
        s[("D1_CONTRACT_HOMO", c)] = ED.enc_contract_homo(plain[c], ED.HOMO_SEED[c])
        s[("D2_ABJAD", c)] = ED.enc_abjad(plain[c])
    s[("D3_VIETNAMESE", "VI1")] = vi
    s[("D3_VIETNAMESE", "VI2")] = vi[ED.N_USED:]
    return s


def selftest():
    rng = np.random.default_rng(7)
    vocab = ["qokeedy", "chol", "daiin", "otaram", "shedy", "okal", "qokal", "chey", "ar", "or", "y", "cthy", "dam"]
    corpus_L = {}
    for f in range(60):
        corpus_L["f%d%s" % (f // 2 + 1, "rv"[f % 2])] = [
            [vocab[int(rng.integers(len(vocab)))] for _ in range(int(rng.integers(1, 9)))]
            for _ in range(int(rng.integers(3, 9)))]
    tr, ev = E11.arms(corpus_L)
    train = {f: corpus_L[f] for f in tr}
    layout = {f: [len(ln) for ln in corpus_L[f]] for f in ev}
    cl = E11.Closure()
    cl.fit(train)
    ref = E11.G5(cl)
    ref.fit(train)
    alt = G5V(cl, shrink=True, new_only=False, force_lambda=0)
    alt.fit(train)
    assert ref.calibration["final_params_e_q"] == alt.calibration["final_params_e_q"]
    for seed in (1, 2, 3):
        assert ref.generate(layout, np.random.default_rng(seed)) == alt.generate(layout, np.random.default_rng(seed))
    lam, info = choose_lambda(train)
    assert lam in LAMBDAS and info["pairs_scored"] > 0
    t, p = shrunk({"a": Counter({"x": 3}), "b": Counter({"y": 1})}, 4.0)
    assert abs(t["a"]["x"] - (3 + 4 * 0.75) / 7) < 1e-12 and abs(sum(t["b"].values()) - 1) < 1e-12
    r = G5V(cl, shrink=True, new_only=True)
    r.fit(train)
    out, flags = r.g.generate_tracked(layout, np.random.default_rng(5))
    masked = apply_masked(cl, out, {f: [False] * len(v) for f, v in flags.items()}, np.random.default_rng(0))
    assert masked == out
    assert outcome(True, {}, "G5R") == "VMS_FIT_LOST"
    labs = {m: {c: {"G5R": "SPECIFIC"} for c in cs} for m, cs in MECHS.items()}
    assert outcome(False, labs, "G5R") == "SURVIVES"
    labs["D2_ABJAD"] = {"PLINY": {"G5R": "NOT_SPECIFIC"}, "ITTB": {"G5R": "NOT_SPECIFIC"}}
    assert outcome(False, labs, "G5R") == "COLLAPSES"
    print("E008e run.selftest OK (synthetic only)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    if ap.parse_args().selftest:
        selftest()
        return 0
    raw = E8.DATA.read_bytes()
    if E8.git_blob_sha1(raw) != E8.EXPECTED_BLOB:
        raise SystemExit("VMS source identity mismatch")
    for name in ("PLINY", "ITTB"):
        path, blob = EB.SOURCES[name]
        if E8.git_blob_sha1(path.read_bytes()) != blob:
            raise SystemExit(f"{name} identity mismatch")
    for p, b in zip(ED.VI_FILES, ED.VI_BLOBS):
        if E8.git_blob_sha1(p.read_bytes()) != b:
            raise SystemExit(f"{p.name} identity mismatch")
    vms = E8.load_corpus(E8.DATA)
    s1 = json.loads((ROOT / "experiments/E008_mechanism_competition/stage1.json").read_text(encoding="utf-8"))
    vms_pairs = [list(p) for p in s1["informative_pairs"]]
    assert len(vms_pairs) == 13
    vms_res = analyse(vms, vms_pairs, 0.05 / 13)
    print("VMS", {e: v["failed_pairs"] for e, v in vms_res["verdicts"].items()}, flush=True)
    ctrl_pairs = [[L, k] for L in E8.LANGS for k in CTRL_ITEMS]
    cells, labels = {m: {} for m in MECHS}, {m: {} for m in MECHS}
    for (m, c), stream in streams_all().items():
        text, used = EB.pour(stream, vms)
        assert used == ED.N_USED
        res = analyse(text, ctrl_pairs, 0.05 / 12)
        cells[m][c], labels[m][c] = res, res["labels"]
        print(m, c, res["labels"], {e: v["failed_pairs"] for e, v in res["verdicts"].items() if e != "G0_bag"},
              flush=True)
    vms_rej = {v: vms_res["verdicts"][v]["verdict"] == "REJECTED" for v in VARIANTS}
    outcomes = {v: outcome(vms_rej[v], labels, v) for v in VARIANTS}
    out = {"experiment_id": "E008e", "evidence_class": "FROZEN_CONTROL",
           "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "code_commit_at_run": E8.head(),
           "vms_source": {"git_blob_sha1": E8.git_blob_sha1(raw), "sha256": hashlib.sha256(raw).hexdigest()},
           "reused_code": {"E008_run": "c1529a4", "E011_run": "15c935f", "E008b_run": "d06c80e",
                           "E008c_run": "1b75b38", "E008d_run": "a766e83"},
           "entrants": list(ENTRANTS), "variants": list(VARIANTS), "lambda_grid": list(LAMBDAS),
           "mechanisms": {m: list(cs) for m, cs in MECHS.items()},
           "seeds": {"generation": list(GEN_SEEDS), "bootstrap": BOOT_SEED, "B": B,
                     "calibration": list(E11.CAL_SEEDS)},
           "software": {"python": platform.python_version(), "numpy": np.__version__},
           "outcome": outcomes["G5R"], "H018": "SUPPORTED" if outcomes["G5R"] == "SURVIVES" else "FALSIFIED",
           "outcome_by_variant_descriptive": outcomes,
           "vms": vms_res, "labels": labels, "cells": cells}
    E8.jdump(EXP / "results.json", out)
    print(json.dumps({"outcome": out["outcome"], "H018": out["H018"], "by_variant": outcomes}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
