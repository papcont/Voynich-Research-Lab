"""Independent validator for E011 results.json.

Does not import E011 run.py or E008 run.py. Uses the independent item
implementation from E008's validator, recomputes the real-text items on the
role-swapped arms, re-derives the closure tables, and checks α, the FAIL
arithmetic, the verdicts, H013/H014 and the calibration constraints.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("e008val", ROOT / "experiments/E008_mechanism_competition/validate.py")
V8 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V8)

ENTRANTS = ["G1_2", "G3S_selfcitation_place_rules", "G1_2E", "G5_calibrated_selfcitation_closure"]
errs: list[str] = []


def check(c, m):
    if not c:
        errs.append(m)


def main():
    r = json.loads((EXP / "results.json").read_text(encoding="utf-8"))
    s1 = json.loads((ROOT / "experiments/E008_mechanism_competition/stage1.json").read_text(encoding="utf-8"))
    pairs = s1["informative_pairs"]
    check(r["pairs"] == pairs and len(pairs) == 13, "pairs must be E008 Stage-1 set")
    check(abs(r["alpha"] - 0.05 / 13) < 1e-15, "alpha")
    check(r["source"]["git_blob_sha1"] == V8.BLOB, "source blob")
    check(r["seeds"]["generation"] == [20261220 + s for s in range(5)] and r["seeds"]["bootstrap"] == 20261225
          and r["seeds"]["calibration"] == [20261230 + i for i in range(8)], "seeds")
    data = V8.load()
    for L in ("A", "B"):
        pl = r["per_language"][L]
        ev = {f: v for f, v in data[L].items() if V8.arm_of(f) != "HOLD"}
        tr = {f: v for f, v in data[L].items() if V8.arm_of(f) == "HOLD"}
        check(pl["eval_folios"] == len(ev) and pl["train_folios"] == len(tr), f"{L} arms")
        check(pl["eval_tokens"] == sum(len(x) for v in ev.values() for x in v), f"{L} eval tokens")
        ri, ti = V8.items(ev), V8.items(tr)
        # closure tables
        marg, cond = Counter(), defaultdict(Counter)
        for lines in tr.values():
            for ln in lines:
                if len(ln) >= 2:
                    marg[ln[-1][-1]] += 1
                    if len(ln[-1]) >= 2:
                        cond[ln[-1][-2]][ln[-1][-1]] += 1
        check(pl["closure_tables"]["marginal"] == dict(marg), f"{L} closure marginal")
        check(pl["closure_tables"]["conditional"] == {c: dict(v) for c, v in cond.items()}, f"{L} closure cond")
        cal = pl["g5_calibration"]
        check(len(cal["trace"]) == 8, f"{L} calibration iterations")
        for c, (e, q) in cal["final_params_e_q"].items():
            check(0 <= e <= 0.95 and 0 <= q <= 0.95 and e + q <= 0.95 + 1e-12, f"{L} cal bounds {c}")
        for k, rec in pl["items"].items():
            check(V8.close(rec["real"], ri[k]), f"{L} {k} real")
            check(V8.close(pl["train_real"][k], ti[k]), f"{L} {k} train")
            check(V8.close(rec["C_ref"], ti[k] - ri[k]), f"{L} {k} C_ref")
            check(rec["informative"] == ([L, k] in pairs), f"{L} {k} informative flag")
            for e in ENTRANTS:
                x = rec["entrants"][e]
                if x["gen_undefined"]:
                    check(x["fail"], f"{L} {k} {e} undefined must fail")
                    continue
                lo, hi = x["ci"]
                exp = ((lo > 0) or (hi < 0)) and abs(x["D"]) > abs(rec["C_ref"]) and not x["unstable"]
                check(x["fail"] == exp, f"{L} {k} {e} fail arithmetic")
                check(V8.close(x["D"], x["gen_mean"] - rec["real"]), f"{L} {k} {e} D")
    rej = []
    for e in ENTRANTS:
        fails = [p for p in pairs if r["per_language"][p[0]]["items"][p[1]]["entrants"][e]["fail"]]
        check(r["verdicts"][e]["failed_pairs"] == fails, f"verdict pairs {e}")
        check(r["verdicts"][e]["verdict"] == ("REJECTED" if fails else "NOT_REJECTED"), f"verdict {e}")
        if fails:
            rej.append(e)
    check(r["outcome"] == ("ALL_REJECTED" if len(rej) == 4 else "NONE_REJECTED" if not rej else "DISCRIMINATING"),
          "outcome")
    check(r["H013"] == ("FALSIFIED" if "G5_calibrated_selfcitation_closure" in rej else "NOT_FALSIFIED"), "H013")
    i4 = [L for L in ("A", "B") if r["per_language"][L]["items"]["I4_LINE_END_JSD"]["entrants"]["G1_2E"]["fail"]]
    check(r["H014"] == ("FALSIFIED" if i4 else "NOT_FALSIFIED"), "H014")
    if errs:
        print("E011 VALIDATION FAILED")
        for x in errs[:50]:
            print(" -", x)
        return 1
    print("E011 VALIDATION PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
