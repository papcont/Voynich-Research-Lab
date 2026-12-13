"""E007 — independent P70 four-slot grammar replication (FIRST REVEAL runner).

Implements experiments/E007_p70_replication/PLAN.md as clarified by
PREFLIGHT_AMENDMENT_001.md and PREFLIGHT_AMENDMENT_002.md. Writes results.json
BEFORE any interpretation. No scientific parameter may be changed here; all are
frozen upstream.

Run:       python experiments/E007_p70_replication/run.py
Selftest:  python experiments/E007_p70_replication/run.py --selftest   (synthetic, no corpus)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from voynichlab.ivtff import parse_ivtff, iter_strict_tokens  # noqa: E402
from voynichlab.loci import is_running_text  # noqa: E402
from voynichlab.mdl import KTCoder, charcost  # noqa: E402
from voynichlab.p70 import PREFIXES, GALLOWS, SUFFIXES, parse_p70, is_degenerate  # noqa: E402

EXP_DIR = Path(__file__).resolve().parent
DATA = ROOT / "data" / "raw" / "ZL3b-n.txt"
EXPECTED_BLOB = "2a4533ab9bdfa85db9bad602d590978953055df1"

# ---- frozen constants (PLAN.md, Amendments 001/002) ----
A8_SEED = 20260907
BOOT_SEED = 20261213
BOOT_N = 2000
MARGIN = 0.05
FOLD_WINS_NEEDED = 4
N_FOLDS = 5
DEV_FOLDS = (0, 1, 2)
HOLD_FOLDS = (3, 4)
MAJOR_MIN_TOKENS = 2000
MAJOR_MIN_FOLIOS = 8
PUBLISHED_EMPTY_CORE = 52.7
PUBLISHED_TOTAL_H = 10.311
R1_NONDEG_MIN = 85.0
R1_EMPTY_CORE_BAND = (42.7, 62.7)
R1_TOTAL_H_BAND = (PUBLISHED_TOTAL_H - 1.0, PUBLISHED_TOTAL_H + 1.0)
GATE_MODELS = ("A0", "P70", "A1", "A2", "A3", "A5", "A6", "A7", "A8")
COMPETITORS = ("A1", "A2", "A3", "A5", "A6", "A7", "A8")
SENSITIVITY_MODELS = ("A5_reparse", "A7_plain_removal")
A7_PREFIXES = tuple(p for p in PREFIXES if p not in ("ch", "sh"))


# --------------------------------------------------------------------------- #
# provenance
# --------------------------------------------------------------------------- #
def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def head_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(ROOT)).decode().strip()
    except Exception:
        return "unknown"


def efold(folio: str) -> int:
    return int(hashlib.sha256(("E007:" + folio.lower()).encode("utf-8")).hexdigest(), 16) % N_FOLDS


def elias_gamma(k: int) -> int:
    if k < 1:
        raise ValueError(k)
    return 2 * int(math.floor(math.log2(k))) + 1


# --------------------------------------------------------------------------- #
# segmentation models (deterministic token -> lossless slot tuple)
# --------------------------------------------------------------------------- #
def _longest_start(s: str, inv) -> str:
    best = ""
    for v in inv:  # tie: longest, then declaration order (first seen wins)
        if s.startswith(v) and len(v) > len(best):
            best = v
    return best


def _longest_end(s: str, inv) -> str:
    best = ""
    for v in inv:
        if v and len(v) <= len(s) and s.endswith(v) and len(v) > len(best):
            best = v
    return best


def seg_A0(t):
    return (t,)


def seg_P70(t):
    return parse_p70(t)


def seg_A1(t):
    p = _longest_start(t, PREFIXES)
    return (p, t[len(p):])


def seg_A2(t):
    s = _longest_end(t, SUFFIXES)
    return (t[: len(t) - len(s)], s)


def seg_A3(t):
    if len(t) < 3:
        return ("", t, "")
    return (t[0], t[1:-1], t[-1])


def seg_A5(t):
    p, g, c, s = parse_p70(t)
    return (p, g + c, s)


def seg_A5_reparse(t):
    p = _longest_start(t, PREFIXES)
    rem = t[len(p):]
    s = _longest_end(rem, SUFFIXES)
    return (p, rem[: len(rem) - len(s)], s)


def seg_A6(t):
    p, g, c, s = parse_p70(t)
    return (p, g, c + s)


def _a7(t, guard: bool):
    if guard and (t.startswith("ch") or t.startswith("sh")):
        p = ""
    else:
        p = _longest_start(t, A7_PREFIXES)
    rem = t[len(p):]
    g = _longest_start(rem, GALLOWS)
    rem = rem[len(g):]
    s = _longest_end(rem, SUFFIXES)
    return (p, g, rem[: len(rem) - len(s)], s)


def seg_A7(t):
    return _a7(t, guard=True)


def seg_A7_plain(t):
    return _a7(t, guard=False)


def build_A8(dev_tokens: list[str]):
    """Amendment 001 §1 + 002 §4: per-type sha256 cut from the dev slot-length pool."""
    pool: dict[int, list[tuple[int, int, int, int]]] = defaultdict(list)
    tot = [0, 0, 0, 0]
    for t in dev_tokens:
        lens = tuple(len(x) for x in parse_p70(t))
        pool[len(t)].append(lens)
        for i in range(4):
            tot[i] += lens[i]
    for L in pool:
        pool[L].sort()
    allc = sum(tot)
    fr = tuple(x / allc for x in tot) if allc else (0.25, 0.25, 0.25, 0.25)

    def seg(t):
        L = len(t)
        digest = hashlib.sha256(("E007-A8|%d|" % A8_SEED + t).encode("utf-8")).hexdigest()
        if L in pool:
            lens = pool[L][int(digest, 16) % len(pool[L])]
            b1, b2, b3 = lens[0], lens[0] + lens[1], lens[0] + lens[1] + lens[2]
        else:
            clamp = lambda x: min(max(x, 0), L)  # noqa: E731
            b1 = clamp(round(L * fr[0]))
            b2 = clamp(max(b1, round(L * (fr[0] + fr[1]))))
            b3 = clamp(max(b2, round(L * (fr[0] + fr[1] + fr[2]))))
        return (t[:b1], t[b1:b2], t[b2:b3], t[b3:])

    info = {
        "pool_lengths": sorted(pool),
        "pool_sizes": {str(L): len(pool[L]) for L in sorted(pool)},
        "fallback_fractions": list(fr),
    }
    return seg, info


CORE_SLOT = {"A0": 0, "P70": 2, "A1": 1, "A2": 0, "A3": 1, "A5": 1, "A6": 2, "A7": 2,
             "A8": None, "A5_reparse": 1, "A7_plain_removal": 2}


def model_bits(name: str, sigma: int) -> float:
    cc = lambda inv: sum(charcost(v, sigma) for v in inv if v)  # noqa: E731
    n_slots = {"A0": 1, "P70": 4, "A1": 2, "A2": 2, "A3": 3, "A5": 3, "A6": 3, "A7": 4, "A8": 4,
               "A5_reparse": 3, "A7_plain_removal": 4}[name]
    inv = {
        "A0": 0.0,
        "P70": cc(PREFIXES) + cc(GALLOWS) + cc(SUFFIXES),
        "A1": cc(PREFIXES),
        "A2": cc(SUFFIXES),
        "A3": 0.0,
        "A5": cc(PREFIXES) + cc(GALLOWS) + cc(SUFFIXES),
        "A5_reparse": cc(PREFIXES) + cc(SUFFIXES),
        "A6": cc(PREFIXES) + cc(GALLOWS),
        "A7": cc(A7_PREFIXES) + cc(("ch", "sh")) + cc(GALLOWS) + cc(SUFFIXES),
        "A7_plain_removal": cc(A7_PREFIXES) + cc(GALLOWS) + cc(SUFFIXES),
        "A8": 0.0,
    }[name]
    extra = elias_gamma(A8_SEED + 1) if name == "A8" else 0
    return inv + extra + elias_gamma(n_slots)


# --------------------------------------------------------------------------- #
# coding
# --------------------------------------------------------------------------- #
def prequential(tokens: list[str], seg, sigma: int, core_slot):
    """Global prequential KT code. Returns per-token bits, per-slot bits, core-escape bits."""
    coder = KTCoder(sigma)
    cache: dict[str, tuple] = {}
    per_token = np.empty(len(tokens))
    slot_bits: list[float] = []
    core_escape = 0.0
    for k, t in enumerate(tokens):
        slots = cache.get(t)
        if slots is None:
            slots = seg(t)
            assert "".join(slots) == t, (t, slots)
            cache[t] = slots
        if len(slot_bits) < len(slots):
            slot_bits.extend([0.0] * (len(slots) - len(slot_bits)))
        b_tok = 0.0
        for i, v in enumerate(slots):
            ctx = (i, slots[:i])
            _, seen = coder.prob(ctx, v)
            b = coder.encode(ctx, v)
            b_tok += b
            slot_bits[i] += b
            if core_slot is not None and i == core_slot and not seen:
                core_escape += b
        per_token[k] = b_tok
    return per_token, slot_bits, core_escape


def frozen_eval(train: list[str], test: list[str], seg, sigma: int) -> float:
    """Accumulate counts on train, freeze, code test without updates. Returns total bits."""
    coder = KTCoder(sigma)
    cache: dict[str, tuple] = {}

    def slots_of(t):
        s = cache.get(t)
        if s is None:
            s = seg(t)
            cache[t] = s
        return s

    for t in train:
        sl = slots_of(t)
        for i, v in enumerate(sl):
            coder.update((i, sl[:i]), v)
    total = 0.0
    for t in test:
        sl = slots_of(t)
        for i, v in enumerate(sl):
            total += coder.cost((i, sl[:i]), v)
    return total


# --------------------------------------------------------------------------- #
# R1 diagnostics
# --------------------------------------------------------------------------- #
def entropy(counter: Counter) -> float:
    n = sum(counter.values())
    return -sum((c / n) * math.log2(c / n) for c in counter.values() if c)


def mi_and_v(pairs: list[tuple[str, str]]):
    joint = Counter(pairs)
    a = Counter(x for x, _ in pairs)
    b = Counter(y for _, y in pairs)
    mi = entropy(a) + entropy(b) - entropy(joint)
    n = len(pairs)
    ai = {v: i for i, v in enumerate(sorted(a))}
    bi = {v: i for i, v in enumerate(sorted(b))}
    obs = np.zeros((len(ai), len(bi)))
    for (x, y), c in joint.items():
        obs[ai[x], bi[y]] = c
    exp = np.outer(obs.sum(1), obs.sum(0)) / n
    chi2 = float(((obs - exp) ** 2 / np.where(exp > 0, exp, 1)).sum())
    k = min(len(ai), len(bi)) - 1
    v = math.sqrt(chi2 / (n * k)) if k > 0 else float("nan")
    return mi, v


def r1_metrics(recs: list[dict]) -> dict:
    parses = [parse_p70(r["token"]) for r in recs]
    n = len(parses)
    recon = sum(1 for r, p in zip(recs, parses) if "".join(p) == r["token"])
    nondeg = sum(1 for p in parses if not is_degenerate(p))
    empty_core = sum(1 for p in parses if p[2] == "")
    HP = entropy(Counter(p[:1] for p in parses))
    HPG = entropy(Counter(p[:2] for p in parses))
    HPGC = entropy(Counter(p[:3] for p in parses))
    HPGCS = entropy(Counter(p for p in parses))
    HW = entropy(Counter(r["token"] for r in recs))
    slot_H = {"H(P)": HP, "H(G|P)": HPG - HP, "H(C|P,G)": HPGC - HPG, "H(S|P,G,C)": HPGCS - HPGC}
    total = sum(slot_H.values())
    mi_sec_pre, v_sec_pre = mi_and_v([(r["section"] or "?", p[0] or "∅") for r, p in zip(recs, parses)])
    mi_core_suf, v_core_suf = mi_and_v([(p[2] or "∅", p[3] or "∅") for p in parses])
    by_sec: dict[str, list] = defaultdict(list)
    for r, p in zip(recs, parses):
        by_sec[r["section"] or "?"].append(p)
    sec_rates = {
        s: {
            "tokens": len(ps),
            "nondegenerate_pct": 100 * sum(1 for p in ps if not is_degenerate(p)) / len(ps),
            "empty_core_pct": 100 * sum(1 for p in ps if p[2] == "") / len(ps),
        }
        for s, ps in sorted(by_sec.items())
    }
    return {
        "n_tokens": n,
        "reconstruction_pct": 100 * recon / n,
        "nondegenerate_pct": 100 * nondeg / n,
        "degenerate_fallback_pct": 100 * (n - nondeg) / n,
        "empty_core_pct": 100 * empty_core / n,
        "slot_entropies_bits": slot_H,
        "total_chain_entropy_bits": total,
        "H_W_bits": HW,
        "chain_rule_residual_bits": HW - total,
        "inventory_used": {
            "prefix": len({p[0] for p in parses}),
            "gallows": len({p[1] for p in parses}),
            "core": len({p[2] for p in parses}),
            "suffix": len({p[3] for p in parses}),
        },
        "MI_section_prefix_bits": mi_sec_pre,
        "CramersV_section_prefix": v_sec_pre,
        "MI_core_suffix_bits": mi_core_suf,
        "CramersV_core_suffix": v_core_suf,
        "section_rates": sec_rates,
    }


def r1_decision(m: dict) -> str:
    fail = m["nondegenerate_pct"] < R1_NONDEG_MIN or (
        not (R1_EMPTY_CORE_BAND[0] <= m["empty_core_pct"] <= R1_EMPTY_CORE_BAND[1])
        and not (R1_TOTAL_H_BAND[0] <= m["total_chain_entropy_bits"] <= R1_TOTAL_H_BAND[1])
    )
    return "REPRODUCTION_FAILURE" if fail else "REPRODUCED"


# --------------------------------------------------------------------------- #
# corpus
# --------------------------------------------------------------------------- #
def load_records(path: Path) -> list[dict]:
    recs = []
    for idx, (line, _i, tok) in enumerate(iter_strict_tokens(parse_ivtff(path))):
        recs.append({
            "token": tok.value,
            "folio": line.folio,
            "language": line.meta.language,
            "section": line.meta.illustration,
            "running": is_running_text(line.locator),
            "file_index": idx,
        })
    return recs


def global_order(recs: list[dict]) -> list[dict]:
    return sorted(recs, key=lambda r: (r["folio"], r["file_index"]))


# --------------------------------------------------------------------------- #
# main analysis (also used by selftest on synthetic records)
# --------------------------------------------------------------------------- #
def analyse(all_recs: list[dict]) -> dict:
    run_recs = [r for r in all_recs if r["running"]]
    ordered = global_order(run_recs)
    tokens = [r["token"] for r in ordered]
    folds = [efold(r["folio"]) for r in ordered]
    sigma_set = sorted({ch for t in tokens for ch in t})
    sigma = len(sigma_set)

    dev_tokens = [t for t, f in zip(tokens, folds) if f in DEV_FOLDS]
    seg_A8, a8_info = build_A8(dev_tokens)
    segs = {
        "A0": seg_A0, "P70": seg_P70, "A1": seg_A1, "A2": seg_A2, "A3": seg_A3,
        "A5": seg_A5, "A6": seg_A6, "A7": seg_A7, "A8": seg_A8,
        "A5_reparse": seg_A5_reparse, "A7_plain_removal": seg_A7_plain,
    }

    N = len(tokens)
    models: dict[str, dict] = {}
    per_tok: dict[str, np.ndarray] = {}
    for name, seg in segs.items():
        bits, slot_bits, core_esc = prequential(tokens, seg, sigma, CORE_SLOT[name])
        per_tok[name] = bits
        data = float(bits.sum())
        mb = model_bits(name, sigma)
        models[name] = {
            "role": "gate" if name in GATE_MODELS else "descriptive_sensitivity",
            "data_bits": data,
            "data_bits_per_token": data / N,
            "model_bits": mb,
            "total_bits": data + mb,
            "total_bits_per_token": (data + mb) / N,
            "slot_bits": slot_bits,
            "core_escape_bits": core_esc,
            "core_escape_share": core_esc / data if data else 0.0,
        }

    # ---- secondary dev -> holdout arm (frozen counts) ----
    hold_tokens = [t for t, f in zip(tokens, folds) if f in HOLD_FOLDS]
    for name, seg in segs.items():
        hb = frozen_eval(dev_tokens, hold_tokens, seg, sigma)
        models[name]["holdout_bits_per_token"] = hb / len(hold_tokens)

    # ---- cross-fitted 5-fold scores ----
    fold_tokens = {j: [t for t, f in zip(tokens, folds) if f == j] for j in range(N_FOLDS)}
    for name, seg in segs.items():
        scores = []
        for j in range(N_FOLDS):
            train = [t for t, f in zip(tokens, folds) if f != j]
            test = fold_tokens[j]
            scores.append(frozen_eval(train, test, seg, sigma) / len(test))
        models[name]["fold_scores"] = scores

    # ---- subsets (Currier, section) from global per-token bits ----
    langs = np.array([r["language"] or "?" for r in ordered])
    secs = np.array([r["section"] or "?" for r in ordered])
    folios_arr = np.array([r["folio"] for r in ordered])

    def subset_bpt(mask):
        return {m: float(per_tok[m][mask].sum() / mask.sum()) for m in segs}

    currier = {}
    for L in ("A", "B"):
        mask = langs == L
        currier[L] = {"tokens": int(mask.sum()), "bpt": subset_bpt(mask)}
    currier_unclassified_tokens = int(((langs != "A") & (langs != "B")).sum())

    section_pop = {}
    for s in sorted(set(secs.tolist())):
        mask = secs == s
        section_pop[s] = {
            "tokens": int(mask.sum()),
            "folios": int(len(set(folios_arr[mask].tolist()))),
            "bpt": subset_bpt(mask),
        }
    major = sorted(s for s, v in section_pop.items()
                   if s != "?" and v["tokens"] >= MAJOR_MIN_TOKENS and v["folios"] >= MAJOR_MIN_FOLIOS)

    # ---- gates ----
    bpt = {m: models[m]["data_bits_per_token"] for m in segs}
    r1_primary = r1_metrics(ordered)
    r1_all = r1_metrics(global_order(all_recs))
    r1_label = r1_decision(r1_primary)

    g1 = r1_primary["reconstruction_pct"] >= 99.0
    g2_delta = bpt["A0"] - bpt["P70"]
    g2 = g2_delta >= MARGIN
    g3_detail = {}
    for c in COMPETITORS:
        delta = bpt[c] - bpt["P70"]
        wins = sum(1 for a, b in zip(models["P70"]["fold_scores"], models[c]["fold_scores"]) if a < b)
        g3_detail[c] = {"delta_bpt": delta, "fold_wins": wins,
                        "pass": bool(delta >= MARGIN or wins >= FOLD_WINS_NEEDED)}
    g3 = all(v["pass"] for v in g3_detail.values())
    g4 = models["P70"]["total_bits_per_token"] < models["A0"]["total_bits_per_token"]

    def lowest_in(sub_bpt):
        p = sub_bpt["P70"]
        return all(p < sub_bpt[m] for m in GATE_MODELS if m != "P70")

    g5_detail = {"currier_" + L: lowest_in(currier[L]["bpt"]) for L in ("A", "B")}
    for s in major:
        g5_detail["section_" + s] = lowest_in(section_pop[s]["bpt"])
    g5 = all(g5_detail.values()) and len(major) > 0

    gates = {
        "G1_reconstruction": {"pass": g1, "reconstruction_pct": r1_primary["reconstruction_pct"],
                              "degenerate_fallback_pct": r1_primary["degenerate_fallback_pct"]},
        "G2_beats_A0": {"pass": g2, "delta_bpt": g2_delta, "margin": MARGIN},
        "G3_beats_competitors": {"pass": g3, "detail": g3_detail},
        "G4_not_complexity_artefact": {
            "pass": g4,
            "P70_total_bpt": models["P70"]["total_bits_per_token"],
            "A0_total_bpt": models["A0"]["total_bits_per_token"],
            "P70_core_escape_share": models["P70"]["core_escape_share"],
            "P70_lowest_total_among_gate_models": all(
                models["P70"]["total_bits_per_token"] < models[m]["total_bits_per_token"]
                for m in GATE_MODELS if m != "P70"),
        },
        "G5_directional_stability": {"pass": g5, "major_sections": major, "detail": g5_detail},
    }
    if r1_label == "REPRODUCTION_FAILURE":
        outcome = "REPRODUCTION_FAILURE"
    elif g1 and g2 and g3 and g4 and g5:
        outcome = "STRUCTURAL_SUPPORT"
    else:
        outcome = "REPRODUCED_BUT_NOT_VALIDATED"

    # ---- descriptive: folio bootstrap of deltas ----
    rng = np.random.default_rng(BOOT_SEED)
    uniq = sorted(set(folios_arr.tolist()))
    fidx = {f: i for i, f in enumerate(uniq)}
    tok_f = np.array([fidx[f] for f in folios_arr])
    nf = len(uniq)
    cnt_f = np.bincount(tok_f, minlength=nf).astype(float)
    sums_f = {m: np.bincount(tok_f, weights=per_tok[m], minlength=nf) for m in segs}
    boot = {}
    draws = rng.integers(0, nf, size=(BOOT_N, nf))
    w = np.stack([np.bincount(d, minlength=nf) for d in draws]).astype(float)
    denom = w @ cnt_f
    p70_b = (w @ sums_f["P70"]) / denom
    for m in segs:
        if m == "P70":
            continue
        d = (w @ sums_f[m]) / denom - p70_b
        boot[m] = {"delta_bpt_point": bpt[m] - bpt["P70"],
                   "ci95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                   "frac_resamples_P70_lower": float((d > 0).mean())}

    # ---- descriptive: file-order sensitivity ----
    file_ordered = sorted(run_recs, key=lambda r: r["file_index"])
    ftoks = [r["token"] for r in file_ordered]
    file_order_bpt = {m: float(prequential(ftoks, segs[m], sigma, None)[0].sum() / N) for m in GATE_MODELS}

    ranking = sorted(GATE_MODELS, key=lambda m: bpt[m])
    return {
        "population": {
            "all_strict_tokens": len(all_recs),
            "running_text_strict_tokens": N,
            "folios": len(uniq),
            "dev_tokens": len(dev_tokens),
            "holdout_tokens": len(hold_tokens),
            "fold_tokens": {str(j): len(fold_tokens[j]) for j in range(N_FOLDS)},
            "currier_unclassified_tokens": currier_unclassified_tokens,
        },
        "sigma": {"size": sigma, "chars": "".join(sigma_set)},
        "a8": a8_info,
        "models": models,
        "ranking_global_data_bpt": ranking,
        "currier": currier,
        "sections": section_pop,
        "r1": {"primary_running_text": r1_primary, "descriptive_all_strict": r1_all,
               "decision": r1_label,
               "published": {"empty_core_pct": PUBLISHED_EMPTY_CORE, "total_entropy_bits": PUBLISHED_TOTAL_H,
                             "transcription": "ZL_ivtff_2b (not ours)"}},
        "gates": gates,
        "outcome": outcome,
        "descriptive_bootstrap_folio": {"seed": BOOT_SEED, "resamples": BOOT_N, "deltas_vs_P70": boot},
        "descriptive_file_order_bpt": file_order_bpt,
    }


# --------------------------------------------------------------------------- #
# selftest on synthetic records (no corpus, no target)
# --------------------------------------------------------------------------- #
def selftest() -> None:
    assert seg_A7("shol") == ("", "", "sh", "ol"), seg_A7("shol")
    assert seg_A7_plain("shol")[0] == "s"
    assert seg_A5("cthe") == ("", "cth", "e") and seg_A5_reparse("cthe") == ("", "ct", "he")
    assert seg_A3("ar") == ("", "ar", "") and seg_A3("qokal") == ("q", "oka", "l")
    assert seg_A1("qokal") == ("qo", "kal") and seg_A2("qokal") == ("qok", "al")
    assert seg_A6("qokeedy") == ("qo", "k", "eedy")
    for t in ("qokeedy", "chol", "otaram", "daiin", "x", "cthe", "shol", "aiiin"):
        for f in (seg_A0, seg_P70, seg_A1, seg_A2, seg_A3, seg_A5, seg_A6, seg_A7, seg_A5_reparse, seg_A7_plain):
            assert "".join(f(t)) == t, (f.__name__, t)
    assert elias_gamma(1) == 1 and elias_gamma(4) == 5 and elias_gamma(A8_SEED + 1) == 49
    rng = np.random.default_rng(0)
    vocab = ["qokeedy", "chol", "daiin", "otaram", "shedy", "okal", "qokal", "chey", "ar", "or", "y", "cthy"]
    recs = []
    for k in range(3000):
        recs.append({"token": vocab[int(rng.integers(len(vocab)))], "folio": "f%d%s" % (k // 60 + 1, "rv"[k % 2]),
                     "language": "AB"[(k // 60) % 2], "section": "HSBP"[(k // 60) % 4],
                     "running": k % 17 != 0, "file_index": k})
    seg8, _ = build_A8([r["token"] for r in recs])
    for t in vocab + ["zzzzzzzzzzzzzzzzzzzz"]:
        assert "".join(seg8(t)) == t and len(seg8(t)) == 4
        assert seg8(t) == seg8(t)
    res = analyse(recs)
    assert res["population"]["running_text_strict_tokens"] == sum(r["running"] for r in recs)
    assert abs(res["r1"]["primary_running_text"]["chain_rule_residual_bits"]) < 1e-9
    assert res["outcome"] in ("STRUCTURAL_SUPPORT", "REPRODUCED_BUT_NOT_VALIDATED", "REPRODUCTION_FAILURE")
    print("E007 run.selftest OK (synthetic only)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return 0

    raw = DATA.read_bytes()
    blob = git_blob_sha1(raw)
    if blob != EXPECTED_BLOB:
        raise SystemExit(f"source identity mismatch: {blob}")
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    res = analyse(load_records(DATA))
    out = {
        "experiment_id": "E007",
        "evidence_class": {"R1": "EXTERNAL_REPLICATION/REPRODUCTION", "R2": "EXTERNAL_MODEL_EVALUATION",
                           "R3": "DEFERRED"},
        "prospectivity": "NON-PROSPECTIVE (P70 built on the whole VMS); split is a comparison surface only",
        "reveal": "FIRST_REVEAL",
        "run_started_utc": started,
        "code_commit_at_run": head_commit(),
        "source": {"path": "data/raw/ZL3b-n.txt", "git_blob_sha1": blob,
                   "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)},
        "frozen": {"a8_seed": A8_SEED, "margin_bpt": MARGIN, "fold_wins_needed": FOLD_WINS_NEEDED,
                   "dev_folds": list(DEV_FOLDS), "holdout_folds": list(HOLD_FOLDS),
                   "gate_models": list(GATE_MODELS), "competitors": list(COMPETITORS),
                   "deferred": ["A4"], "sensitivity_models": list(SENSITIVITY_MODELS),
                   "major_section_rule": {"min_tokens": MAJOR_MIN_TOKENS, "min_folios": MAJOR_MIN_FOLIOS},
                   "amendments": ["PREFLIGHT_AMENDMENT_001.md", "PREFLIGHT_AMENDMENT_002.md"]},
        "software": {"python": platform.python_version(), "numpy": np.__version__,
                     "platform": platform.platform()},
        **res,
    }
    (EXP_DIR / "results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"outcome": out["outcome"], "r1": out["r1"]["decision"],
                      "ranking": out["ranking_global_data_bpt"],
                      "bpt": {m: round(out["models"][m]["data_bits_per_token"], 4) for m in GATE_MODELS}},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
