# E008b — Latin specificity control: REPORT

**Result: both corpora `SPECIFIC`, so H015 is `SUPPORTED`.** The prediction
was FALSIFIED, so the prediction was wrong.

**Provenance**

| Step | Commit |
|---|---|
| Plan frozen | `708b9ac` |
| Code committed before the reveal | `d06c80e` |
| Sources | `4890f86` |

- Validator: `E008b VALIDATION PASS`.
- Seeds: generation 20261240–44, bootstrap 20261245 (B = 2000), calibration
  20261230–37.
- Machine-readable results: `results.json`.

## 1. Verdicts (α = 0.05/12 per corpus)

| entrant | PLINY (NH 20–27) | ITTB |
|---|---|---|
| G0_bag (power anchor) | REJECTED (A I1, B I1, B I6) | REJECTED (A I1, A I6, B I1, B I6, B I7) |
| G1_2 | REJECTED (7 pairs) | REJECTED (6 pairs) |
| G3S | REJECTED (6 pairs) | REJECTED (4 pairs) |
| G1_2E | REJECTED (7 pairs) | REJECTED (6 pairs) |
| **G5** | **REJECTED** (A I1, A I4, A I7, B I3, B I7) | **REJECTED** (A I4, A I7, B I7) |
| label | **SPECIFIC** | **SPECIFIC** |

Both corpora used 25,564 tokens: Currier-A layout 7,809, B layout 17,755.

On the VMS (E011), G5 passed 13/13 pairs. On meaningful Latin poured into the
**same** layouts, the same scorecard rejects it in both corpora. So G5 passing
the VMS scorecard is not something the scorecard grants any text.

## 2. Where G5 fails: near-repeats (I7) in all four layouts

| layout | real I7 (Latin) | G5 D | real I7 (VMS, E011) | G5 D (VMS) |
|---|---|---|---|---|
| PLINY A | 0.032 | +0.053 [CI +0.046, +0.061] | 0.203 | −0.009 (n.s.) |
| PLINY B | 0.040 | +0.069 [+0.061, +0.077] | 0.249 | −0.004 (n.s.) |
| ITTB A | 0.054 | +0.084 [+0.072, +0.098] | (same) | |
| ITTB B | 0.054 | +0.073 [+0.064, +0.082] | (same) | |

Calibration explains why.

- **On Latin**, the deliberate edited-copy rate q hits its floor of 0 in every
  class, and the residual stays large and negative:
  - final class: −0.11 to −0.46;
  - internal class: −0.03 to −0.05.
  - In other words, G5's new-word machinery (fitted on Latin TRAIN) produces
    more one-edit neighbours *by chance* than real Latin contains. Real Latin
    has 3–5 % near-repeats, and **G0 (bag of real words) reproduces that rate**
    in 3 of 4 layouts.
- **On the VMS**, the target near-repeat share is about 4–6 times higher
  (20–25 %). G5 reaches it with small positive edit rates and residuals near 0.

**The discriminating property is the density of one-edit neighbours.**

- In Latin, near-repeats sit at about the level of chance draws from the real
  vocabulary, and below what a character-level word model produces.
- In the VMS, they far exceed the Latin level, and a local generator matches
  them.

## 3. Other G5 failures (descriptive)

- **I4 line-end (A layout in both corpora).**
  - Real Latin I4 is about 0, as expected for reflowed text.
  - G5 creates a small spurious line-end shift (+0.004). The closure rewrites
    the last letter of line-final copies, so the calibration pushes the
    final-class exact-copy rate up to compensate: 0.09–0.25 (PLINY) and about
    0.6 (ITTB).
  - Exploratory reading: this comes from the closure and the copy process
    interacting, not from a property of Latin.
- **PLINY A I1 (edge MI)**: G1_2, G1_2E, G3S and G5 all overshoot the low
  Latin cross-boundary dependence (real 0.032; generators +0.046 to +0.052).
- **PLINY B I3**: small spurious line-start effect.

**Leave-item-out sensitivity (descriptive, not preregistered)**

| G5 rejected on | PLINY | ITTB |
|---|---|---|
| all six items | yes | yes |
| without I7 | yes (A I1, A I4, B I3) | yes (A I4 only) |
| without I7 and I4 | yes (A I1, B I3) | **no** |

So ITTB's specificity rests on I7 and on the closure artefact in I4.

## 4. Interpretation (claim ceiling of PLAN §8)

**What the result shows**

- On reflowed Latin, the E008/E011 local scorecard **does reject** the
  calibrated local generator.
- The E011 result "G5 passes the VMS" is therefore informative. The VMS's
  local profile is one that a local generator can match, and Latin's is not.
  The main reason is the near-repeat density.

**What it does not show**

- It does **not** show that the VMS is meaningless.
- Latin is one language with a particular morphology and alphabet. A text in
  another natural language, or text with dense one-edit neighbourhoods (for
  example abbreviation systems, syllabic or verbose encodings), could behave
  like the VMS.
- The line items (I3, I4) are not tested for natural language here, because
  the line breaks are artificial.

**Revised picture**

- Within the tested mechanisms, the high one-edit-neighbour density
  separates the VMS from Latin.
- A local generator reproduces it.
- Whether a cipher or encoding of meaningful text (family C) also reproduces
  it is the next discriminating question: **E008c**.

## 5. Hypothesis update

| id | status | note |
|---|---|---|
| H015 | **SUPPORTED** (prediction wrong) | Both corpora SPECIFIC. G5 is rejected mainly on I7 in all four layouts, because its calibration cannot reach Latin's low near-repeat rate (q floored at 0). ITTB specificity depends on I7 and on an I4 closure artefact (descriptive). |
| H013 (E011) | unchanged: NOT_FALSIFIED | Now known to be non-trivial: the same scorecard rejects G5 on meaningful Latin. |

## 6. Follow-ups (not run)

- **E008c**: C-family controls. Encode the same Latin with frozen
  non-trivial schemes (for example verbose or syllabic cipher, or an
  abbreviation scheme) chosen before any run, and ask whether the scheme
  raises the one-edit-neighbour density to VMS levels and makes G5 pass.
- **Natural languages with dense neighbourhoods**, using licensed,
  line-preserving diplomatic transcriptions (option B), which would also make
  I3/I4 meaningful.
- **Fix the closure–copy interaction in G5** (apply the closure only to
  new words) in a separately preregistered experiment. It must not be tuned
  on these results.
