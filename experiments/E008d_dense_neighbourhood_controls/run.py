"""E008d — dense-neighbourhood controls (frozen PLAN.md).

Imports E008c run.py, which carries the E008b module (pouring, compare,
labels) unchanged. Only that module's generation and bootstrap seeds are
overridden, with the E008d values.

Run:      python experiments/E008d_dense_neighbourhood_controls/run.py
Selftest: python experiments/E008d_dense_neighbourhood_controls/run.py --selftest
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

_spec = importlib.util.spec_from_file_location("e008crun", ROOT / "experiments/E008c_c_family_encoding_control/run.py")
EC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(EC)
EB, E8, E11 = EC.EB, EC.E8, EC.E11

GEN_SEEDS = tuple(20261280 + s for s in range(5))
BOOT_SEED = 20261285
EB.GEN_SEEDS, EB.BOOT_SEED = GEN_SEEDS, BOOT_SEED
HOMO_SEED = {"PLINY": 20261290, "ITTB": 20261291}
VOWELS = set("aeiouy")
VI_FILES = tuple(ROOT / "data/raw" / n for n in ("vi_vtb-ud-train.conllu", "vi_vtb-ud-dev.conllu",
                                                   "vi_vtb-ud-test.conllu"))
VI_BLOBS = ("b9770becafcda80e7dd432151c19e65ed4fff852", "aa3e2b59e85c8c54c28ea9f8da814f1368b63f80",
            "29cfccf7bc782829f77d039db5d906157a747ae6")
MECH = {"D1_CONTRACT_HOMO": ("PLINY", "ITTB"), "D2_ABJAD": ("PLINY", "ITTB"), "D3_VIETNAMESE": ("VI1", "VI2")}
N_USED = 25564


def contract(t):
    return (t[:3] + t[-1], "9") if len(t) >= 5 else (t, "")


def enc_contract_homo(tokens, seed):
    table = EC.homophonic_table()
    parts = [contract(t) for t in tokens]
    n = sum(1 for s, _ in parts for ch in s if ch in VOWELS)
    draws = np.random.default_rng(seed).integers(0, 2, size=n)
    out, j = [], 0
    for s, mark in parts:
        w = []
        for ch in s:
            if ch in VOWELS:
                w.append(table[ch][int(draws[j])])
                j += 1
            else:
                w.append(table[ch])
        out.append("".join(w) + mark)
    assert j == n
    return out


def enc_abjad(tokens):
    return [(t[0] + "".join(ch for ch in t[1:] if ch not in VOWELS)).upper() for t in tokens]


def retention(plain, code):
    """Fraction of tokens whose code type maps to >1 plain type; H(plain|code) bits/token."""
    m = defaultdict(Counter)
    for p, c in zip(plain, code):
        m[c][p] += 1
    n = len(plain)
    amb = sum(sum(v.values()) for v in m.values() if len(v) > 1) / n
    h = 0.0
    for v in m.values():
        tot = sum(v.values())
        h += sum(x * math.log2(tot / x) for x in v.values())
    return {"ambiguous_token_fraction": amb, "H_plain_given_code_bits": h / n,
            "code_types": len(m), "plain_types": len(set(plain))}


def vms_level(res):
    return all(res["per_layout"][L]["items"]["I7_NEAR_REPEAT"]["real"] >= 0.20 for L in E8.LANGS)


def h017(labels):
    if any(all(labels[m][c] == "NOT_SPECIFIC" for c in cs) for m, cs in MECH.items()):
        return "SUPPORTED"
    if all(labels[m][c] == "SPECIFIC" for m, cs in MECH.items() for c in cs):
        return "FALSIFIED"
    return "INCONCLUSIVE"


def selftest():
    assert contract("herba") == ("hera", "9") and contract("aqua") == ("aqua", "")
    assert enc_abjad(["aqua", "herba", "et"]) == ["AQ", "HRB", "ET"]
    x = enc_contract_homo(["herba", "aqua"] * 20, 1)
    assert all(w.endswith("9") for w in x[0::2]) and len(set(x[1::2])) > 1
    r = retention(["a", "b", "c", "c"], ["X", "X", "Y", "Y"])
    assert abs(r["ambiguous_token_fraction"] - 0.5) < 1e-12 and abs(r["H_plain_given_code_bits"] - 0.5) < 1e-12
    labs = {m: {c: "SPECIFIC" for c in cs} for m, cs in MECH.items()}
    assert h017(labs) == "FALSIFIED"
    labs["D3_VIETNAMESE"] = {"VI1": "NOT_SPECIFIC", "VI2": "NOT_SPECIFIC"}
    assert h017(labs) == "SUPPORTED"
    labs["D3_VIETNAMESE"]["VI2"] = "SPECIFIC"
    assert h017(labs) == "INCONCLUSIVE"
    assert EB.GEN_SEEDS == GEN_SEEDS and EB.BOOT_SEED == BOOT_SEED
    print("E008d run.selftest OK (synthetic only)")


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
    src = {}
    plain = {}
    for name in ("PLINY", "ITTB"):
        path, blob = EB.SOURCES[name]
        if E8.git_blob_sha1(path.read_bytes()) != blob:
            raise SystemExit(f"{name} identity mismatch")
        plain[name] = EB.extract(name)
        src[name] = {"git_blob_sha1": blob, "tokens_extracted": len(plain[name])}
    for p, b in zip(VI_FILES, VI_BLOBS):
        if E8.git_blob_sha1(p.read_bytes()) != b:
            raise SystemExit(f"{p.name} identity mismatch")
    vi = conllu_vi_tokens(VI_FILES)
    src["VIETNAMESE"] = {"files": [p.name for p in VI_FILES], "git_blob_sha1": list(VI_BLOBS),
                         "sha256": [hashlib.sha256(p.read_bytes()).hexdigest() for p in VI_FILES],
                         "tokens_extracted": len(vi), "glyph_inventory": len(set("".join(vi)))}
    streams = {
        ("D1_CONTRACT_HOMO", "PLINY"): enc_contract_homo(plain["PLINY"], HOMO_SEED["PLINY"]),
        ("D1_CONTRACT_HOMO", "ITTB"): enc_contract_homo(plain["ITTB"], HOMO_SEED["ITTB"]),
        ("D2_ABJAD", "PLINY"): enc_abjad(plain["PLINY"]),
        ("D2_ABJAD", "ITTB"): enc_abjad(plain["ITTB"]),
        ("D3_VIETNAMESE", "VI1"): vi,
        ("D3_VIETNAMESE", "VI2"): vi[N_USED:],
    }
    cells = {m: {} for m in MECH}
    labels = {m: {} for m in MECH}
    meta = {m: {} for m in MECH}
    for (m, c), stream in streams.items():
        text, used = EB.pour(stream, vms)
        assert used == N_USED
        toks = stream[:used]
        md = {"tokens_used": used, "glyph_inventory_size": len(set("".join(toks))), "types_used": len(set(toks))}
        if m == "D1_CONTRACT_HOMO":
            code = [(s + k).upper() for s, k in (contract(t) for t in plain[c][:used])]
            md["meaning_retention_homophones_collapsed"] = retention(plain[c][:used], code)
        elif m == "D2_ABJAD":
            md["meaning_retention"] = retention(plain[c][:used], toks)
        res = EB.analyse_corpus(text)
        res["g5_sensitivity_descriptive"] = EC.sensitivity(res["verdicts"])
        res["vms_level_density"] = vms_level(res)
        cells[m][c] = res
        labels[m][c] = res["label"]
        meta[m][c] = md
        print(m, c, res["label"], "I7:", [round(res["per_layout"][L]["items"]["I7_NEAR_REPEAT"]["real"], 3)
                                           for L in E8.LANGS],
              {e: v["failed_pairs"] for e, v in res["verdicts"].items()
               if e in ("G0_bag", "G5_calibrated_selfcitation_closure")}, flush=True)
    out = {"experiment_id": "E008d", "evidence_class": "FROZEN_CONTROL",
           "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "code_commit_at_run": E8.head(),
           "vms_layout_source": {"git_blob_sha1": E8.git_blob_sha1(raw), "sha256": hashlib.sha256(raw).hexdigest()},
           "sources": src, "reused_code": {"E008_run": "c1529a4", "E011_run": "15c935f", "E008b_run": "d06c80e",
                                           "E008c_run": "1b75b38"},
           "mechanisms": {m: list(cs) for m, cs in MECH.items()}, "items": list(EB.ITEMS),
           "entrants": list(EB.ENTRANTS), "alpha": EB.ALPHA,
           "seeds": {"generation": list(GEN_SEEDS), "bootstrap": BOOT_SEED, "calibration": list(E11.CAL_SEEDS),
                     "B": EB.B, "homophone_choice": HOMO_SEED},
           "software": {"python": platform.python_version(), "numpy": np.__version__},
           "encoding_meta": meta, "labels": labels, "H017": h017(labels), "cells": cells}
    E8.jdump(EXP / "results.json", out)
    print(json.dumps({"labels": labels, "H017": out["H017"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
