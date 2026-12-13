# E008d — dense-neighbourhood controls: can meaningful text reach VMS near-repeat density and pass the scorecard? (FROZEN PLAN)

Status: **PLAN_FROZEN** (2026-12-13). **No item value has been computed on any
E008d text.** Only the Vietnamese syllable totals (61,820) and glyph inventory
size (35) were counted, to check feasibility.

## 0. Purpose

E008b and E008c showed the following:

- Latin, and three simple encodings of Latin, have a near-repeat density (I7)
  of 0.6–10.7 %. The VMS has 20–25 %.
- In every one of those cells the scorecard rejects the calibrated local
  generator G5.

E008d asks the existence question: does **any** of three mechanisms that
*preserve meaning* (mostly), and that were chosen because they plausibly make
one-edit neighbourhoods denser, let G5 pass the scorecard?

- **Declared selection.** The mechanisms were picked knowing E008c's I7
  levels, *in order to* raise density. That is the point of this experiment,
  and it is declared here.
- Each mechanism is fixed with one parameterisation before any E008d value is
  computed. No mechanism is added or changed after the reveal.

## 1. Mechanisms and corpora

| id | family | mechanism | corpora (2 per mechanism) |
|---|---|---|---|
| **D1_CONTRACT_HOMO** | C | contraction (E008c C3) **followed by** vowel homophony (E008c C1 table) on the kept letters | PLINY, ITTB (E008b streams) |
| **D2_ABJAD** | C | consonant skeleton: keep the first letter, then delete every vowel `a e i o u y` from positions 2…n | PLINY, ITTB |
| **D3_VIETNAMESE** | N | natural Vietnamese (UD VTB, news), syllable tokens; NFD glyphs, one glyph per diacritic (`voynichlab.vietnamese`) | VI1 = stream tokens 0–25,563; VI2 = tokens 25,564–51,127 (disjoint) |

**D1 in detail**

1. A word of length ≥ 5 is reduced to `t[:3] + t[-1]`, and the mark `9` is
   noted.
2. Every letter of the kept string is then encoded with the E008c C1 table:
   vowels get 2 homophones, and the homophone is drawn uniformly per vowel
   occurrence in stream order with
   `default_rng(seed).integers(0, 2, size=n_vowels)`.
3. The mark `9` is appended last.
4. Seeds: 20261290 (PLINY), 20261291 (ITTB).

**D2 output** is upper-cased.

**D3 stream** is the files in the order train, dev, test, read in file order.

**Pouring** is as in E008b: the A layout then the B layout, all folios sorted,
consecutive tokens. VI2 pours from index 25,564. The PLINY and ITTB cells use
the same plaintext tokens as E008b and E008c.

## 2. Hypothesis

| id | claim | pre-result prediction |
|---|---|---|
| **H017** | Some meaning-preserving dense-neighbourhood mechanism (D1, D2 or D3) makes the scorecard not specific: G5 NOT_REJECTED and G0 REJECTED, on **both** of its corpora | **Falsified** (subjective p ≈ 0.6). By mechanism, the chance of being NOT_SPECIFIC on both corpora is D3 ≈ 0.35, D1 ≈ 0.2, D2 ≈ 0.2. My earlier predictions of NOT_SPECIFIC were wrong twice, and I have shifted these accordingly. |

The cell labels are those of E008b, applied in this order:

1. `SPECIFIC` if G5 is REJECTED;
2. `UNDERPOWERED` if G5 and G0 are both NOT_REJECTED;
3. `NOT_SPECIFIC` if G5 is NOT_REJECTED and G0 is REJECTED.

H017 is decided as follows:

- **SUPPORTED** iff some mechanism is NOT_SPECIFIC on both of its corpora;
- **FALSIFIED** iff all 6 cells are SPECIFIC;
- **INCONCLUSIVE** otherwise.

## 3. Pipeline (unchanged)

- E008b `run.py` @ `d06c80e` is imported for `pour`, `analyse_corpus` and the
  labels. This is the same compare, items, entrants, α and rules as E008b and
  E008c.
- Arms: TRAIN is E008 folds {3,4}; EVAL is folds {0,1,2}.
- Entrants: G0_bag, G1_2, G3S, G1_2E, G5. G5 uses the calibration seeds
  20261230–37.
- Items: I1, I3, I4, I5, I6 and I7. 12 pairs, α = 0.05/12 per cell.
- Seeds: generation `20261280 + s` (s = 0..4), bootstrap `20261285`,
  B = 2000. These overwrite the E008b module values, as in E008c.

## 4. Descriptive outputs (no decisions)

- **Real EVAL I5, I6 and I7 per cell**, beside the VMS, E008b and E008c
  values, with a flag `vms_level_density` = (real I7 ≥ 0.20 in both
  layouts).
- **G5 calibration** per cell: targets, final rates, residuals.
- **Meaning retention for D1 and D2**, computed over the used tokens:
  - homophones are collapsed for D1;
  - fraction of code tokens whose code type maps to more than one plaintext
    type;
  - conditional entropy H(plain type | code type) in bits per token.
  - This is not computed for D3.
- **Leave-I7-out and leave-I4-out sensitivity** of the G5 verdicts.

## 5. Claim ceiling

At most: "Mechanism X applied to these texts does / does not let the
calibrated local generator pass the local scorecard, at near-repeat density Y."

- A NOT_SPECIFIC result means that this scorecard cannot separate G from that
  meaningful mechanism. It does **not** show that the VMS is that mechanism or
  that language.
- An all-SPECIFIC result narrows N/C only for these mechanisms. It does not
  show that the VMS is meaningless.
- The line items stay non-informative for N, because the text is reflowed.

## 6. Implementation contract

- `run.py` writes `results.json` before `REPORT.md`.
- `validate.py` independently:
  - re-implements D1 and D2 and the Vietnamese tokenisation;
  - re-pours the text;
  - recomputes all real items with E008's independent `items()`;
  - checks the FAIL arithmetic, the verdicts, the labels and H017.
- Only derived numbers are committed.
