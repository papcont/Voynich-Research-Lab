# E008d — dense-neighbourhood controls: REPORT

**Result: all six cells are `SPECIFIC`, so H017 is `FALSIFIED`.** This matches
the prediction (p ≈ 0.6).

- Plan frozen at `6fd83a4`. Source committed at `0dddefb`.
- Code committed before the reveal at `a766e83`.
- Validator: `E008d VALIDATION PASS` (independent encoders, independent
  Vietnamese tokeniser, independent item code).
- Seeds:
  - generation 20261280–84;
  - bootstrap 20261285 (B = 2000);
  - calibration 20261230–37;
  - homophones 20261290 (PLINY) and 20261291 (ITTB).

**Important qualification.** One cell, ITTB abjad, reaches VMS-level
near-repeat density. There the rejection of G5 is thin and rests partly on a
known artefact of G5 (§3). Read the verdict together with §3.

## 1. Verdicts (α = 0.05/12 per cell)

| mechanism | corpus | real I7 (A / B) | G5 failed pairs | label |
|---|---|---|---|---|
| D1 contraction + homophony | PLINY | 0.055 / 0.077 | A I1, A I7, B I1, B I7 | SPECIFIC |
| D1 contraction + homophony | ITTB | 0.104 / 0.129 | A I1, A I3, B I1 | SPECIFIC |
| D2 abjad | PLINY | 0.140 / 0.170 | A I1, A I7, B I1, B I4, B I7 | SPECIFIC |
| D2 abjad | ITTB | **0.225 / 0.235** | A I1, A I4, B I4, B I7 | SPECIFIC |
| D3 Vietnamese | VI1 | 0.041 / 0.059 | A I1, A I7, B I1, B I5, B I7 | SPECIFIC |
| D3 Vietnamese | VI2 | 0.043 / 0.059 | A I1, A I3, A I4, A I7, B I1, B I4, B I6, B I7 | SPECIFIC |
| *VMS (E011, for reference)* | | *0.203 / 0.249* | *none* | |

G0, the power anchor, is REJECTED in every cell.

## 2. Near-repeat density: not unique to the VMS

**Abjad.** Deleting the vowels after the first letter (D2) raises Latin's
near-repeat density a lot:

- PLINY 14–17 %;
- ITTB 22.5–23.5 %, which is **inside the VMS range** (20–25 %).
- Meaning is largely recoverable. 57 % of tokens have an ambiguous code word,
  but H(plain | code) is only 0.48–0.59 bits per token. Context removes most
  of that ambiguity, as in real abjads.

E008c concluded that "the VMS is the only text whose near-repeat density
exceeds what G5 makes by chance". That statement needs care. **VMS-level
density alone is reachable by a meaning-preserving, historically attested
writing practice.**

**Calibration still differs.** In ITTB abjad, G5 still needs almost no
deliberate edit copies (q ≤ 0.012), and the final-class residual stays large
(−0.22 to −0.28). On the VMS, G5 needed positive internal edit rates
(0.044–0.058).

**Vietnamese.** Natural Vietnamese, counting one glyph per diacritic, has
*low* near-repeat density (4–6 %). This is despite its short syllables
(4.6 glyphs) and its tonal minimal pairs. My expectation that it would be
dense was wrong.

**Contraction plus homophony** (D1) reaches at most 13 %.

## 3. Why G5 is rejected

**I1 (cross-boundary edge MI) is the most common failure.** It fails in all
six cells, with G5 overshooting:

- D +0.020 to +0.073 against real values of 0.020–0.061;
- on the VMS, real I1 is 0.098 / 0.179 and G5 matches it (n.s.).

There is a possible artefact here, not tested and not preregistered. The
generators learn their cross-boundary transition tables from the smaller
TRAIN arm. With larger glyph inventories (21–35 here), noise in those tables
may produce spurious edge dependence. That would make I1 sensitive to
inventory size and TRAIN size, not only to the mechanism. A follow-up should
test a G5 with shrunk (smoothed) boundary tables, preregistered.

**I4 (line end) failures** in the abjad cells and in VI2 come from the same
G5 artefact documented in E008b. The closure rewrites the last glyph of
copied line-final words, so the calibration inflates the final-class
exact-copy rate (0.47 in ITTB abjad). The real reflowed texts have I4 ≈ 0.

**Leave-item-out sensitivity** (descriptive, not preregistered) shows the
G5 failures that remain in each cell:

| cell | without I7 | without I7 and I4 |
|---|---|---|
| D1 PLINY | A I1, B I1 | A I1, B I1 |
| D1 ITTB | A I1, A I3, B I1 | A I1, A I3, B I1 |
| D2 PLINY | A I1, B I1, B I4 | A I1, B I1 |
| **D2 ITTB** | A I1, A I4, B I4 | **A I1 only** |
| VI1 | A I1, B I1, B I5 | A I1, B I1, B I5 |
| VI2 | 6 pairs | 4 pairs |

So in the one cell that reaches VMS-level density, the rejection rests on:

- a single I1 pair (D +0.030);
- the known I4 artefact;
- a modest I7 overshoot in B (+0.024).

## 4. Interpretation (claim ceiling of PLAN §5)

**What the result shows (by the frozen rule)**

- None of the three mechanisms lets the calibrated local generator pass the
  scorecard on both of its corpora.
- The scorecard remains specific across 2 + 6 + 6 = 14 meaningful-text cells
  (E008b, E008c, E008d).
  *Erratum (2026-12-14): the first version said "2 + 6 + 6 + 6 = 20". That
  was an arithmetic slip; no result is affected.*

**What changes**

- Near-repeat density alone does **not** separate the VMS from meaningful
  text. An abjad of scholastic Latin matches it.
- The separating evidence now rests mainly on two things:
  1. **I1.** The VMS has strong cross-boundary dependence (0.10–0.18), which
     G5 reproduces. Meaningful controls have weak dependence (0.02–0.06),
     which the generators overshoot. This may be partly the artefact
     described in §3.
  2. **Calibration.** The VMS required positive deliberate edit-copy rates.
     The controls mostly did not.

**What it does not show**

- That the VMS is meaningless.
- That the VMS is an abjad or Vietnamese.
- Anything about the line items, which are reflowed here.

## 5. Hypothesis update

| id | status | note |
|---|---|---|
| H017 | **FALSIFIED** (prediction correct) | All 6 cells SPECIFIC. ITTB abjad reaches VMS-level I7 (0.225 / 0.235); its rejection is thin (A I1 plus the I4 artefact plus B I7 +0.024). |
| H016 | unchanged: FALSIFIED | The E008c reading "only the VMS exceeds chance density" is refined: density alone is reachable (abjad). |

## 6. Follow-ups (not run)

1. **G5 artefact repair**, preregistered and tested on the VMS together with
   all 14 control cells:
   - apply the closure only to newly generated words;
   - shrink the boundary tables.
   - This checks whether specificity survives once the known artefacts are
     removed. This is the most important next step for interpreting
     E008b–d.
2. Line-preserving diplomatic transcriptions, so that I3 and I4 can be
   tested for natural language.
3. E010: stress tests of external decode claims.
