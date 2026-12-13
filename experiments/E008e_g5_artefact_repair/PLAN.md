# E008e — G5 artefact repair: does scorecard specificity survive? (FROZEN PLAN)

Status: **PLAN_FROZEN** (2026-12-14). **No repaired generator has been fitted,
generated or scored on any text.**

## 0. Purpose

E008b–d found that the scorecard rejects the calibrated local generator G5 in
all 14 meaningful-text control cells, while G5 passes the VMS (E011). Two of
G5's failure modes may be artefacts of its implementation rather than
properties of the texts:

1. **I1 overshoot from plug-in boundary tables.** G3S/G5 draw a new word's
   first glyph from P(first | previous word's last glyph), estimated from
   TRAIN with no smoothing.
   - Sampling from a noisy plug-in table builds its noise into the generated
     text. The edge MI rises by about the plug-in bias (K−1)(J−1)/(2N).
   - For Latin A layouts that is roughly 0.05–0.07 nats, the same size as the
     observed overshoot (+0.02 to +0.07). This is a theoretical argument,
     stated before any test.
2. **I4 closure–copy interaction.** The line-end closure also rewrites copied
   words. Calibration then inflates the final-class exact-copy rate (up to
   0.6), which creates a spurious line-end effect on reflowed text.

E008e repairs both, prespecified below. It reruns the VMS (E011 setting) and
all 14 control cells, and asks two questions:

- Does the repaired generator still pass the VMS?
- Is it still rejected on the meaningful-text controls?

## 1. Repairs (fixed now, one parameterisation)

**R1 — boundary shrinkage.** Each boundary distribution of G3S is replaced by

> P_λ(f | l) = (n(l,f) + λ·p(f)) / (n(l) + λ)

- p is the marginal first-glyph distribution over all TRAIN boundary pairs,
  with support equal to that marginal's support.
- Keys (previous last glyphs) unseen in TRAIN behave exactly as before: no
  boundary glyph is drawn.
- λ is chosen **on TRAIN only** by leave-one-folio-out log-likelihood of the
  TRAIN boundary pairs. The grid is Λ = {0, 0.5, 1, 2, 5, 10, 20, 50, 100,
  200, 500}.
  - Held-out folio pairs are scored under the table fitted on the other
    TRAIN folios.
  - A probability of 0 scores −∞.
  - The largest total log-likelihood wins; ties go to the smaller λ.
- The chosen λ is reported per cell and layout.

**R2 — closure on new words only.** The E011 closure, with its tables fitted
exactly as in E011, is applied only to a line's last token when that token
was produced by the new-word model. Exact or edited copies are left
unchanged.

- The generator records each token's provenance. The RNG call sequence is
  otherwise identical to E008 G3 and E011 G5.
- Closure draws occur only for new line-final words.

**Entrants** (all calibrated like E011 G5, with calibration seeds 20261230–37,
measured after the closure, with the same clipping):

| entrant | R1 | R2 | role |
|---|---|---|---|
| G0_bag | – | – | power anchor |
| G5 | no | no | reference (E011 G5 unchanged) |
| G5B | yes | no | descriptive decomposition |
| G5C | no | yes | descriptive decomposition |
| **G5R** | yes | yes | **decision entrant** |

Selftest requirement: with R1 forced to λ = 0 and R2 disabled, the G5R code
path must reproduce E011 G5 output exactly, seed for seed.

## 2. Cells

- **VMS**: the E011 setting. ZL3b, role-swapped arms (TRAIN = E008 folds
  {3,4}, EVAL = {0,1,2}), E008 Stage-1's 13 informative pairs,
  α = 0.05/13.
- **14 controls**: exactly the E008b/c/d streams and pours, each with 12
  pairs (I2 excluded) and α = 0.05/12:
  - PLAIN: PLINY, ITTB;
  - C1_HOMOPHONIC, C2_VERBOSE, C3_ABBREV: PLINY, ITTB (with E008c's
    homophone seeds 20261270/71 and verbose table 20261271);
  - D1_CONTRACT_HOMO, D2_ABJAD: PLINY, ITTB (with E008d's seeds
    20261290/91);
  - D3_VIETNAMESE: VI1, VI2.

  That gives 7 mechanisms × 2 corpora = 14 cells.

Items, FAIL rule and undefined-value rule are those of E008, as implemented
in E008b `compare` (copied verbatim and parameterised by entrants and pairs;
the validator re-checks the arithmetic independently).

Seeds: generation `20261300 + s` (s = 0..4); bootstrap `20261305`, B = 2000.
The same seeds are used in every cell.

## 3. Hypothesis and decision

| id | claim | pre-result prediction |
|---|---|---|
| **H018** | After both repairs, scorecard specificity survives: the repaired generator G5R is NOT_REJECTED on the VMS, and no control mechanism is NOT_SPECIFIC on both of its corpora | **SURVIVES** (subjective p ≈ 0.55). The alternatives are VMS_FIT_LOST (p ≈ 0.25) and COLLAPSES (p ≈ 0.2). |

Control-cell label (with G5R as the generator, in E008b order):

- `SPECIFIC` if G5R is REJECTED;
- `UNDERPOWERED` if G5R and G0 are both NOT_REJECTED;
- `NOT_SPECIFIC` if G5R is NOT_REJECTED and G0 is REJECTED.

Outcome:

1. **VMS_FIT_LOST** if G5R is REJECTED on the VMS (≥ 1 of 13 pairs fails).
   The repaired generator is then no longer a G-candidate for the VMS, and the
   control labels are reported descriptively only.
2. Otherwise, **COLLAPSES** if some mechanism is NOT_SPECIFIC on both of its
   corpora.
3. Otherwise, **SURVIVES**.

H018 is SUPPORTED iff the outcome is SURVIVES, and FALSIFIED otherwise. The
type of failure (fit lost or collapse) is recorded.

## 4. Descriptive outputs

- Per cell and entrant: verdicts and failed pairs. Labels are also given for
  G5, G5B and G5C, as a decomposition of which repair matters.
- The chosen λ per cell and layout, and the I1 D before and after repair.
- The G5R calibration (targets, final rates, residuals), with the
  final-class e compared to G5's.
- Replication check: G5's labels under the new seeds compared with
  E008b/c/d.

## 5. Degrees of freedom and selection

- Both repairs were chosen after seeing E008b–d's failure patterns (declared).
  Their form is fixed here: one shrinkage family, one fixed λ grid with
  TRAIN-only selection, and one closure rule.
- No repair is changed after the reveal. A further repair would be a new
  experiment.
- The repairs are generic: nothing is fitted to EVAL or to any item value.

## 6. Claim ceiling

At most: "With these two implementation artefacts removed, the calibrated
local generator does / does not still pass the VMS and fail meaningful-text
controls."

- This experiment concerns the scorecard's discriminating power. It says
  nothing about what the VMS is.
- The line items remain non-informative for natural language, because the
  control text is reflowed.

## 7. Implementation contract

- `run.py` imports E008, E011, E008b, E008c and E008d `run.py` unchanged,
  for data, encoders, items and closure.
- It defines a provenance-tracking G3, the R1 shrinkage, the G5 variants and
  a parameterised compare.
- It writes `results.json` before `REPORT.md`.
- `validate.py` works without importing any `run.py`. It:
  - re-derives all streams and pours;
  - recomputes every real TRAIN/EVAL item with E008's independent `items()`;
  - recomputes λ selection independently from TRAIN boundary counts;
  - checks the FAIL arithmetic, verdicts, labels, outcome and H018.
