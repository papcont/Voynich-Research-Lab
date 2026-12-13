# E008c — C-family controls: can an encoding of meaningful Latin pass the local scorecard? (FROZEN PLAN)

Status: **PLAN_FROZEN** (2026-12-13). **No item value has been computed on any
encoded text.** The plaintext passages and their (unencoded) item values are
already known from E008b; that exposure is the point of this design (paired
comparison), and is declared here.

## 0. Purpose

E008b: the scorecard rejects the calibrated local generator G5 on meaningful
Latin, mainly because Latin has few one-edit near-repeats (3–5 %) while the VMS
has 20–25 % and G5 matches the VMS. This leaves family C open: an encoding,
cipher or shorthand of meaningful text could create the dense one-edit
neighbourhood. E008c applies three **frozen, non-trivial** schemes to exactly
the E008b token streams and reruns the identical pipeline.

## 1. Hypothesis

| id | claim | pre-result prediction |
|---|---|---|
| **H016** | Some frozen C-scheme applied to meaningful Latin makes the scorecard **not specific**: G5 NOT_REJECTED while G0 is REJECTED | **Supported** (subjective p ≈ 0.55). Per scheme: C1 homophonic → NOT_SPECIFIC (p ≈ 0.5); C3 abbreviation → NOT_SPECIFIC (p ≈ 0.5); C2 verbose → SPECIFIC (p ≈ 0.7). |

Per-cell label (scheme × corpus), exactly as E008b, in this order:
`SPECIFIC` if G5 REJECTED; `UNDERPOWERED` if G5 and G0 both NOT_REJECTED;
`NOT_SPECIFIC` if G5 NOT_REJECTED and G0 REJECTED.

H016 decision (replication across corpora is required, to limit the
"any of three schemes" multiplicity):

- **SUPPORTED** iff at least one scheme is NOT_SPECIFIC on **both** PLINY and ITTB;
- **FALSIFIED** iff every scheme is SPECIFIC on both corpora;
- **INCONCLUSIVE** otherwise (including any UNDERPOWERED cell that would decide it).

## 2. Inputs

Exactly the E008b streams: Pliny NH books 20–27 (Perseus, CC BY-SA 4.0) and
UD Latin ITTB train (CC BY-NC-SA 3.0), extracted with `voynichlab.latin`,
identities as in E008b. Encoding is word by word (token count unchanged), then
poured into the VMS A then B layouts exactly as in E008b, so every cell uses
the same 25,564 plaintext tokens per corpus in the same positions as E008b.

## 3. Schemes (fixed now; no other parameterisation will be tried)

Output glyphs are drawn from `A–Z` and `0–9` (never lower-case), so E008's
VMS-specific `qo` class can never arise. All items are invariant to
relabelling of glyphs, so the concrete symbols carry no information.

- **C1_HOMOPHONIC** — each vowel `a e i o u y` has **2** homophones, every
  other letter **1** symbol. Symbols are assigned in sorted-letter order
  (`a`→`A`,`B`; `b`→`C`; …) over the alphabet `a–z`. For every occurrence of
  a vowel the homophone is drawn uniformly with
  `numpy.random.default_rng(20261270 + c)` (c = 0 PLINY, 1 ITTB), one draw per
  vowel occurrence in stream order. Models historical vowel homophony.
- **C2_VERBOSE** — each letter `a–z` becomes a fixed **2-glyph code** over a
  **6-glyph** inventory `ABCDEF` (36 codes). The 26 codes are the first 26 of
  `default_rng(20261271).permutation(36)` applied to the lexicographic code list
  `AA, AB, …, FF`, assigned to `a…z` in order. Same table for both corpora.
- **C3_ABBREV** — contraction: a word of length ≥ 5 becomes its first 3
  letters + its last letter + the mark `9` (e.g. a 7-letter word → 5 glyphs);
  words of length ≤ 4 are unchanged; then letters map to upper case
  (`a`→`A`, …). Models medieval contraction (stem + ending + mark); lossy.

## 4. Pipeline (unchanged from E008b)

Arms: TRAIN = E008 folds {3,4}, EVAL = folds {0,1,2} (E011 role swap).
Entrants: G0_bag, G1_2, G3S, G1_2E, G5 (E008 `run.py` @ `c1529a4`, E011
`run.py` @ `15c935f`; G5 calibration seeds 20261230–37 as frozen in E011).
Items: I1, I3, I4, I5, I6, I7 (I2 excluded); 12 pairs per cell;
α = 0.05/12 per cell; E008 FAIL rule and undefined-value rule as implemented
in E008b `run.py` @ `d06c80e`, whose `compare` is imported unchanged.
Seeds: generation `20261260 + s` (s = 0..4), bootstrap `20261265`, B = 2000.
(E008b's module-level seeds are overridden by the E008c values before calling
its `compare`; nothing else is changed.)

## 5. Descriptive outputs (no decisions)

- real EVAL I6/I7 per cell beside E008b plaintext and VMS (E011) values;
- G5 calibration targets, final rates and residuals per cell;
- leave-I7-out and leave-I4-out sensitivity of G5 verdicts (as in E008b).

## 6. Degrees of freedom and selection

Three schemes × one parameterisation each, fixed before any encoded value was
computed. The choice of schemes was motivated by E008b's I7 finding (declared).
No scheme will be added, dropped or re-parameterised after the reveal within
E008c; any follow-up is a new preregistered experiment.

## 7. Claim ceiling

At most: "Scheme X applied to reflowed Latin does / does not let the calibrated
local generator pass the local scorecard." A NOT_SPECIFIC cell means families C
and G are not separated by this scorecard for that scheme; it is not evidence
that the VMS uses that scheme. A uniformly SPECIFIC result narrows C only for
these three schemes. No decipherment claim.

## 8. Implementation contract

- `run.py` imports E008b `run.py` (pouring, `compare`, labels) and writes
  `results.json` before `REPORT.md`.
- `validate.py` re-implements the three encoders independently, re-pours with
  the E008 validator's VMS layout, recomputes all real TRAIN/EVAL items with
  E008's independent `items()`, and re-checks FAIL arithmetic, verdicts, labels
  and H016.
- Only derived numbers are committed; no plaintext or ciphertext excerpts.
