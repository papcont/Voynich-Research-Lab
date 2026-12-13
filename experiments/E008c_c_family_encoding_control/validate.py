"""Independent validator for E008c results.json.

Does not import any experiment run.py. Re-implements the three encoders from
PLAN §3, re-pours with E008's independent validator layout, recomputes every
real TRAIN/EVAL item with E008's independent `items()`, and checks FAIL
arithmetic, verdicts, labels and H016.
"""
from __future__ import annotations

import importlib.util
import json
import sys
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
SCHEMES = ["C1_HOMOPHONIC", "C2_VERBOSE", "C3_ABBREV"]
errs: list[str] = []


def check(c, m):
    if not c:
        errs.append(m)


def homophonic(tokens, seed):
    syms = iter("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
    tab = {}
    for ch in "abcdefghijklmnopqrstuvwxyz":
        tab[ch] = [next(syms), next(syms)] if ch in "aeiouy" else [next(syms)]
    n = sum(t.count(v) for t in tokens for v in "aeiouy")
    d = list(np.random.default_rng(seed).integers(0, 2, size=n))
    d.reverse()
    out = []
    for t in tokens:
        out.append("".join(tab[ch][d.pop()] if len(tab[ch]) == 2 else tab[ch][0] for ch in t))
    check(not d, "homophone draws not consumed exactly")
    return out


def verbose(tokens):
    codes = [x + y for x in "ABCDEF" for y in "ABCDEF"]
    p = np.random.default_rng(20261271).permutation(36)
    tab = {chr(ord("a") + i): codes[p[i]] for i in range(26)}
    return ["".join(map(tab.get, t)) for t in tokens]


def abbrev(tokens):
    return [t.upper() if len(t) < 5 else (t[:3] + t[-1]).upper() + "9" for t in tokens]


def main():
    r = json.loads((EXP / "results.json").read_text(encoding="utf-8"))
    check(abs(r["alpha"] - 0.05 / 12) < 1e-15, "alpha")
    check(r["items"] == ITEMS and r["entrants"] == ENTRANTS and r["schemes"] == SCHEMES, "items/entrants/schemes")
    sd = r["seeds"]
    check(sd["generation"] == [20261260 + s for s in range(5)] and sd["bootstrap"] == 20261265 and sd["B"] == 2000
          and sd["calibration"] == [20261230 + i for i in range(8)]
          and sd["homophone_choice"] == {"PLINY": 20261270, "ITTB": 20261271} and sd["verbose_table"] == 20261271,
          "seeds")
    check(r["vms_layout_source"]["git_blob_sha1"] == V8.BLOB, "VMS blob")
    vms = V8.load()
    layouts = {L: [(f, [len(x) for x in vms[L][f]]) for f in sorted(vms[L])] for L in ("A", "B")}
    plain = {"PLINY": tei_book_tokens(ROOT / "data/raw/phi0978.phi001.perseus-lat2.xml", range(20, 28)),
             "ITTB": conllu_tokens(ROOT / "data/raw/la_ittb-ud-train.conllu")}
    for c in plain:
        check(r["sources"][c]["tokens_extracted"] == len(plain[c]), f"{c} tokens")
    labels = {}
    for s in SCHEMES:
        labels[s] = {}
        for c in ("PLINY", "ITTB"):
            enc = (homophonic(plain[c], {"PLINY": 20261270, "ITTB": 20261271}[c]) if s == "C1_HOMOPHONIC"
                   else verbose(plain[c]) if s == "C2_VERBOSE" else abbrev(plain[c]))
            i, text = 0, {}
            for L in ("A", "B"):
                text[L] = {}
                for f, ns in layouts[L]:
                    text[L][f] = []
                    for n in ns:
                        text[L][f].append(enc[i:i + n])
                        i += n
            meta = r["encoding_meta"][s][c]
            check(meta["tokens_used"] == i, f"{s} {c} tokens_used")
            check(meta["types_used"] == len(set(enc[:i])), f"{s} {c} types")
            check(meta["glyph_inventory_size"] == len(set("".join(enc[:i]))), f"{s} {c} glyphs")
            cell = r["cells"][s][c]
            for L in ("A", "B"):
                pl = cell["per_layout"][L]
                ev = {f: v for f, v in text[L].items() if V8.arm_of(f) != "HOLD"}
                tr = {f: v for f, v in text[L].items() if V8.arm_of(f) == "HOLD"}
                check(pl["eval_folios"] == len(ev) and pl["train_folios"] == len(tr), f"{s} {c} {L} arms")
                ri, ti = V8.items(ev), V8.items(tr)
                check(len(pl["g5_calibration"]["trace"]) == 8, f"{s} {c} {L} cal iterations")
                for e, q in pl["g5_calibration"]["final_params_e_q"].values():
                    check(0 <= e <= 0.95 and 0 <= q <= 0.95 and e + q <= 0.95 + 1e-12, f"{s} {c} {L} cal bounds")
                for k in ITEMS:
                    rec = pl["items"][k]
                    check(V8.close(rec["real"], ri[k]), f"{s} {c} {L} {k} real")
                    check(V8.close(rec["train_real"], ti[k]), f"{s} {c} {L} {k} train")
                    if rec["real"] is not None:
                        check(V8.close(rec["C_ref"], ti[k] - ri[k]), f"{s} {c} {L} {k} C_ref")
                    for e in ENTRANTS:
                        x = rec["entrants"][e]
                        if x["gen_undefined"] or rec["real"] is None:
                            check(x["fail"] == bool(x["gen_undefined"] and rec["real"] is not None),
                                  f"{s} {c} {L} {k} {e} undefined rule")
                            continue
                        lo, hi = x["ci"]
                        exp = ((lo > 0) or (hi < 0)) and abs(x["D"]) > abs(rec["C_ref"]) and not x["unstable"]
                        check(x["fail"] == exp, f"{s} {c} {L} {k} {e} fail arithmetic")
                        check(V8.close(x["D"], x["gen_mean"] - rec["real"]), f"{s} {c} {L} {k} {e} D")
            rej = {}
            for e in ENTRANTS:
                fails = [[L, k] for L in ("A", "B") for k in ITEMS
                         if cell["per_layout"][L]["items"][k]["entrants"][e]["fail"]]
                check(cell["verdicts"][e]["failed_pairs"] == fails, f"{s} {c} pairs {e}")
                check(cell["verdicts"][e]["verdict"] == ("REJECTED" if fails else "NOT_REJECTED"), f"{s} {c} {e}")
                rej[e] = bool(fails)
            lab = ("SPECIFIC" if rej["G5_calibrated_selfcitation_closure"]
                   else "UNDERPOWERED" if not rej["G0_bag"] else "NOT_SPECIFIC")
            check(cell["label"] == lab and r["labels"][s][c] == lab, f"{s} {c} label")
            labels[s][c] = lab
    if any(all(labels[s][c] == "NOT_SPECIFIC" for c in ("PLINY", "ITTB")) for s in SCHEMES):
        h = "SUPPORTED"
    elif all(labels[s][c] == "SPECIFIC" for s in SCHEMES for c in ("PLINY", "ITTB")):
        h = "FALSIFIED"
    else:
        h = "INCONCLUSIVE"
    check(r["H016"] == h, "H016")
    if errs:
        print("E008c VALIDATION FAILED")
        for x in errs[:50]:
            print(" -", x)
        return 1
    print("E008c VALIDATION PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
