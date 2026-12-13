# E011 — calibrated self-citation + explicit line-end mechanism (FROZEN PLAN)

Status: **PLAN_FROZEN** (2026-12-13). **No E011 generator output, item value
or bootstrap has been computed.** Only the population sizes in §3 were
inspected.

## 0. Why this experiment, and what it may not claim

E008 (holdout revealed) found two things:

- No entrant reproduced the line-final character shift (I4).
- The minimal self-citation generators overshot repetition, because their copy
  rates double-counted chance matches.

E011 tests two **mechanism repairs** that follow from those findings:

- (a) a line-end **closure** rule;
- (b) copy rates **calibrated** net of chance matches.

**Leakage control — role swap.** The E011 design was informed by E008
*holdout* aggregates. Those holdout folios therefore become **training data
only** in E011. E011 evaluates on the E008 *development* folios (D1 ∪ D2),
where no E008 generator-vs-real comparison was inspected in detail (only
Stage 1's informative-pair list was read).

Evidence class: `FROZEN_HOLDOUT` (role-swapped). Caveat: real-text aggregate
values on these folios were computed inside E008 (as C_ref inputs), and the
corpus as a whole has been explored before. The comparisons that are new and
unseen are those of the *new* generators against real text.

## 1. Hypotheses

| id | claim | pre-result prediction | falsified iff |
|---|---|---|---|
| **H013** | Calibrated self-citation with place rules, boundary rule and line-end closure (G5) reproduces all 13 scorecard pairs | **REJECTED** (expected residual failure on B edge items), but with fewer failures than G3S, and passing I4, I6 and I7 | G5 REJECTED |
| **H014** | The line-final shift is reproduced by a closure rule that re-draws the final character of the line-final token from line-final statistics, even on a plain order-2 character chain (G1_2E) | G1_2E passes I4 in A and B | G1_2E fails I4 in A or in B |

Descriptive predictions:

- G1_2 and G3S (unchanged E008 references) fail I4 again.
- G5 shows smaller |D| than G3S on I6 and I7.

## 2. Scorecard (reused unchanged)

- Items I1–I7 and the FAIL rule are exactly E008's (E008 `PLAN.md` §6–7), and
  the code is **imported unchanged** from
  `experiments/E008_mechanism_competition/run.py` at commit `c1529a4`.
- Informative pairs: the **13 pairs fixed by E008 Stage 1** (all items in A;
  all except I5 in B). There is no new Stage 1.
- α = 0.05/13.
- FAIL iff the paired folio-bootstrap CI at level 1−α excludes 0 **and**
  |D| > |C_ref|, with C_ref = stat(real training) − stat(real evaluation).
- An entrant is REJECTED iff it FAILS ≥ 1 of the 13 pairs.
- Undefined and UNSTABLE handling as in E008 Amendment 001 §11.

## 3. Data and arms

- Population rule identical to E008: running text, Currier A/B, lines with all
  tokens strict. ZL3b blob `2a4533ab…`.
- Arms, using E008's own split function `f8`:
  - TRAIN = E008 HOLDOUT folds {3, 4}.
  - EVAL = E008 DEVELOPMENT folds {0, 1, 2}.
- Everything is done per Currier language.

| lang | arm | folios | lines | tokens |
|---|---|---|---|---|
| A | TRAIN | 41 | 421 | 2985 |
| A | EVAL | 72 | 710 | 4824 |
| B | TRAIN | 37 | 766 | 7197 |
| B | EVAL | 45 | 1143 | 10558 |

## 4. Entrants

- **G1_2** — E008's order-2 character chain, unchanged (reference).
- **G3S** — E008's self-citation with place rules, unchanged (reference).
- **G1_2E** — G1_2 followed by the line-end closure below.
- **G5** — calibrated self-citation (place rules and boundary rule exactly as
  in G3S), plus the closure below.

**Line-end closure (shared by G1_2E and G5; one fixed table set).**

- Training: the line-final tokens of lines with n ≥ 2 tokens give
  `P_fin(last char | preceding char)`, plus `P_fin(last char)` for length-1
  tokens or unseen preceding characters.
- Generation: after a line with n ≥ 2 tokens is complete, its final token t
  (length ≥ 2) has its last character replaced by a draw from
  `P_fin(· | t[-2])`. A length-1 final token is replaced by a draw from
  `P_fin(·)`.
- If the preceding character was seen fewer than 5 times as a context, use
  `P_fin(·)`.
- Lines with n = 1 are left unchanged.
- The closure is applied to the output before scoring. It does not feed back
  into later windows; the window uses pre-closure tokens.

**Calibration of G5 (net of chance matches; deterministic).** G5 uses
unconditional per-class probabilities:

- `e_c` = copy exactly;
- `q_c` = copy and apply one edit;
- `1 − e_c − q_c` = write a new word.

The classes c are initial, internal and final, with the E008 backoff to
pooled values when fewer than 5 windowed tokens.

- Targets: the real TRAIN shares per class, `T_e(c) = n_exact/n_window` and
  `T_n(c) = n_near/n_window`.
- Start values: `e_c = T_e(c)`, `q_c = T_n(c)`.
- Repeat 8 times:
  1. Generate the TRAIN layout once with `default_rng(20261230 + iteration)`.
  2. Measure the generated per-class exact and near shares, `r_e(c)` and
     `r_n(c)`, using E008's window definition.
  3. Update `e_c ← clip(e_c + T_e(c) − r_e(c))` and
     `q_c ← clip(q_c + T_n(c) − r_n(c))`.
  4. Clip each value to [0, 0.95], and rescale so that `e_c + q_c ≤ 0.95`.
- The final (e_c, q_c) after 8 iterations are frozen. They are recorded
  together with the residual calibration error on TRAIN.
- The calibration uses **TRAIN only**, never EVAL.

Generation seeds: `20261220 + s` for s = 0..4. Bootstrap seed `20261225`,
B = 2000.

## 5. Decision and outcome

Per entrant: REJECTED or NOT_REJECTED, with the list of failed pairs. H013 and
H014 are judged by §1.

Outcome label:

- `DISCRIMINATING` if at least one entrant is REJECTED and at least one is not;
- `ALL_REJECTED` if all are REJECTED;
- `NONE_REJECTED` if none is.

## 6. Claim ceiling

At most: *"The implemented closure rule does / does not reproduce the
line-final character shift, and the calibrated self-citation generator does /
does not reproduce the 13 scorecard pairs on role-swapped evaluation
folios."*

- NOT_REJECTED does not imply that the text is meaningless.
- A closure rule reproducing I4 shows that the effect *can* be generated by a
  local end-of-line rewrite. It does not show the scribe used one.
- Nothing here concerns semantics.

## 7. Implementation contract

- `run.py` imports E008's frozen item and generator code, and writes
  `results.json` before `REPORT.md`.
- `validate.py` independently recomputes the real-text items on both arms,
  the closure tables, and the decision arithmetic.
- Any forced change requires a pre-reveal amendment.
