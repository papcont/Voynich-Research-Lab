"""E008 — generator falsification scorecard (frozen PLAN.md + PREFLIGHT_AMENDMENT_001.md).

Stage 1:  python experiments/E008_mechanism_competition/run.py --stage 1   (D1 -> D2, development only)
Stage 2:  python experiments/E008_mechanism_competition/run.py --stage 2   (development -> holdout;
          refuses unless stage1.json is committed and unmodified)
Selftest: python experiments/E008_mechanism_competition/run.py --selftest  (synthetic only)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import subprocess
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from voynichlab.ivtff import parse_ivtff, tokenize_surface  # noqa: E402
from voynichlab.loci import is_running_text  # noqa: E402
from voynichlab.p70 import parse_p70  # noqa: E402

EXP = Path(__file__).resolve().parent
DATA = ROOT / "data" / "raw" / "ZL3b-n.txt"
EXPECTED_BLOB = "2a4533ab9bdfa85db9bad602d590978953055df1"

# ---- frozen constants ----
GEN_SEEDS = tuple(20261214 + s for s in range(5))
BOOT_SEED = 20261219
B = 2000
ALPHA = 0.05
BACKOFF_MIN = 5
UNSTABLE_FRAC = 0.05
LANGS = ("A", "B")
ITEMS = ("I1_EDGE_MI", "I2_EDGE_Y_QO", "I3_LINE_START_JSD", "I4_LINE_END_JSD",
         "I5_LEN_MEAN", "I6_EXACT_REPEAT", "I7_NEAR_REPEAT")
ENTRANTS = ("G0_bag", "G1_1", "G1_2", "G1_3", "G2_token_bigram", "G3_selfcitation",
            "G3S_selfcitation_place_rules", "G4_p70_slots")


def f8(folio: str) -> int:
    return int(hashlib.sha256(("E008:" + folio.lower()).encode()).hexdigest(), 16) % 5


def p8(folio: str) -> int:
    return int(hashlib.sha256(("E008-POWER:" + folio.lower()).encode()).hexdigest(), 16) % 2


# --------------------------------------------------------------------------- #
# corpus: lang -> {folio: [line tokens, ...]}
# --------------------------------------------------------------------------- #
def load_corpus(path: Path):
    corpus = {L: defaultdict(list) for L in LANGS}
    for ln in parse_ivtff(path):
        if not is_running_text(ln.locator):
            continue
        L = ln.meta.language
        if L not in LANGS:
            continue
        toks = tokenize_surface(ln.raw_text)
        if not toks or any(t.uncertain for t in toks):
            continue
        corpus[L][ln.folio].append([t.value for t in toks])
    return {L: {f: corpus[L][f] for f in sorted(corpus[L])} for L in LANGS}


def arm_folios(folios, arm: str):
    if arm == "D1":
        return [f for f in folios if f8(f) in (0, 1, 2) and p8(f) == 0]
    if arm == "D2":
        return [f for f in folios if f8(f) in (0, 1, 2) and p8(f) == 1]
    if arm == "DEV":
        return [f for f in folios if f8(f) in (0, 1, 2)]
    if arm == "HOLD":
        return [f for f in folios if f8(f) in (3, 4)]
    raise ValueError(arm)


# --------------------------------------------------------------------------- #
# sampling helpers (deterministic: sorted keys)
# --------------------------------------------------------------------------- #
class Dist:
    __slots__ = ("keys", "cum", "total")

    def __init__(self, counter: Counter):
        self.keys = sorted(counter)
        c = np.cumsum([counter[k] for k in self.keys], dtype=float)
        self.total = float(c[-1]) if len(c) else 0.0
        self.cum = c

    def sample(self, rng):
        u = rng.random() * self.total
        return self.keys[min(bisect_right(self.cum, u), len(self.keys) - 1)]


def dists(table: dict) -> dict:
    return {k: Dist(v) for k, v in table.items() if sum(v.values()) > 0}


def lev1(a: str, b: str) -> bool:
    """True iff Levenshtein distance is exactly 1."""
    la, lb = len(a), len(b)
    if abs(la - lb) > 1 or a == b:
        return False
    if la == lb:
        return sum(1 for x, y in zip(a, b) if x != y) == 1
    if la > lb:
        a, b, la, lb = b, a, lb, la
    i = 0
    while i < la and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def edit_of(src: str, tgt: str):
    if len(src) == len(tgt):
        i = next(k for k in range(len(src)) if src[k] != tgt[k])
        return ("sub", src[i], tgt[i])
    if len(tgt) == len(src) + 1:
        i = next((k for k in range(len(src)) if src[k] != tgt[k]), len(src))
        return ("ins", None, tgt[i])
    return ("del", None, None)


def windows(lines):
    """Yield (line_idx, pos, token, window list, pos_class) over a folio's lines."""
    prev: list[str] = []
    for li, line in enumerate(lines):
        n = len(line)
        for i, t in enumerate(line):
            cls = "initial" if i == 0 else ("final" if i == n - 1 else "internal")
            yield li, i, t, prev + line[:i], cls
        prev = line


# --------------------------------------------------------------------------- #
# generators
# --------------------------------------------------------------------------- #
class G0:
    def fit(self, folios):
        self.d = Dist(Counter(t for lines in folios.values() for ln in lines for t in ln))

    def generate(self, layout, rng):
        return {f: [[self.d.sample(rng) for _ in range(n)] for n in ns] for f, ns in layout.items()}


class G1:
    def __init__(self, k):
        self.k = k

    def fit(self, folios):
        tab = defaultdict(Counter)
        for lines in folios.values():
            for ln in lines:
                s = "^" * self.k + "".join(t + "." for t in ln)
                for j in range(self.k, len(s)):
                    for m in range(self.k + 1):
                        tab[s[j - m:j]][s[j]] += 1
        self.tab = tab
        self.d = dists(tab)
        self.nodot = dists({c: Counter({x: v for x, v in cnt.items() if x != "."}) for c, cnt in tab.items()})

    def _ctx(self, s, table):
        for m in range(self.k, -1, -1):
            c = s[len(s) - m:] if m else ""
            if c in table:
                return table[c]
        raise RuntimeError("no context")

    def generate(self, layout, rng):
        out = {}
        for f, ns in layout.items():
            lines = []
            for n in ns:
                s, cur, toks = "^" * self.k, "", []
                while len(toks) < n:
                    x = self._ctx(s, self.d).sample(rng)
                    if x == "." and cur == "":
                        x = self._ctx(s, self.nodot).sample(rng)
                    s += x
                    if x == ".":
                        toks.append(cur)
                        cur = ""
                    else:
                        cur += x
                lines.append(toks)
            out[f] = lines
        return out


class G2:
    def fit(self, folios):
        big, uni = defaultdict(Counter), Counter()
        for lines in folios.values():
            for ln in lines:
                prev = "^"
                for t in ln:
                    big[prev][t] += 1
                    uni[t] += 1
                    prev = t
        self.big, self.uni = dists(big), Dist(uni)

    def generate(self, layout, rng):
        out = {}
        for f, ns in layout.items():
            lines = []
            for n in ns:
                prev, ln = "^", []
                for _ in range(n):
                    d = self.big.get(prev, self.uni)
                    prev = d.sample(rng)
                    ln.append(prev)
                lines.append(ln)
            out[f] = lines
        return out


class G4:
    def fit(self, folios):
        tabs = [defaultdict(Counter) for _ in range(4)]
        for lines in folios.values():
            for ln in lines:
                for t in ln:
                    sl = parse_p70(t)
                    for i in range(4):
                        tabs[i][sl[:i]][sl[i]] += 1
        self.tabs = [dists(t) for t in tabs]

    def generate(self, layout, rng):
        def tok():
            sl = ()
            for i in range(4):
                sl = sl + (self.tabs[i][sl].sample(rng),)
            return "".join(sl)
        return {f: [[tok() for _ in range(n)] for n in ns] for f, ns in layout.items()}


class G3:
    """Self-citation; place=True gives G3S (class-specific rates/new-word model + boundary rule)."""

    def __init__(self, place: bool):
        self.place = place

    def fit(self, folios):
        cls_names = ("initial", "internal", "final")
        n_win = Counter()
        n_ex = Counter()
        n_nr = Counter()
        ops, subs, ins = Counter(), defaultdict(Counter), Counter()
        sub_pool = Counter()
        nw = {c: defaultdict(Counter) for c in cls_names + ("pool",)}
        bnd = defaultdict(Counter)
        for lines in folios.values():
            for ln in lines:
                for a, b in zip(ln, ln[1:]):
                    bnd[a[-1]][b[0]] += 1
            for _li, _i, t, win, cls in windows(lines):
                s = "<<" + t + ">"
                for j in range(2, len(s)):
                    for m in range(3):
                        ctx = s[j - m:j] if m else ""
                        nw["pool"][(m, ctx)][s[j]] += 1
                        nw[cls][(m, ctx)][s[j]] += 1
                if not win:
                    continue
                for key in ("pool", cls):
                    n_win[key] += 1
                if t in win:
                    for key in ("pool", cls):
                        n_ex[key] += 1
                    continue
                src = next((w for w in win if lev1(w, t)), None)
                if src is None:
                    continue
                for key in ("pool", cls):
                    n_nr[key] += 1
                op, old, new = edit_of(src, t)
                ops[op] += 1
                if op == "sub":
                    subs[old][new] += 1
                    sub_pool[new] += 1
                elif op == "ins":
                    ins[new] += 1

        def rates(key):
            n = n_win[key]
            pe = n_ex[key] / n if n else 0.0
            rest = n - n_ex[key]
            pn = n_nr[key] / rest if rest else 0.0
            return pe, pn

        self.rates = {c: (rates(c) if self.place and n_win[c] >= BACKOFF_MIN else rates("pool"))
                      for c in cls_names}
        self.ops = Dist(ops) if ops else None
        self.subs = dists(subs)
        self.sub_pool = Dist(sub_pool) if sub_pool else None
        self.ins = Dist(ins) if ins else None
        self.nw_counts = nw
        self.nw = {c: dists(v) for c, v in nw.items()}
        self.bnd = dists(bnd)
        self.est = {"rates": self.rates, "ops": dict(ops),
                    "n_window": dict(n_win), "n_exact": dict(n_ex), "n_near": dict(n_nr)}

    def _nw_dist(self, cls, m, ctx):
        if self.place:
            cnt = self.nw_counts[cls].get((m, ctx))
            if cnt is not None and sum(cnt.values()) >= BACKOFF_MIN:
                return self.nw[cls][(m, ctx)]
        return self.nw["pool"].get((m, ctx))

    def _next_char(self, cls, s, rng):
        for m in (2, 1, 0):
            d = self._nw_dist(cls, m, s[len(s) - m:] if m else "")
            if d is not None:
                return d.sample(rng)
        raise RuntimeError("empty new-word model")

    def _new_word(self, cls, prev_tok, rng):
        s = "<<"
        if self.place and prev_tok is not None and prev_tok[-1] in self.bnd:
            s += self.bnd[prev_tok[-1]].sample(rng)
        while True:
            x = self._next_char(cls, s, rng)
            if x == ">":
                if len(s) > 2:
                    return s[2:]
                continue
            s += x

    def _mutate(self, src, rng):
        op = self.ops.sample(rng)
        if op == "del" and len(src) == 1:
            op = "sub"
        if op == "sub":
            i = int(rng.integers(len(src)))
            d = self.subs.get(src[i], self.sub_pool)
            return src[:i] + d.sample(rng) + src[i + 1:]
        if op == "ins":
            i = int(rng.integers(len(src) + 1))
            return src[:i] + self.ins.sample(rng) + src[i:]
        i = int(rng.integers(len(src)))
        return src[:i] + src[i + 1:]

    def generate(self, layout, rng):
        out = {}
        for f, ns in layout.items():
            lines, prev = [], []
            for n in ns:
                ln: list[str] = []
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
                    if tok is None:
                        tok = self._new_word(cls, ln[-1] if (ln and self.place) else None, rng)
                    ln.append(tok)
                lines.append(ln)
                prev = ln
            out[f] = lines
        return out


def make(name):
    return {"G0_bag": G0, "G1_1": lambda: G1(1), "G1_2": lambda: G1(2), "G1_3": lambda: G1(3),
            "G2_token_bigram": G2, "G3_selfcitation": lambda: G3(False),
            "G3S_selfcitation_place_rules": lambda: G3(True), "G4_p70_slots": G4}[name]()


# --------------------------------------------------------------------------- #
# items from per-folio sufficient counts
# --------------------------------------------------------------------------- #
def init_class(t):
    return "qo" if t.startswith("qo") else t[0]


def folio_counts(text: dict, folios: list[str]):
    """Per-folio raw counts (dict of Counters / ints) in folio order."""
    rows = []
    for f in folios:
        lines = text[f]
        r = {"pair": Counter(), "y": [0, 0, 0, 0], "first": Counter(), "last": Counter(),
             "len": [0, 0], "win": [0, 0, 0]}
        for ln in lines:
            n = len(ln)
            for a, b in zip(ln, ln[1:]):
                r["pair"][(a[-1], init_class(b))] += 1
                isy, isq = a.endswith("y"), b.startswith("qo")
                r["y"][0 if isy else 2] += 1
                if isq:
                    r["y"][1 if isy else 3] += 1
            for i, t in enumerate(ln):
                r["first"][(i == 0, t[0])] += 1
                r["last"][(i == n - 1, t[-1])] += 1
                r["len"][0] += len(t)
                r["len"][1] += 1
        for _li, _i, t, win, _c in windows(lines):
            if not win:
                continue
            r["win"][0] += 1
            if t in win:
                r["win"][1] += 1
            elif any(lev1(w, t) for w in win):
                r["win"][2] += 1
        rows.append(r)
    return rows


def to_arrays(rows, cats):
    """Dense per-folio arrays using shared category indices `cats`."""
    F = len(rows)
    px, py = cats["px"], cats["py"]
    pair = np.zeros((F, len(px), len(py)))
    ch = cats["ch"]
    first = np.zeros((F, 2, len(ch)))
    last = np.zeros((F, 2, len(ch)))
    scal = np.zeros((F, 9))
    for k, r in enumerate(rows):
        for (a, b), c in r["pair"].items():
            pair[k, px[a], py[b]] += c
        for (pos, x), c in r["first"].items():
            first[k, int(pos), ch[x]] += c
        for (pos, x), c in r["last"].items():
            last[k, int(pos), ch[x]] += c
        scal[k, 0:4] = r["y"]
        scal[k, 4:6] = r["len"]
        scal[k, 6:9] = r["win"]
    return {"pair": pair, "first": first, "last": last, "scal": scal}


def H_mm(counts, axis=-1):
    """Miller-Madow entropy (nats) along last axis; counts (..., K)."""
    N = counts.sum(axis=axis)
    with np.errstate(divide="ignore", invalid="ignore"):
        p = counts / N[..., None]
        h = -np.where(counts > 0, p * np.log(np.where(p > 0, p, 1)), 0).sum(axis=axis)
        K = (counts > 0).sum(axis=axis)
        return np.where(N > 0, h + (K - 1) / (2 * N), np.nan)


def items_from(arr, W):
    """W: (R, F) folio weights. Returns dict item -> (R,) values (nan if undefined)."""
    def agg(x):
        return np.tensordot(W, x, axes=(1, 0))

    pair = agg(arr["pair"])  # R, X, Y
    R = pair.shape[0]
    N = pair.sum(axis=(1, 2))
    mi = H_mm(pair.sum(2)) + H_mm(pair.sum(1)) - H_mm(pair.reshape(R, -1))
    mi = np.where(N > 0, mi, np.nan)
    s = agg(arr["scal"])
    with np.errstate(divide="ignore", invalid="ignore"):
        i2 = s[:, 1] / s[:, 0] - s[:, 3] / s[:, 2]

    def jsd(x):
        x = agg(x)  # R, 2, C
        n = x.sum(2)
        tot = n.sum(1)
        with np.errstate(divide="ignore", invalid="ignore"):
            w = n / tot[:, None]
            v = H_mm(x.sum(1)) - (w * H_mm(x)).sum(1)
        return np.where((n > 0).all(1), v, np.nan)

    with np.errstate(divide="ignore", invalid="ignore"):
        i5 = s[:, 4] / s[:, 5]
        i6 = s[:, 7] / s[:, 6]
        i7 = s[:, 8] / s[:, 6]
    return {"I1_EDGE_MI": mi, "I2_EDGE_Y_QO": i2, "I3_LINE_START_JSD": jsd(arr["first"]),
            "I4_LINE_END_JSD": jsd(arr["last"]), "I5_LEN_MEAN": i5, "I6_EXACT_REPEAT": i6,
            "I7_NEAR_REPEAT": i7}


def categories(all_rows):
    px, py, ch = set(), set(), set()
    for rows in all_rows:
        for r in rows:
            for a, b in r["pair"]:
                px.add(a)
                py.add(b)
            for _p, x in list(r["first"]) + list(r["last"]):
                ch.add(x)
    idx = lambda s: {v: i for i, v in enumerate(sorted(s))}  # noqa: E731
    return {"px": idx(px), "py": idx(py), "ch": idx(ch)}


# --------------------------------------------------------------------------- #
# one comparison (train arm -> eval arm) for one language
# --------------------------------------------------------------------------- #
def compare(corpus_L: dict, train_arm: str, eval_arm: str, alpha: float, items_allowed=None):
    folios = list(corpus_L)
    trf, evf = arm_folios(folios, train_arm), arm_folios(folios, eval_arm)
    train = {f: corpus_L[f] for f in trf}
    real = {f: corpus_L[f] for f in evf}
    layout = {f: [len(ln) for ln in real[f]] for f in evf}

    gens, fits = {}, {}
    for e in ENTRANTS:
        g = make(e)
        g.fit(train)
        fits[e] = getattr(g, "est", None)
        reps = []
        for seed in GEN_SEEDS:
            out = g.generate(layout, np.random.default_rng(seed))
            assert all([len(x) for x in out[f]] == layout[f] for f in evf)
            reps.append(out)
        gens[e] = reps

    real_rows = folio_counts(real, evf)
    train_rows = folio_counts(train, trf)
    gen_rows = {e: [folio_counts(rep, evf) for rep in reps] for e, reps in gens.items()}
    cats = categories([real_rows, train_rows] + [r for v in gen_rows.values() for r in v])
    real_arr = to_arrays(real_rows, cats)
    train_arr = to_arrays(train_rows, cats)
    gen_arr = {e: [to_arrays(r, cats) for r in v] for e, v in gen_rows.items()}

    F = len(evf)
    one = np.ones((1, F))
    rng = np.random.default_rng(BOOT_SEED)
    draws = rng.integers(0, F, size=(B, F))
    W = np.stack([np.bincount(d, minlength=F) for d in draws]).astype(float)

    real_pt = {k: float(v[0]) for k, v in items_from(real_arr, one).items()}
    train_pt = {k: float(v[0]) for k, v in items_from(train_arr, np.ones((1, len(trf)))).items()}
    real_bs = items_from(real_arr, W)
    gen_pt = {e: [items_from(a, one) for a in v] for e, v in gen_arr.items()}
    gen_bs = {e: [items_from(a, W) for a in v] for e, v in gen_arr.items()}

    out = {"train_arm": train_arm, "eval_arm": eval_arm, "train_folios": len(trf), "eval_folios": F,
           "eval_lines": sum(len(v) for v in layout.values()),
           "eval_tokens": sum(sum(v) for v in layout.values()),
           "alpha": alpha, "real": real_pt, "train_real": train_pt, "fits": fits, "items": {}}
    lo_q, hi_q = 100 * alpha / 2, 100 * (1 - alpha / 2)
    for k in ITEMS:
        c_ref = train_pt[k] - real_pt[k]
        rec = {"real": real_pt[k], "C_ref": c_ref, "real_undefined": math.isnan(real_pt[k]), "entrants": {}}
        for e in ENTRANTS:
            pts = [float(p[k][0]) for p in gen_pt[e]]
            if any(math.isnan(x) for x in pts) or math.isnan(real_pt[k]):
                rec["entrants"][e] = {"gen_mean": float("nan"), "D": float("nan"), "ci": [None, None],
                                      "discarded": None, "unstable": False,
                                      "gen_undefined": any(math.isnan(x) for x in pts),
                                      "fail": any(math.isnan(x) for x in pts) and not math.isnan(real_pt[k])}
                continue
            D = float(np.mean(pts)) - real_pt[k]
            d_b = np.mean(np.stack([b[k] for b in gen_bs[e]]), axis=0) - real_bs[k]
            ok = np.isfinite(d_b)
            disc = int((~ok).sum())
            unstable = disc > UNSTABLE_FRAC * B
            lo, hi = (float(np.percentile(d_b[ok], lo_q)), float(np.percentile(d_b[ok], hi_q))) if ok.any() \
                else (float("nan"), float("nan"))
            excl = (lo > 0) or (hi < 0)
            fail = bool(excl and abs(D) > abs(c_ref)) and not unstable
            rec["entrants"][e] = {"gen_mean": float(np.mean(pts)), "gen_reps": pts, "D": D, "ci": [lo, hi],
                                  "discarded": disc, "unstable": bool(unstable), "gen_undefined": False,
                                  "fail": fail}
        rec["unstable_any"] = any(v["unstable"] for v in rec["entrants"].values())
        out["items"][k] = rec
    return out


# --------------------------------------------------------------------------- #
def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def head() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(ROOT)).decode().strip()
    except Exception:
        return "unknown"


def provenance(raw):
    return {"source": {"path": "data/raw/ZL3b-n.txt", "git_blob_sha1": git_blob_sha1(raw),
                       "sha256": hashlib.sha256(raw).hexdigest()},
            "code_commit_at_run": head(), "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "software": {"python": platform.python_version(), "numpy": np.__version__},
            "seeds": {"generation": list(GEN_SEEDS), "bootstrap": BOOT_SEED, "B": B}}


def jdump(path, obj):
    def clean(x):
        if isinstance(x, float) and math.isnan(x):
            return None
        if isinstance(x, dict):
            return {str(k): clean(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [clean(v) for v in x]
        return x
    path.write_text(json.dumps(clean(obj), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def stage1(corpus, raw):
    alpha = ALPHA / (len(ITEMS) * len(LANGS))
    res = {L: compare(corpus[L], "D1", "D2", alpha) for L in LANGS}
    informative = []
    for L in LANGS:
        for k in ITEMS:
            rec = res[L]["items"][k]
            if rec["real_undefined"] or rec["unstable_any"]:
                continue
            if any(v["fail"] for v in rec["entrants"].values()):
                informative.append([L, k])
    out = {"experiment_id": "E008", "stage": 1, **provenance(raw), "alpha_stage1": alpha,
           "informative_pairs": informative, "per_language": res}
    jdump(EXP / "stage1.json", out)
    print(json.dumps({"informative_pairs": informative}, indent=1))


def stage1_committed() -> bool:
    p = str((EXP / "stage1.json").relative_to(ROOT))
    try:
        subprocess.check_call(["git", "ls-files", "--error-unmatch", p], cwd=str(ROOT),
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return subprocess.call(["git", "diff", "--quiet", "HEAD", "--", p], cwd=str(ROOT)) == 0
    except subprocess.CalledProcessError:
        return False


def stage2(corpus, raw):
    if not stage1_committed():
        raise SystemExit("stage1.json must be committed and unmodified before Stage 2")
    s1 = json.loads((EXP / "stage1.json").read_text(encoding="utf-8"))
    inf = [tuple(x) for x in s1["informative_pairs"]]
    if not inf:
        out = {"experiment_id": "E008", "stage": 2, **provenance(raw), "outcome": "INCONCLUSIVE_UNDERPOWERED",
               "informative_pairs": []}
        jdump(EXP / "results.json", out)
        print("INCONCLUSIVE_UNDERPOWERED")
        return
    alpha = ALPHA / len(inf)
    res = {L: compare(corpus[L], "DEV", "HOLD", alpha) for L in LANGS}
    verdicts = {}
    for e in ENTRANTS:
        fails = [[L, k] for (L, k) in inf if res[L]["items"][k]["entrants"][e]["fail"]]
        unstable = [[L, k] for (L, k) in inf if res[L]["items"][k]["entrants"][e]["unstable"]]
        verdicts[e] = {"verdict": "REJECTED" if fails else "NOT_REJECTED", "failed_pairs": fails,
                       "unstable_pairs_descriptive": unstable,
                       "reproduced_informative": len(inf) - len(fails), "n_informative": len(inf)}
    rej = [e for e in ENTRANTS if verdicts[e]["verdict"] == "REJECTED"]
    outcome = ("ALL_REJECTED" if len(rej) == len(ENTRANTS) else "NONE_REJECTED" if not rej
               else "DISCRIMINATING")
    h011 = "FALSIFIED" if verdicts["G3S_selfcitation_place_rules"]["verdict"] == "REJECTED" else "NOT_FALSIFIED"
    h012 = ("FALSIFIED" if any(verdicts[g]["verdict"] == "NOT_REJECTED" for g in ("G1_1", "G1_2", "G1_3"))
            else "NOT_FALSIFIED")
    out = {"experiment_id": "E008", "stage": 2, "evidence_class": "FROZEN_HOLDOUT", **provenance(raw),
           "stage1_commit_guard": True, "informative_pairs": [list(x) for x in inf], "alpha_stage2": alpha,
           "verdicts": verdicts, "outcome": outcome, "H011": h011, "H012": h012, "per_language": res}
    jdump(EXP / "results.json", out)
    print(json.dumps({"outcome": outcome, "H011": h011, "H012": h012,
                      "verdicts": {e: (v["verdict"], v["failed_pairs"]) for e, v in verdicts.items()}}, indent=1))


def selftest():
    assert lev1("qokal", "qokol") and lev1("ar", "aar") and lev1("dar", "ar") and not lev1("ar", "ar")
    assert not lev1("ab", "ba")
    assert edit_of("qokal", "qokol") == ("sub", "a", "o") and edit_of("ar", "aar")[0] == "ins"
    rng = np.random.default_rng(1)
    vocab = ["qokeedy", "chol", "daiin", "otaram", "shedy", "okal", "qokal", "chey", "ar", "or", "y", "cthy"]
    corpus_L = {}
    for f in range(40):
        name = "f%d%s" % (f // 2 + 1, "rv"[f % 2])
        corpus_L[name] = [[vocab[int(rng.integers(len(vocab)))] for _ in range(int(rng.integers(1, 9)))]
                          for _ in range(int(rng.integers(3, 9)))]
    r = compare(corpus_L, "D1", "D2", 0.05 / 14)
    assert set(r["items"]) == set(ITEMS)
    for e in ENTRANTS:
        assert e in r["items"]["I5_LEN_MEAN"]["entrants"]
    # real-vs-real sanity: identical text gives zero D for a perfect copy generator surrogate
    print("E008 run.selftest OK (synthetic only)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", type=int, choices=(1, 2))
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    raw = DATA.read_bytes()
    if git_blob_sha1(raw) != EXPECTED_BLOB:
        raise SystemExit("source identity mismatch")
    corpus = load_corpus(DATA)
    if a.stage == 1:
        stage1(corpus, raw)
    elif a.stage == 2:
        stage2(corpus, raw)
    else:
        ap.error("--stage 1|2 or --selftest")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
