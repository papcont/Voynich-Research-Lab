# E007 — Preflight Amendment 002 (pre-reveal implementation clarifications)

- Authored: **2026-12-13**, before any E007 target computation.
- Pre-reveal HEAD at authoring: **6722a57**.
- **No E007 target metric has been computed.** The corpus was fetched and its
  identity verified (git blob `2a4533ab9bdfa85db9bad602d590978953055df1`,
  sha256 `bf5b6d4a…eccafc`); nothing else was computed from it.

While implementing `run.py`, several operational points turned out to admit
more than one literal reading. Each is fixed here **before** the reveal. Every
resolution follows the wording of the frozen `PLAN.md` / Amendment 001 where
that wording exists. Where an alternative reading is also defensible, it is
computed as a **DESCRIPTIVE-ONLY sensitivity variant** that never enters the
gate, so neither reading can be chosen after seeing scores.

## 1. A5 (no gallows) — "gallows folded into core" (gate reading)

Gate reading = the frozen wording: parse with P70 layer A, then fold the
gallows into the core: `(p, g+c, s)`. The suffix parse is therefore identical
to P70's, and A5 is a pure ablation of the gallows slot. Because the parse
uses the gallows inventory, `model_bits(A5)` counts the prefix, gallows and
suffix inventories.

Descriptive sensitivity `A5_reparse`: longest prefix, then longest suffix from
the end of the remainder, with no gallows step (inventories: prefix + suffix).
The two readings differ only where a suffix could extend into gallows
characters (e.g. `cthe`: fold → `e`, reparse → `he`).

## 2. A6 (no suffix) — `(p, g, c+s)`

Folding the suffix into the core equals "no suffix step", so there is only one
reading. Inventories counted: prefix + gallows.

## 3. A7 (ch/sh not prefixes) — "such leading sequences fall into core" (gate reading)

The frozen §6 says: "P70 inventories minus `ch,sh` from prefix; such leading
sequences fall into core". Plain removal from the inventory would let `s` match
the start of every `sh…` token (`sh|ol` → `s|h…`). That contradicts "fall into
core". Gate reading: if the token starts with `ch` or `sh`, the prefix is `∅`.
Otherwise the prefix is the longest match from `(o, y, d, s, qo)`. Then gallows,
suffix and core follow as in P70. The literal strings `ch` and `sh` used by this
rule are counted in `model_bits(A7)`.

Descriptive sensitivity `A7_plain_removal`: longest-match prefix from
`(o, y, d, s, qo)` with no ch/sh guard.

## 4. A8 pool and fallback

- `pool[L]` = the list, **with multiplicity**, of P70 slot-length 4-tuples of
  every running-text strict token **occurrence** of length L in DEVELOPMENT
  folds {0,1,2}, **sorted ascending** (lexicographic tuple order). This makes
  the "empirical distribution" literal: index `int(digest,16) % len(pool[L])`
  samples tuples in proportion to their development frequency.
- Fallback fractions `(f_p, f_g, f_c, f_s)` = (total development characters in
  that slot) / (total development characters). Boundaries:
  `b1=round(L·f_p)`, `b2=max(b1, round(L·(f_p+f_g)))`,
  `b3=max(b2, round(L·(f_p+f_g+f_c)))`, each clamped to `[0, L]`.
  Python's `round` (banker's rounding) is used.
- `model_bits(A8)` follows Amendment 001 §4 exactly: `elias_gamma(seed+1) +
  elias_gamma(4)`. No inventory strings. The length pool is not charged,
  because the frozen rule does not charge it. This is noted as favourable to A8,
  which is the conservative direction for P70.

## 5. Inventory cost details (model_bits)

Only non-empty literal strings are charged; ∅/BARE is implicit. Each string `v`
costs `charcost(v, |Σ|) = (len(v)+1)·log2(|Σ|+1)`.

| model | literal inventories charged | n_slots |
|---|---|---|
| A0 | none | 1 |
| P70 | prefix(7) + gallows(8) + suffix(32) | 4 |
| A1 | prefix(7) | 2 |
| A2 | suffix(32) | 2 |
| A3 | none (positional rule) | 3 |
| A5 | prefix + gallows + suffix (fold reading) | 3 |
| A6 | prefix + gallows | 3 |
| A7 | prefix(o,y,d,s,qo) + `ch`,`sh` + gallows + suffix | 4 |
| A8 | none; + elias_gamma(20260908) | 4 |

## 6. Ordering, slots and contexts

- Global prequential order: folios in Python `sorted()` order of the folio-id
  string (plain ascending string order). Within a folio, file order. File
  (manuscript) order is reported as a **descriptive** sensitivity only.
- Slot tuples are coded left to right in the declared slot order: P70
  `(prefix, gallows, core, suffix)`; A1 `(prefix, rest)`; A2 `(rest, suffix)`;
  A3 `(first, middle, last)`; A5 `(prefix, gallows+core, suffix)`;
  A6 `(prefix, gallows, core+suffix)`; A7 like P70; A8 `(piece1..piece4)`.
- KT context key = `(slot_index, tuple(preceding slot values of this token))`.

## 7. Population

- Benchmark and R1 primary population = running-text (`P*` loci) strict
  tokens, as in the frozen §4.1 and Amendment 001 §8. All gates and the R1
  decision use this population.
- R1 on all strict tokens (labels/circular/radial included) is
  **descriptive only**. This population is closer to P70's own all-text count.

## 8. Gate operationalization

- Gate 1: lossless reconstruction ≥ 99% of tokens (expected 100% by
  construction). The degenerate-fallback rate is reported.
- Gate 2: `data_bpt(A0) − data_bpt(P70) ≥ 0.05` (global prequential).
- Gate 3: for every C in {A1, A2, A3, A5, A6, A7, A8} (gate readings):
  `data_bpt(C) − data_bpt(P70) ≥ 0.05`, **or** P70's cross-fitted fold score is
  strictly lower than C's in ≥ 4 of 5 folds.
- Gate 4: `total_bpt(P70) < total_bpt(A0)`, where total = model_bits + data
  bits. Core-escape bits are reported: the bits spent on core-slot values that
  were novel in their context, both the escape probability and the char code.
- Gate 5: using the per-token bits of the global prequential run, aggregated
  per subset, P70 must have strictly the lowest bits/token among all eight
  gate models in Currier A, in Currier B, and in every major section. Major
  sections are chosen by the frozen rule (≥ 2000 tokens AND ≥ 8 folios) applied
  in code. The result is recorded, and the expected set {S, H, B, P} is not
  forced.
- Outcome: `REPRODUCTION_FAILURE` if R1 fails (Amendment 001 §3). Otherwise
  `STRUCTURAL_SUPPORT` iff gates 1–5 all hold. Otherwise
  `REPRODUCED_BUT_NOT_VALIDATED`. `SPECIFICATION_AMBIGUITY` does not apply,
  because the layer-A parser is deterministic and the ambiguities above are
  fixed here.

## 9. Descriptive uncertainty (not a gate)

A folio-level bootstrap (dependency unit = physical folio, 2000 resamples,
numpy `default_rng(20261213)`) is computed on the per-token bits of the global
prequential run. It gives 95% percentile intervals for
`Δ = bpt(C) − bpt(P70)` for each competitor C. This is a sensitivity
description only. It does not alter any gate and it is not a significance test.

## 10. Holdout arm (§7)

KT counts are accumulated over DEVELOPMENT tokens (global order), then frozen.
HOLDOUT tokens are coded with no updates. A value that is novel under the
frozen counts pays escape plus char code at every occurrence. This arm is
secondary and directional only.
