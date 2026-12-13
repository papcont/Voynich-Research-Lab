"""E008c — C-family encoding controls (frozen PLAN.md).

Imports experiments/E008b_latin_specificity_control/run.py (extraction, pouring,
compare, labels) unchanged; only its generation/bootstrap seeds are overridden
with the E008c values, as the plan states.

Run:      python experiments/E008c_c_family_encoding_control/run.py
Selftest: python experiments/E008c_c_family_encoding_control/run.py --selftest
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("e008brun", ROOT / "experiments/E008b_latin_specificity_control/run.py")
EB = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(EB)
E8, E11 = EB.E8, EB.E11

GEN_SEEDS = tuple(20261260 + s for s in range(5))
BOOT_SEED = 20261265
EB.GEN_SEEDS, EB.BOOT_SEED = GEN_SEEDS, BOOT_SEED
HOMO_SEED = {"PLINY": 20261270, "ITTB": 20261271}
VERBOSE_SEED = 20261271
SCHEMES = ("C1_HOMOPHONIC", "C2_VERBOSE", "C3_ABBREV")
CORPORA = ("PLINY", "ITTB")
LETTERS = "abcdefghijklmnopqrstuvwxyz"
VOWELS = set("aeiouy")
SYMBOLS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


def homophonic_table():
    table, k = {}, 0
    for ch in LETTERS:
        n = 2 if ch in VOWELS else 1
        table[ch] = SYMBOLS[k:k + n]
        k += n
    return table


def enc_homophonic(tokens, seed):
    table = homophonic_table()
    n = sum(1 for t in tokens for ch in t if ch in VOWELS)
    draws = np.random.default_rng(seed).integers(0, 2, size=n)
    out, j = [], 0
    for t in tokens:
        w = []
        for ch in t:
            if ch in VOWELS:
                w.append(table[ch][int(draws[j])])
                j += 1
            else:
                w.append(table[ch])
        out.append("".join(w))
    assert j == n
    return out


def verbose_table():
    codes = [a + b for a in "ABCDEF" for b in "ABCDEF"]
    perm = np.random.default_rng(VERBOSE_SEED).permutation(36)
    return {ch: codes[int(perm[i])] for i, ch in enumerate(LETTERS)}


def enc_verbose(tokens):
    table = verbose_table()
    return ["".join(table[ch] for ch in t) for t in tokens]


def enc_abbrev(tokens):
    return [(t[:3] + t[-1] + "9").upper() if len(t) >= 5 else t.upper() for t in tokens]


def encode(scheme, tokens, corpus):
    if scheme == "C1_HOMOPHONIC":
        return enc_homophonic(tokens, HOMO_SEED[corpus])
    if scheme == "C2_VERBOSE":
        return enc_verbose(tokens)
    if scheme == "C3_ABBREV":
        return enc_abbrev(tokens)
    raise ValueError(scheme)


def h016(labels):
    """labels[scheme][corpus] -> H016 status (PLAN §1)."""
    if any(all(labels[s][c] == "NOT_SPECIFIC" for c in CORPORA) for s in SCHEMES):
        return "SUPPORTED"
    if all(labels[s][c] == "SPECIFIC" for s in SCHEMES for c in CORPORA):
        return "FALSIFIED"
    return "INCONCLUSIVE"


def sensitivity(verdicts):
    f = verdicts["G5_calibrated_selfcitation_closure"]["failed_pairs"]
    return {"without_I7": [p for p in f if p[1] != "I7_NEAR_REPEAT"],
            "without_I4": [p for p in f if p[1] != "I4_LINE_END_JSD"],
            "without_I7_I4": [p for p in f if p[1] not in ("I7_NEAR_REPEAT", "I4_LINE_END_JSD")]}


def selftest():
    t = homophonic_table()
    assert len(set("".join(t.values()))) == 32 and t["a"] == "AB" and t["b"] == "C"
    v = verbose_table()
    assert len(set(v.values())) == 26 and all(len(c) == 2 for c in v.values())
    assert enc_abbrev(["et", "herba", "radicis"]) == ["ET", "HERA9", "RADS9"]
    toks = ["aqua", "vino", "et", "herba"] * 50
    h1, h2 = enc_homophonic(toks, 1), enc_homophonic(toks, 1)
    assert h1 == h2 and len(h1) == len(toks) and all(len(a) == len(b) for a, b in zip(h1, toks))
    assert len(set(h1[0::4])) > 1  # homophony creates variants of one word
    for s in SCHEMES:
        for x in encode(s, toks, "PLINY"):
            assert "qo" not in x and x == x.upper()
    labs = {s: {c: "SPECIFIC" for c in CORPORA} for s in SCHEMES}
    assert h016(labs) == "FALSIFIED"
    labs["C3_ABBREV"] = {"PLINY": "NOT_SPECIFIC", "ITTB": "NOT_SPECIFIC"}
    assert h016(labs) == "SUPPORTED"
    labs["C3_ABBREV"]["ITTB"] = "UNDERPOWERED"
    assert h016(labs) == "INCONCLUSIVE"
    assert EB.GEN_SEEDS == GEN_SEEDS and EB.BOOT_SEED == BOOT_SEED
    print("E008c run.selftest OK (synthetic only)")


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
    plain, src_meta = {}, {}
    for name in CORPORA:
        path, blob = EB.SOURCES[name]
        data = path.read_bytes()
        if E8.git_blob_sha1(data) != blob:
            raise SystemExit(f"{name} source identity mismatch")
        plain[name] = EB.extract(name)
        src_meta[name] = {"git_blob_sha1": blob, "sha256": hashlib.sha256(data).hexdigest(),
                          "tokens_extracted": len(plain[name])}
    cells, labels, meta = {}, {s: {} for s in SCHEMES}, {s: {} for s in SCHEMES}
    for s in SCHEMES:
        cells[s] = {}
        for c in CORPORA:
            enc = encode(s, plain[c], c)
            assert len(enc) == len(plain[c])
            text, used = EB.pour(enc, vms)
            used_toks = enc[:used]
            meta[s][c] = {"tokens_used": used, "glyph_inventory_size": len(set("".join(used_toks))),
                          "types_used": len(set(used_toks)), "plain_types_used": len(set(plain[c][:used]))}
            res = EB.analyse_corpus(text)
            res["g5_sensitivity_descriptive"] = sensitivity(res["verdicts"])
            cells[s][c] = res
            labels[s][c] = res["label"]
            print(s, c, res["label"], {e: v["failed_pairs"] for e, v in res["verdicts"].items()
                                       if e in ("G0_bag", "G5_calibrated_selfcitation_closure")}, flush=True)
    out = {"experiment_id": "E008c", "evidence_class": "FROZEN_CONTROL",
           "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "code_commit_at_run": E8.head(),
           "vms_layout_source": {"git_blob_sha1": E8.git_blob_sha1(raw), "sha256": hashlib.sha256(raw).hexdigest()},
           "sources": src_meta, "reused_code": {"E008_run": "c1529a4", "E011_run": "15c935f", "E008b_run": "d06c80e"},
           "schemes": list(SCHEMES), "items": list(EB.ITEMS), "entrants": list(EB.ENTRANTS), "alpha": EB.ALPHA,
           "seeds": {"generation": list(GEN_SEEDS), "bootstrap": BOOT_SEED, "calibration": list(E11.CAL_SEEDS),
                     "B": EB.B, "homophone_choice": HOMO_SEED, "verbose_table": VERBOSE_SEED},
           "software": {"python": platform.python_version(), "numpy": np.__version__},
           "encoding_meta": meta, "labels": labels, "H016": h016(labels), "cells": cells}
    E8.jdump(EXP / "results.json", out)
    print(json.dumps({"labels": labels, "H016": out["H016"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
