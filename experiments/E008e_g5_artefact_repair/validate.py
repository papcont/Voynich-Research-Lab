"""Independent validator for E008e results.json.

Imports no run.py. Instead it:

- re-derives the streams with the E008c and E008d *validators'* encoders;
- re-pours them with E008's validator layout;
- recomputes all real items with E008's independent `items()`;
- recomputes the λ selection (PLAN §1 R1 + Amendment 001) with its own code;
- checks the FAIL arithmetic, verdicts, labels, outcomes and H018.
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from voynichlab.latin import conllu_tokens, tei_book_tokens  # noqa: E402


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V8 = _load("v8", "experiments/E008_mechanism_competition/validate.py")
VC = _load("vc", "experiments/E008c_c_family_encoding_control/validate.py")
VD = _load("vd", "experiments/E008d_dense_neighbourhood_controls/validate.py")

ENTRANTS = ["G0_bag", "G5", "G5B", "G5C", "G5R"]
VARIANTS = ["G5", "G5B", "G5C", "G5R"]
CTRL = ["I1_EDGE_MI", "I3_LINE_START_JSD", "I4_LINE_END_JSD", "I5_LEN_MEAN", "I6_EXACT_REPEAT", "I7_NEAR_REPEAT"]
GRID = [0, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500]
MECHS = {"PLAIN": ["PLINY", "ITTB"], "C1_HOMOPHONIC": ["PLINY", "ITTB"], "C2_VERBOSE": ["PLINY", "ITTB"],
         "C3_ABBREV": ["PLINY", "ITTB"], "D1_CONTRACT_HOMO": ["PLINY", "ITTB"], "D2_ABJAD": ["PLINY", "ITTB"],
         "D3_VIETNAMESE": ["VI1", "VI2"]}
N = 25564
errs: list[str] = []


def check(c, m):
    if not c:
        errs.append(m)


def pairs_of(lines_by_folio):
    out = {}
    for f, lines in lines_by_folio.items():
        d = {}
        for ln in lines:
            for i in range(len(ln) - 1):
                key = (ln[i][-1], ln[i + 1][0])
                d[key] = d.get(key, 0) + 1
        out[f] = d
    return out


def lam_select(train):
    per = pairs_of(train)
    tot = {}
    for d in per.values():
        for k, v in d.items():
            tot[k] = tot.get(k, 0) + v
    score = {lam: 0.0 for lam in GRID}
    for h in sorted(per):
        rest = {k: v - per[h].get(k, 0) for k, v in tot.items()}
        rest = {k: v for k, v in rest.items() if v > 0}
        nl, mf = {}, {}
        for (l, f), v in rest.items():
            nl[l] = nl.get(l, 0) + v
            mf[f] = mf.get(f, 0) + v
        T = sum(mf.values())
        for (l, f), k in per[h].items():
            if l not in nl or f not in mf:
                continue
            for lam in GRID:
                q = (rest.get((l, f), 0) + lam * mf[f] / T) / (nl[l] + lam)
                score[lam] = score[lam] + k * math.log(q) if q > 0 else -math.inf
    return max(GRID, key=lambda lam: (score[lam], -lam))


def check_cell(tag, cell, text, pairs, alpha):
    check(abs(cell["alpha"] - alpha) < 1e-15, f"{tag} alpha")
    for L in ("A", "B"):
        pl = cell["per_layout"][L]
        ev = {f: v for f, v in text[L].items() if V8.arm_of(f) != "HOLD"}
        tr = {f: v for f, v in text[L].items() if V8.arm_of(f) == "HOLD"}
        check(pl["eval_folios"] == len(ev) and pl["train_folios"] == len(tr), f"{tag} {L} arms")
        ri, ti = V8.items(ev), V8.items(tr)
        lam = lam_select(tr)
        for v in ("G5B", "G5R"):
            check(pl["calibration"][v]["lambda"]["lambda"] == lam, f"{tag} {L} {v} lambda")
        for v in VARIANTS:
            check(len(pl["calibration"][v]["trace"]) == 8, f"{tag} {L} {v} iterations")
            for e, q in pl["calibration"][v]["final_params_e_q"].values():
                check(0 <= e <= 0.95 and 0 <= q <= 0.95 and e + q <= 0.95 + 1e-12, f"{tag} {L} {v} bounds")
        for k in [kk for (LL, kk) in pairs if LL == L]:
            rec = pl["items"][k]
            check(V8.close(rec["real"], ri[k]), f"{tag} {L} {k} real")
            check(V8.close(rec["train_real"], ti[k]), f"{tag} {L} {k} train")
            if rec["real"] is not None:
                check(V8.close(rec["C_ref"], ti[k] - ri[k]), f"{tag} {L} {k} C_ref")
            for e in ENTRANTS:
                x = rec["entrants"][e]
                if x["gen_undefined"] or rec["real"] is None:
                    check(x["fail"] == bool(x["gen_undefined"] and rec["real"] is not None), f"{tag} {L} {k} {e} undef")
                    continue
                lo, hi = x["ci"]
                exp = ((lo > 0) or (hi < 0)) and abs(x["D"]) > abs(rec["C_ref"]) and not x["unstable"]
                check(x["fail"] == exp, f"{tag} {L} {k} {e} fail arithmetic")
                check(V8.close(x["D"], x["gen_mean"] - rec["real"]), f"{tag} {L} {k} {e} D")
    rej = {}
    for e in ENTRANTS:
        fails = [[L, k] for (L, k) in pairs if cell["per_layout"][L]["items"][k]["entrants"][e]["fail"]]
        check(cell["verdicts"][e]["failed_pairs"] == fails, f"{tag} {e} pairs")
        check(cell["verdicts"][e]["verdict"] == ("REJECTED" if fails else "NOT_REJECTED"), f"{tag} {e} verdict")
        rej[e] = bool(fails)
    labs = {v: ("SPECIFIC" if rej[v] else "UNDERPOWERED" if not rej["G0_bag"] else "NOT_SPECIFIC") for v in VARIANTS}
    check(cell["labels"] == labs, f"{tag} labels")
    return rej, labs


def pour(stream, layouts):
    i, text = 0, {}
    for L in ("A", "B"):
        text[L] = {}
        for f, ns in layouts[L]:
            text[L][f] = []
            for n in ns:
                text[L][f].append(stream[i:i + n])
                i += n
    return text, i


def main():
    r = json.loads((EXP / "results.json").read_text(encoding="utf-8"))
    sd = r["seeds"]
    check(sd["generation"] == [20261300 + s for s in range(5)] and sd["bootstrap"] == 20261305 and sd["B"] == 2000
          and sd["calibration"] == [20261230 + i for i in range(8)], "seeds")
    check(r["lambda_grid"] == GRID and r["entrants"] == ENTRANTS and r["mechanisms"] == MECHS, "config")
    check(r["vms_source"]["git_blob_sha1"] == V8.BLOB, "VMS blob")
    vms = V8.load()
    s1 = json.loads((ROOT / "experiments/E008_mechanism_competition/stage1.json").read_text(encoding="utf-8"))
    vms_pairs = s1["informative_pairs"]
    vms_text = {L: {f: vms[L][f] for f in sorted(vms[L])} for L in ("A", "B")}
    vrej, _ = check_cell("VMS", r["vms"], vms_text, vms_pairs, 0.05 / 13)
    layouts = {L: [(f, [len(x) for x in vms[L][f]]) for f in sorted(vms[L])] for L in ("A", "B")}
    plain = {"PLINY": tei_book_tokens(ROOT / "data/raw/phi0978.phi001.perseus-lat2.xml", range(20, 28)),
             "ITTB": conllu_tokens(ROOT / "data/raw/la_ittb-ud-train.conllu")}
    vi = VD.vi_tokens()
    streams = {}
    for c, hs, ds in (("PLINY", 20261270, 20261290), ("ITTB", 20261271, 20261291)):
        streams[("PLAIN", c)] = plain[c]
        streams[("C1_HOMOPHONIC", c)] = VC.homophonic(plain[c], hs)
        streams[("C2_VERBOSE", c)] = VC.verbose(plain[c])
        streams[("C3_ABBREV", c)] = VC.abbrev(plain[c])
        streams[("D1_CONTRACT_HOMO", c)] = VD.d1(plain[c], ds)
        streams[("D2_ABJAD", c)] = VD.d2(plain[c])
    streams[("D3_VIETNAMESE", "VI1")] = vi[:N]
    streams[("D3_VIETNAMESE", "VI2")] = vi[N:2 * N]
    ctrl_pairs = [[L, k] for L in ("A", "B") for k in CTRL]
    labels = {m: {} for m in MECHS}
    for (m, c), st in streams.items():
        text, used = pour(st, layouts)
        check(used == N, f"{m} {c} used")
        _, labs = check_cell(f"{m} {c}", r["cells"][m][c], text, ctrl_pairs, 0.05 / 12)
        labels[m][c] = labs
        check(r["labels"][m][c] == labs, f"{m} {c} top-level labels")
    outs = {}
    for v in VARIANTS:
        if vrej[v]:
            outs[v] = "VMS_FIT_LOST"
        elif any(all(labels[m][c][v] == "NOT_SPECIFIC" for c in cs) for m, cs in MECHS.items()):
            outs[v] = "COLLAPSES"
        else:
            outs[v] = "SURVIVES"
    check(r["outcome_by_variant_descriptive"] == outs and r["outcome"] == outs["G5R"], "outcomes")
    check(r["H018"] == ("SUPPORTED" if outs["G5R"] == "SURVIVES" else "FALSIFIED"), "H018")
    if errs:
        print("E008e VALIDATION FAILED")
        for x in errs[:50]:
            print(" -", x)
        return 1
    print("E008e VALIDATION PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
