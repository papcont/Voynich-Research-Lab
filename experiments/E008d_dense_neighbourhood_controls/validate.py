"""Independent validator for E008d results.json.

Does not import any experiment run.py. What it does:

- re-implements D1 and D2 and a second Vietnamese tokeniser;
- re-pours the text with the E008 validator's VMS layout;
- recomputes every real TRAIN/EVAL item with E008's independent `items()`;
- checks the FAIL arithmetic, the verdicts, the labels, H017 and the
  meaning-retention numbers.
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from voynichlab.latin import conllu_tokens, tei_book_tokens  # noqa: E402

_spec = importlib.util.spec_from_file_location("e008val", ROOT / "experiments/E008_mechanism_competition/validate.py")
V8 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V8)

ITEMS = ["I1_EDGE_MI", "I3_LINE_START_JSD", "I4_LINE_END_JSD", "I5_LEN_MEAN", "I6_EXACT_REPEAT", "I7_NEAR_REPEAT"]
ENTRANTS = ["G0_bag", "G1_2", "G3S_selfcitation_place_rules", "G1_2E", "G5_calibrated_selfcitation_closure"]
MECH = {"D1_CONTRACT_HOMO": ["PLINY", "ITTB"], "D2_ABJAD": ["PLINY", "ITTB"], "D3_VIETNAMESE": ["VI1", "VI2"]}
N = 25564
errs: list[str] = []


def check(c, m):
    if not c:
        errs.append(m)


def d1(tokens, seed):
    syms = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
    tab, k = {}, 0
    for ch in map(chr, range(97, 123)):
        w = 2 if ch in "aeiouy" else 1
        tab[ch] = syms[k:k + w]
        k += w
    kept = [(t[:3] + t[-1], "9") if len(t) > 4 else (t, "") for t in tokens]
    n = sum(ch in "aeiouy" for s, _ in kept for ch in s)
    draws = iter(np.random.default_rng(seed).integers(0, 2, size=n).tolist())
    return ["".join(tab[ch][next(draws)] if len(tab[ch]) == 2 else tab[ch][0] for ch in s) + m for s, m in kept]


def d2(tokens):
    return [t[0].upper() + "".join(c.upper() for c in t[1:] if c not in "aeiouy") for t in tokens]


def vi_tokens():
    out = []
    for name in ("vi_vtb-ud-train.conllu", "vi_vtb-ud-dev.conllu", "vi_vtb-ud-test.conllu"):
        for line in (ROOT / "data/raw" / name).read_text(encoding="utf-8").split("\n"):
            f = line.split("\t")
            if len(f) < 2 or not f[0].isdigit():
                continue
            cur = ""
            for ch in unicodedata.normalize("NFD", f[1].lower()):
                if ("a" <= ch <= "z") or ch == "đ":
                    cur += ch
                elif "̀" <= ch <= "ͯ" and cur:
                    cur += ch
                else:
                    if cur:
                        out.append(cur.upper())
                    cur = ""
            if cur:
                out.append(cur.upper())
    return out


def retention(plain, code):
    m = defaultdict(Counter)
    for p, c in zip(plain, code):
        m[c][p] += 1
    amb = sum(sum(v.values()) for v in m.values() if len(v) > 1) / len(plain)
    h = -sum(x * math.log2(x / sum(v.values())) for v in m.values() for x in v.values()) / len(plain)
    return amb, h


def main():
    r = json.loads((EXP / "results.json").read_text(encoding="utf-8"))
    check(abs(r["alpha"] - 0.05 / 12) < 1e-15, "alpha")
    check(r["items"] == ITEMS and r["entrants"] == ENTRANTS and r["mechanisms"] == MECH, "items/entrants/mech")
    sd = r["seeds"]
    check(sd["generation"] == [20261280 + s for s in range(5)] and sd["bootstrap"] == 20261285 and sd["B"] == 2000
          and sd["calibration"] == [20261230 + i for i in range(8)]
          and sd["homophone_choice"] == {"PLINY": 20261290, "ITTB": 20261291}, "seeds")
    check(r["vms_layout_source"]["git_blob_sha1"] == V8.BLOB, "VMS blob")
    vms = V8.load()
    layouts = {L: [(f, [len(x) for x in vms[L][f]]) for f in sorted(vms[L])] for L in ("A", "B")}
    plain = {"PLINY": tei_book_tokens(ROOT / "data/raw/phi0978.phi001.perseus-lat2.xml", range(20, 28)),
             "ITTB": conllu_tokens(ROOT / "data/raw/la_ittb-ud-train.conllu")}
    vi = vi_tokens()
    check(r["sources"]["VIETNAMESE"]["tokens_extracted"] == len(vi), "VI token count")
    streams = {("D1_CONTRACT_HOMO", "PLINY"): d1(plain["PLINY"], 20261290),
               ("D1_CONTRACT_HOMO", "ITTB"): d1(plain["ITTB"], 20261291),
               ("D2_ABJAD", "PLINY"): d2(plain["PLINY"]), ("D2_ABJAD", "ITTB"): d2(plain["ITTB"]),
               ("D3_VIETNAMESE", "VI1"): vi[:N], ("D3_VIETNAMESE", "VI2"): vi[N:2 * N]}
    labels = {m: {} for m in MECH}
    for (m, c), enc in streams.items():
        i, text = 0, {}
        for L in ("A", "B"):
            text[L] = {}
            for f, ns in layouts[L]:
                text[L][f] = [enc[i + sum(ns[:j]): i + sum(ns[:j + 1])] for j in range(len(ns))]
                i += sum(ns)
        check(i == N, f"{m} {c} used")
        md = r["encoding_meta"][m][c]
        check(md["types_used"] == len(set(enc[:N])), f"{m} {c} types")
        if m == "D1_CONTRACT_HOMO":
            code = [(t[:3] + t[-1] + "9").upper() if len(t) > 4 else t.upper() for t in plain[c][:N]]
            amb, h = retention(plain[c][:N], code)
            rr = md["meaning_retention_homophones_collapsed"]
            check(V8.close(rr["ambiguous_token_fraction"], amb) and V8.close(rr["H_plain_given_code_bits"], h),
                  f"{m} {c} retention")
        if m == "D2_ABJAD":
            amb, h = retention(plain[c][:N], enc[:N])
            rr = md["meaning_retention"]
            check(V8.close(rr["ambiguous_token_fraction"], amb) and V8.close(rr["H_plain_given_code_bits"], h),
                  f"{m} {c} retention")
        cell = r["cells"][m][c]
        for L in ("A", "B"):
            pl = cell["per_layout"][L]
            ev = {f: v for f, v in text[L].items() if V8.arm_of(f) != "HOLD"}
            tr = {f: v for f, v in text[L].items() if V8.arm_of(f) == "HOLD"}
            check(pl["eval_folios"] == len(ev) and pl["train_folios"] == len(tr), f"{m} {c} {L} arms")
            ri, ti = V8.items(ev), V8.items(tr)
            for e, q in pl["g5_calibration"]["final_params_e_q"].values():
                check(0 <= e <= 0.95 and 0 <= q <= 0.95 and e + q <= 0.95 + 1e-12, f"{m} {c} {L} cal bounds")
            for k in ITEMS:
                rec = pl["items"][k]
                check(V8.close(rec["real"], ri[k]), f"{m} {c} {L} {k} real")
                check(V8.close(rec["train_real"], ti[k]), f"{m} {c} {L} {k} train")
                if rec["real"] is not None:
                    check(V8.close(rec["C_ref"], ti[k] - ri[k]), f"{m} {c} {L} {k} C_ref")
                for e in ENTRANTS:
                    x = rec["entrants"][e]
                    if x["gen_undefined"] or rec["real"] is None:
                        check(x["fail"] == bool(x["gen_undefined"] and rec["real"] is not None),
                              f"{m} {c} {L} {k} {e} undefined")
                        continue
                    lo, hi = x["ci"]
                    exp = ((lo > 0) or (hi < 0)) and abs(x["D"]) > abs(rec["C_ref"]) and not x["unstable"]
                    check(x["fail"] == exp, f"{m} {c} {L} {k} {e} fail arithmetic")
                    check(V8.close(x["D"], x["gen_mean"] - rec["real"]), f"{m} {c} {L} {k} {e} D")
        check(cell["vms_level_density"] == all(cell["per_layout"][L]["items"]["I7_NEAR_REPEAT"]["real"] >= 0.20
                                               for L in ("A", "B")), f"{m} {c} vms flag")
        rej = {}
        for e in ENTRANTS:
            fails = [[L, k] for L in ("A", "B") for k in ITEMS
                     if cell["per_layout"][L]["items"][k]["entrants"][e]["fail"]]
            check(cell["verdicts"][e]["failed_pairs"] == fails, f"{m} {c} pairs {e}")
            check(cell["verdicts"][e]["verdict"] == ("REJECTED" if fails else "NOT_REJECTED"), f"{m} {c} {e}")
            rej[e] = bool(fails)
        lab = ("SPECIFIC" if rej["G5_calibrated_selfcitation_closure"]
               else "UNDERPOWERED" if not rej["G0_bag"] else "NOT_SPECIFIC")
        check(cell["label"] == lab and r["labels"][m][c] == lab, f"{m} {c} label")
        labels[m][c] = lab
    if any(all(labels[m][c] == "NOT_SPECIFIC" for c in cs) for m, cs in MECH.items()):
        h = "SUPPORTED"
    elif all(labels[m][c] == "SPECIFIC" for m, cs in MECH.items() for c in cs):
        h = "FALSIFIED"
    else:
        h = "INCONCLUSIVE"
    check(r["H017"] == h, "H017")
    if errs:
        print("E008d VALIDATION FAILED")
        for x in errs[:50]:
            print(" -", x)
        return 1
    print("E008d VALIDATION PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
