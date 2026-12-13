# E008e — G5 artefact repair: REPORT

**Result: `VMS_FIT_LOST`, so H018 is `FALSIFIED`.** The predicted outcome was
SURVIVES (p ≈ 0.55). VMS_FIT_LOST had been given p ≈ 0.25.

| | |
|---|---|
| Plan frozen | `4d35802` |
| Amendment 001 and code, committed before the reveal | `ead352e` |
| Validator | `E008e VALIDATION PASS` (independent encoders, items and λ selection) |
| Generation seeds | 20261300–04 |
| Bootstrap seed | 20261305 (B = 2000) |
| Calibration seeds | 20261230–37 |

## 1. Outcome by variant

| variant | R1 shrinkage | R2 closure on new words | VMS (13 pairs) | controls SPECIFIC | outcome |
|---|---|---|---|---|---|
| G5 (reference) | – | – | NOT_REJECTED | 14 / 14 | SURVIVES |
| G5B | ✓ | – | REJECTED (A I1, B I1) | 14 / 14 | VMS_FIT_LOST |
| G5C | – | ✓ | REJECTED (A I7) | 13 / 14 (C3-ITTB NOT_SPECIFIC) | VMS_FIT_LOST |
| **G5R** (decision) | ✓ | ✓ | **REJECTED** (A I7, B I1, B I2) | **14 / 14** | **VMS_FIT_LOST** |

- G0 (power anchor) is REJECTED on the VMS and in all 14 controls.
- **Replication.** The original G5 again passes the VMS and is rejected in all
  14 controls under fresh seeds. This reproduces E011 and E008b–d.
- **The repair outcome is two-sided:**
  - The repaired generator is still rejected on every meaningful-text control.
  - It is now *also* rejected on the VMS.
  - So the contrast "the local generator passes the VMS but fails meaningful
    text" holds for G5 as implemented. It does **not** hold once the two
    implementation choices are repaired.

## 2. What the repairs did

### R1: boundary shrinkage, and I1

- λ was chosen on TRAIN by leave-one-folio-out likelihood:
  - VMS: λ = 50 in both layouts;
  - controls: λ = 50–500, mostly 200–500.
- **On the controls, the artefact diagnosis is confirmed.**
  - G5's I1 overshoot (+0.006 to +0.092) disappears.
  - G5R instead undershoots slightly (−0.000 to −0.037).
  - The plug-in boundary tables were inflating edge MI.
- **The shrinkage overcorrects, though.** The likelihood-optimal λ is not
  MI-unbiased: it pulls the tables toward the marginal and lowers the
  generated dependence.
  - Many controls now fail I1 in the opposite direction.
  - On the VMS, I1 falls by about 0.04:

    | VMS layout | G5 D | G5R D |
    |---|---|---|
    | A | +0.017 | −0.023 (n.s.) |
    | B | −0.015 | −0.056 (**FAIL**) |

    I2 (B), the y → qo edge effect, drops along with it (−0.050, FAIL).
- **Consequence.** I1 and I2 verdicts depend on how the generator estimates
  boundary statistics:
  - plug-in overshoots on low-MI texts;
  - likelihood-shrunk undershoots everywhere.
  - Neither estimator calibrates the edge MI. The I1 discrimination reported
    in E008d (strong VMS edge MI matched, weak control MI overshot) therefore
    rests partly on the plug-in estimator. It is **not robust**.

### R2: closure on new words only, and I4 / I7

- **I4.** The spurious line-end failures of G5 on reflowed controls were
  4 cells in G5, against 3 cells for G5R (PLINY A, abjad ITTB A,
  Vietnamese VI2). So they are only partly removed.
  - The final-class exact-copy rate is no longer inflated on the VMS: e_final
    is 0.022 in A and 0.010 in B.
- **I7 on the VMS.** With R2, copies are no longer edited at line ends by the
  closure.
  - G5C and G5R undershoot A near-repeats: D −0.023 and −0.022, which fail
    the pre-registered rule.
  - Calibration converges less well here (G5C residual q: initial −0.018,
    final −0.019).
  - The original closure had been creating extra one-edit near-repeats at
    line ends, and this helped G5 match the VMS.
- **I7 on the controls.** G5R still overshoots near-repeats in most cells.
  It no longer fails I7 in C1-ITTB, D1-ITTB, abjad-ITTB, and C3-ITTB A.

## 3. Interpretation (claim ceiling of PLAN §6)

**What holds**

- On meaningful text, G5R is still rejected in all 14 cells.
- But the decisive contrast fails: once the two artefacts are removed, G5R
  is rejected on the VMS as well.
- This experiment does not show that the VMS is meaningful, and it does not
  show that it is meaningless.

**What is revised**

- E011 (H013), "a calibrated local generator reproduces the VMS scorecard",
  holds only for the original implementation, including its two artefacts.
- The E008b–d specificity result therefore holds only in this narrow sense:
  - the original G5 separates the VMS from the controls;
  - the generator family does not, because a principled repair loses the
    VMS fit.
- The VMS failures of G5R are few and small (3 pairs, |D| ≤ 0.056). A
  differently tuned generator might pass again. But tuning on the VMS after
  this reveal would be EXPLORATORY by definition.

**Lesson for the programme**

- With these generators, the scorecard result is sensitive to estimator
  choices: smoothing, and closure scope.
- Any further G-family claim should require robustness *across a
  preregistered family* of reasonable implementations, not a single
  implementation.

## 4. Hypothesis update

| id | status | note |
|---|---|---|
| H018 | **FALSIFIED** (VMS_FIT_LOST) | G5R passes no VMS test set: A I7, B I1, B I2 fail. All 14 controls are still SPECIFIC. |
| H013 | NOT_FALSIFIED, but **implementation-fragile** | G5's VMS pass replicates under new seeds, but not under the R1 and R2 repairs. |
| H015 | SUPPORTED, but **implementation-fragile** | Controls are rejected by G5 and G5R alike. The VMS-vs-control contrast exists only for G5. |

## 5. Follow-ups (not run)

- **Robustness-family test (E008f, optional).** Preregister a small grid of
  generator implementations. For example:
  - boundary estimator ∈ {plug-in, LOFO-shrunk, MI-matched shrinkage};
  - closure scope ∈ {all, new only}.

  Declare the contrast robust only if it holds in every member. This is the
  correct form for any further G-family claim. It has diminishing returns,
  so a human decision is advised.
- **E010.** External decode-claim stress tests (roadmap frontier).
