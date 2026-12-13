# E008c — C-family encoding controls: REPORT

**Result: all six cells (3 schemes × 2 corpora) are `SPECIFIC`, so H016 is
`FALSIFIED`.** The prediction was SUPPORTED, so the prediction was wrong.

**Provenance**

| Step | Commit |
|---|---|
| Plan frozen | `d300c17` |
| Code committed before the reveal | `1b75b38` |

- Validator: `E008c VALIDATION PASS`. It uses independent encoders and
  independent item code.
- Seeds:
  - generation 20261260–64, bootstrap 20261265 (B = 2000);
  - calibration 20261230–37;
  - homophone choice 20261270 (PLINY) and 20261271 (ITTB);
  - verbose table 20261271.
- Machine-readable results: `results.json`.

## 1. Verdicts (α = 0.05/12 per cell)

| scheme | corpus | G0 (anchor) | G5 failed pairs | label |
|---|---|---|---|---|
| C1 homophonic | PLINY | REJECTED (B I1) | A I1, I3, I4, I7; B I1, I3, I7 | SPECIFIC |
| C1 homophonic | ITTB | REJECTED (5 pairs) | A I1, A I4, B I1 | SPECIFIC |
| C2 verbose | PLINY | REJECTED (B I6) | A I1, A I3, A I7, B I7 | SPECIFIC |
| C2 verbose | ITTB | REJECTED (A I6, B I6) | A I7, B I7 | SPECIFIC |
| C3 contraction | PLINY | REJECTED (3 pairs) | A I1, A I7, B I1, B I7 | SPECIFIC |
| C3 contraction | ITTB | REJECTED (6 pairs) | A I7, B I7 | SPECIFIC |

## 2. Near-repeat density (real EVAL I7)

| text | A | B | G5 D on I7 (A / B) |
|---|---|---|---|
| **VMS (E011)** | **0.203** | **0.249** | −0.009 / −0.004 (n.s.) |
| PLINY plain (E008b) | 0.032 | 0.040 | +0.053 / +0.069 |
| PLINY C1 homophonic | 0.043 | 0.051 | +0.019 / +0.025 |
| PLINY C2 verbose | 0.006 | 0.008 | +0.051 / +0.065 |
| PLINY C3 contraction | 0.057 | 0.083 | +0.042 / +0.036 |
| ITTB plain (E008b) | 0.053 | 0.054 | +0.084 / +0.073 |
| ITTB C1 homophonic | 0.076 | 0.087 | +0.002 / +0.007 (n.s.) |
| ITTB C2 verbose | 0.007 | 0.008 | +0.070 / +0.072 |
| ITTB C3 contraction | 0.096 | 0.107 | +0.022 / +0.027 |

**What the schemes did**

- **Homophony and contraction raise the near-repeat density**, by up to about
  2×. Verbose coding lowers it, because a one-letter change becomes a
  two-glyph change.
- **No scheme gets near the VMS level** (20–25 %). The highest value is ITTB
  contraction at 10.7 %.

**G5 calibration.** The deliberate edit rate q stays at its floor of 0 in
almost every class of every cell. The only exceptions are ITTB-C1 B initial
and internal, with q = 0.029 and 0.015.

- This means G5's character-level word model already produces *more* one-edit
  neighbours by chance than these meaningful texts contain.
- The VMS is the only text tested so far whose near-repeat density **exceeds**
  the generator's chance level. There G5 needed a positive edit rate.

## 3. Other failures (descriptive)

**ITTB-C1: G5 matches I7 but fails on I1.** G5 overshoots the cross-boundary
edge MI (D +0.060 in A, +0.024 in B). Random homophones add per-glyph noise.
This weakens the real dependence between the end of one word and the start of
the next, but the order-2 glyph chain behind the generators recreates a
spurious version of it.

**Leave-item-out sensitivity (descriptive, not preregistered)**

| G5 rejected on | C1 PLINY | C1 ITTB | C2 PLINY | C2 ITTB | C3 PLINY | C3 ITTB |
|---|---|---|---|---|---|---|
| without I7 | yes | yes | yes | **no** | yes | **no** |
| without I7 and I4 | yes | yes | yes | no | yes | no |

- C2-ITTB and C3-ITTB rest on I7 alone.
- In the PLINY cells the I1/I3 failures add independent evidence.

## 4. Interpretation (claim ceiling of PLAN §7)

**What the result shows**

- For three frozen, historically motivated encodings of meaningful Latin
  (vowel homophony, verbose two-glyph coding, contraction with a mark), the
  local scorecard still rejects the calibrated local generator.
- Encoding Latin in these ways therefore does **not** make it look like the
  VMS to this scorecard.
- The VMS's one-edit-neighbour density (20–25 %) stays 2–4 times above every
  meaningful-text control tested: 2 corpora × (plaintext + 3 encodings).
  Among the tested mechanisms, only the local generator reproduces it.

**What it does not show**

- Family C is not excluded. Only three schemes with one parameterisation each
  were tested.
- Schemes that collapse the vocabulary much more strongly were not tested.
  Examples are aggressive abbreviation, nomenclators, syllabaries with few
  signs, or combining homophony with contraction.
- Other natural languages, especially those with short words or a small sign
  inventory, are untested.
- This is not evidence that the VMS is meaningless.

**Revised picture.** The VMS's dense near-repeat structure is a demanding
target.

- A generator with small edit-copy rates matches it.
- Latin, and three simple encodings of Latin, fall far short.
- Any meaningful-text account (N or C) must explain how about 20–25 % of
  tokens come to sit one edit away from a recent token.

## 5. Hypothesis update

| id | status | note |
|---|---|---|
| H016 | **FALSIFIED** (prediction wrong) | All 6 cells SPECIFIC. Encodings raise I7 at most to 0.107, against 0.20–0.25 in the VMS. |
| H015 | unchanged: SUPPORTED | Specificity also holds for these encoded controls. |

## 6. Follow-ups (not run)

- **A target-level question.** Which mechanisms that keep meaning can raise
  the near-repeat density to 20 % or more? Candidates are combined
  contraction plus homophony, syllabic coding with a small sign set, and
  natural languages with dense minimal pairs.
  - Each needs a new preregistration, with schemes chosen **before** looking
    at their I7.
  - Choosing schemes because they hit the VMS I7 level would be tuning, and
    must be labelled EXPLORATORY.
- **Line-preserving diplomatic transcriptions** (option B), to test the line
  items for natural language.
- **E010**, external decode-claim stress tests (the roadmap frontier).
