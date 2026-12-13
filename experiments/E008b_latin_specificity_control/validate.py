"""Independent validator for E008b results.json.

Does not import E008b, E011 or E008 run.py. Uses:

- E008's independent validator, for the VMS layout (`load`), the folio arms
  (`arm_of`) and the item implementation (`items`);
- voynichlab.latin, for token extraction only.

ITTB extraction is cross-checked with a second, minimal CoNLL-U reader.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from voynichlab.latin import conllu_tokens, tei_book_tokens  # noqa: E402

_spec = importlib.util.spec_from_file_location("e008val", ROOT / "experiments/E008_mechanism_competition/validate.py")
V8 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V8)

ITEMS = ["I1_EDGE_MI", "I3_LINE_START_JSD", "I4_LINE_END_JSD", "I5_LEN_MEAN", "I6_EXACT_REPEAT", "I7_NEAR_REPEAT"]
ENTRANTS = ["G0_bag", "G1_2", "G3S_selfcitation_place_rules", "G1_2E", "G5_calibrated_selfcitation_closure"]
BLOBS = {"PLINY": ("data/raw/phi0978.phi001.perseus-lat2.xml", "01c917eafaec4a75da3704c86c97274dee82bdbc"),
         "ITTB": ("data/raw/la_ittb-ud-train.conllu", "710eb569fcc14184ad8340dfb0a92759b666275d")}
errs: list[str] = []


def check(c, m):
    if not c:
        errs.append(m)


def blob(b):
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def ittb_alt(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if len(f) >= 2 and re.fullmatch(r"\d+", f[0]):
            s = unicodedata.normalize("NFKD", f[1].replace("æ", "ae").replace("Æ", "ae")
                                      .replace("œ", "oe").replace("Œ", "oe"))
            s = "".join(c for c in s if not unicodedata.combining(c)).lower()
            out += re.findall("[a-z]+", s)
    return out


def main():
    r = json.loads((EXP / "results.json").read_text(encoding="utf-8"))
    check(abs(r["alpha"] - 0.05 / 12) < 1e-15, "alpha")
    check(r["items"] == ITEMS and r["entrants"] == ENTRANTS, "items/entrants")
    check(r["seeds"]["generation"] == [20261240 + s for s in range(5)] and r["seeds"]["bootstrap"] == 20261245
          and r["seeds"]["calibration"] == [20261230 + i for i in range(8)] and r["seeds"]["B"] == 2000, "seeds")
    check(r["vms_layout_source"]["git_blob_sha1"] == V8.BLOB, "VMS blob")
    vms = V8.load()
    layouts = {L: [(f, [len(x) for x in vms[L][f]]) for f in sorted(vms[L])] for L in ("A", "B")}
    labels = {}
    for name, (rel, want) in BLOBS.items():
        p = ROOT / rel
        check(blob(p.read_bytes()) == want and r["sources"][name]["git_blob_sha1"] == want, f"{name} blob")
        toks = tei_book_tokens(p, range(20, 28)) if name == "PLINY" else conllu_tokens(p)
        if name == "ITTB":
            check(toks == ittb_alt(p), "ITTB alternative extraction differs")
        check(r["sources"][name]["tokens_extracted"] == len(toks), f"{name} tokens_extracted")
        # independent pour: A then B, sorted folios, consecutive from 0
        i, text = 0, {}
        for L in ("A", "B"):
            text[L] = {}
            for f, ns in layouts[L]:
                text[L][f] = []
                for n in ns:
                    text[L][f].append(toks[i:i + n])
                    check(len(text[L][f][-1]) == n, f"{name} {L} {f} short line")
                    i += n
        check(r["sources"][name]["tokens_used"] == i, f"{name} tokens_used")
        res = r["corpora"][name]
        for L in ("A", "B"):
            pl = res["per_layout"][L]
            ev = {f: v for f, v in text[L].items() if V8.arm_of(f) != "HOLD"}
            tr = {f: v for f, v in text[L].items() if V8.arm_of(f) == "HOLD"}
            check(pl["eval_folios"] == len(ev) and pl["train_folios"] == len(tr), f"{name} {L} arms")
            check(pl["eval_tokens"] == sum(len(x) for v in ev.values() for x in v), f"{name} {L} eval tokens")
            check(pl["train_tokens"] == sum(len(x) for v in tr.values() for x in v), f"{name} {L} train tokens")
            ri, ti = V8.items(ev), V8.items(tr)
            for e_q in pl["g5_calibration"]["final_params_e_q"].values():
                e, q = e_q
                check(0 <= e <= 0.95 and 0 <= q <= 0.95 and e + q <= 0.95 + 1e-12, f"{name} {L} cal bounds")
            check(len(pl["g5_calibration"]["trace"]) == 8, f"{name} {L} calibration iterations")
            check(set(pl["items"]) == set(ITEMS), f"{name} {L} item set")
            for k in ITEMS:
                rec = pl["items"][k]
                check(V8.close(rec["real"], ri[k]), f"{name} {L} {k} real")
                check(V8.close(rec["train_real"], ti[k]), f"{name} {L} {k} train")
                if rec["real"] is not None:
                    check(V8.close(rec["C_ref"], ti[k] - ri[k]), f"{name} {L} {k} C_ref")
                for e in ENTRANTS:
                    x = rec["entrants"][e]
                    if x["gen_undefined"] or rec["real"] is None:
                        check(x["fail"] == bool(x["gen_undefined"] and rec["real"] is not None),
                              f"{name} {L} {k} {e} undefined rule")
                        continue
                    lo, hi = x["ci"]
                    exp = ((lo > 0) or (hi < 0)) and abs(x["D"]) > abs(rec["C_ref"]) and not x["unstable"]
                    check(x["fail"] == exp, f"{name} {L} {k} {e} fail arithmetic")
                    check(V8.close(x["D"], x["gen_mean"] - rec["real"]), f"{name} {L} {k} {e} D")
                    check(V8.close(x["gen_mean"], sum(x["gen_reps"]) / len(x["gen_reps"])), f"{name} {L} {k} {e} mean")
        rej = {}
        for e in ENTRANTS:
            fails = [[L, k] for L in ("A", "B") for k in ITEMS if res["per_layout"][L]["items"][k]["entrants"][e]["fail"]]
            check(res["verdicts"][e]["failed_pairs"] == fails, f"{name} verdict pairs {e}")
            rej[e] = bool(fails)
            check(res["verdicts"][e]["verdict"] == ("REJECTED" if fails else "NOT_REJECTED"), f"{name} verdict {e}")
        lab = ("SPECIFIC" if rej["G5_calibrated_selfcitation_closure"]
               else "UNDERPOWERED" if not rej["G0_bag"] else "NOT_SPECIFIC")
        check(res["label"] == lab and r["labels"][name] == lab, f"{name} label")
        labels[name] = lab
    a, b = labels["PLINY"], labels["ITTB"]
    h = ("INCONCLUSIVE" if "UNDERPOWERED" in (a, b) else "SUPPORTED" if a == b == "SPECIFIC"
         else "FALSIFIED" if a == b == "NOT_SPECIFIC" else "MIXED")
    check(r["H015"] == h, "H015")
    if errs:
        print("E008b VALIDATION FAILED")
        for x in errs[:50]:
            print(" -", x)
        return 1
    print("E008b VALIDATION PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
