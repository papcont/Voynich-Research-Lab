"""Independent validator for E008 stage1.json and (if present) results.json.

Does not import run.py. Re-derives the population and splits, recomputes the
REAL-text item values (train and evaluation arms) with an independent
pure-Python implementation (nats, Miller-Madow), and checks α, the FAIL
arithmetic, the informative-pair selection, the verdicts and the outcome
labels from the reported numbers. Exits non-zero on any failure.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from voynichlab.ivtff import parse_ivtff, tokenize_surface  # noqa: E402

EXP = Path(__file__).resolve().parent
DATA = ROOT / "data" / "raw" / "ZL3b-n.txt"
BLOB = "2a4533ab9bdfa85db9bad602d590978953055df1"
ITEMS = ["I1_EDGE_MI", "I2_EDGE_Y_QO", "I3_LINE_START_JSD", "I4_LINE_END_JSD",
         "I5_LEN_MEAN", "I6_EXACT_REPEAT", "I7_NEAR_REPEAT"]
ENTRANTS = ["G0_bag", "G1_1", "G1_2", "G1_3", "G2_token_bigram", "G3_selfcitation",
            "G3S_selfcitation_place_rules", "G4_p70_slots"]
errs: list[str] = []


def check(c, m):
    if not c:
        errs.append(m)


def h(s, salt):
    return int(hashlib.sha256((salt + s.lower()).encode()).hexdigest(), 16)


def arm_of(f):
    if h(f, "E008:") % 5 in (3, 4):
        return "HOLD"
    return "D1" if h(f, "E008-POWER:") % 2 == 0 else "D2"


def load():
    data = defaultdict(lambda: defaultdict(list))
    for ln in parse_ivtff(DATA):
        loc = (ln.locator or "").lstrip("@+*=&~/!").rstrip("0123456789")
        if not loc.startswith("P") or ln.meta.language not in ("A", "B"):
            continue
        tk = tokenize_surface(ln.raw_text)
        if tk and all(not t.uncertain for t in tk):
            data[ln.meta.language][ln.folio].append([t.value for t in tk])
    return data


def Hmm(counter):
    n = sum(counter.values())
    if n == 0:
        return float("nan")
    k = sum(1 for v in counter.values() if v > 0)
    return -sum(v / n * math.log(v / n) for v in counter.values() if v) + (k - 1) / (2 * n)


def is_lev1(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def items(text):
    pairs, fx, fy = Counter(), Counter(), Counter()
    ny = nyq = nn = nnq = 0
    first = {True: Counter(), False: Counter()}
    last = {True: Counter(), False: Counter()}
    L = T = 0
    w = ex = nr = 0
    for f in sorted(text):
        prev = []
        for line in text[f]:
            for a, b in zip(line, line[1:]):
                c = "qo" if b.startswith("qo") else b[0]
                pairs[(a[-1], c)] += 1
                fx[a[-1]] += 1
                fy[c] += 1
                if a.endswith("y"):
                    ny += 1
                    nyq += b.startswith("qo")
                else:
                    nn += 1
                    nnq += b.startswith("qo")
            for i, t in enumerate(line):
                first[i == 0][t[0]] += 1
                last[i == len(line) - 1][t[-1]] += 1
                L += len(t)
                T += 1
                win = prev + line[:i]
                if win:
                    w += 1
                    if t in win:
                        ex += 1
                    elif any(is_lev1(t, x) for x in win):
                        nr += 1
            prev = line

    def jsd(d):
        a, b = d[True], d[False]
        na, nb = sum(a.values()), sum(b.values())
        if not na or not nb:
            return float("nan")
        return Hmm(a + b) - (na * Hmm(a) + nb * Hmm(b)) / (na + nb)

    return {"I1_EDGE_MI": Hmm(fx) + Hmm(fy) - Hmm(pairs),
            "I2_EDGE_Y_QO": (nyq / ny - nnq / nn) if ny and nn else float("nan"),
            "I3_LINE_START_JSD": jsd(first), "I4_LINE_END_JSD": jsd(last),
            "I5_LEN_MEAN": L / T, "I6_EXACT_REPEAT": ex / w, "I7_NEAR_REPEAT": nr / w}


def close(a, b):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) < 1e-9


def check_cmp(res_L, data_L, train_arms, eval_arm, alpha, tag):
    ev = {f: v for f, v in data_L.items() if arm_of(f) == eval_arm}
    tr = {f: v for f, v in data_L.items() if arm_of(f) in train_arms}
    check(res_L["eval_folios"] == len(ev), f"{tag} eval folios")
    check(res_L["eval_tokens"] == sum(len(l) for v in ev.values() for l in v), f"{tag} eval tokens")
    check(res_L["train_folios"] == len(tr), f"{tag} train folios")
    check(abs(res_L["alpha"] - alpha) < 1e-15, f"{tag} alpha")
    ri, ti = items(ev), items(tr)
    for k in ITEMS:
        rec = res_L["items"][k]
        check(close(rec["real"], ri[k]), f"{tag} {k} real {rec['real']} vs {ri[k]}")
        check(close(res_L["train_real"][k], ti[k]), f"{tag} {k} train {res_L['train_real'][k]} vs {ti[k]}")
        if rec["real"] is None:
            continue
        check(close(rec["C_ref"], ti[k] - ri[k]), f"{tag} {k} C_ref")
        for e in ENTRANTS:
            x = rec["entrants"][e]
            if x["gen_undefined"]:
                check(x["fail"] is True, f"{tag} {k} {e} undefined must fail")
                continue
            lo, hi = x["ci"]
            exp = ((lo > 0) or (hi < 0)) and abs(x["D"]) > abs(rec["C_ref"]) and not x["unstable"]
            check(x["fail"] == exp, f"{tag} {k} {e} fail arithmetic")
            check(close(x["D"], x["gen_mean"] - rec["real"]), f"{tag} {k} {e} D")
            check(x["unstable"] == (x["discarded"] > 0.05 * 2000), f"{tag} {k} {e} unstable")


def main():
    raw = DATA.read_bytes()
    check(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == BLOB, "source blob")
    data = load()
    s1 = json.loads((EXP / "stage1.json").read_text(encoding="utf-8"))
    check(s1["source"]["git_blob_sha1"] == BLOB, "stage1 blob")
    check(s1["seeds"]["generation"] == [20261214 + s for s in range(5)] and s1["seeds"]["bootstrap"] == 20261219,
          "seeds")
    a1 = 0.05 / 14
    check(abs(s1["alpha_stage1"] - a1) < 1e-15, "alpha stage1")
    inf = []
    for L in ("A", "B"):
        r = s1["per_language"][L]
        check_cmp(r, data[L], ("D1",), "D2", a1, f"S1/{L}")
        for k in ITEMS:
            rec = r["items"][k]
            if rec["real"] is None or rec["unstable_any"]:
                continue
            if any(v["fail"] for v in rec["entrants"].values()):
                inf.append([L, k])
    check(s1["informative_pairs"] == inf, "informative pairs")

    rp = EXP / "results.json"
    if rp.exists():
        r2 = json.loads(rp.read_text(encoding="utf-8"))
        check(r2["informative_pairs"] == inf, "stage2 uses stage1 informative set")
        if inf:
            a2 = 0.05 / len(inf)
            check(abs(r2["alpha_stage2"] - a2) < 1e-15, "alpha stage2")
            for L in ("A", "B"):
                check_cmp(r2["per_language"][L], data[L], ("D1", "D2"), "HOLD", a2, f"S2/{L}")
            rej = []
            for e in ENTRANTS:
                fails = [[L, k] for L, k in inf if r2["per_language"][L]["items"][k]["entrants"][e]["fail"]]
                v = r2["verdicts"][e]
                check(v["failed_pairs"] == fails, f"verdict pairs {e}")
                check(v["verdict"] == ("REJECTED" if fails else "NOT_REJECTED"), f"verdict {e}")
                if fails:
                    rej.append(e)
            exp = ("ALL_REJECTED" if len(rej) == len(ENTRANTS) else "NONE_REJECTED" if not rej
                   else "DISCRIMINATING")
            check(r2["outcome"] == exp, "outcome label")
            check(r2["H011"] == ("FALSIFIED" if "G3S_selfcitation_place_rules" in rej else "NOT_FALSIFIED"), "H011")
            check(r2["H012"] == ("FALSIFIED" if any(g not in rej for g in ("G1_1", "G1_2", "G1_3"))
                                 else "NOT_FALSIFIED"), "H012")
        else:
            check(r2["outcome"] == "INCONCLUSIVE_UNDERPOWERED", "underpowered label")

    if errs:
        print("E008 VALIDATION FAILED")
        for e in errs[:50]:
            print(" -", e)
        return 1
    print("E008 VALIDATION PASS" + (" (stage 1 only)" if not rp.exists() else " (stage 1 + 2)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
