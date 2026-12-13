# E008b — specificity control: does the local scorecard see meaningful text? (FROZEN PLAN)

Status: **PLAN_FROZEN** (2026-12-13). **No item value, generator output or
calibration has been computed on any Latin text.** Only the token totals and
alphabets in §3 were inspected.

## 0. Purpose

In E011, the calibrated local generator G5 passed all 13 VMS scorecard pairs.
That result is informative about mechanism family only if the scorecard can
*reject* G5 when the target text is known to be meaningful. E008b runs the
identical pipeline with **meaningful Latin** as the target text.

- **If G5 also passes on Latin**, passing the scorecard is not evidence about
  meaning (NOT_SPECIFIC), and E011 says nothing about N vs G.
- **If G5 fails on Latin but passed on the VMS**, the VMS lacks a
  scorecard-visible property that Latin has, at this power.

Evidence class: `FROZEN_CONTROL`. The plan is preregistered, and no Latin item
value was computed before the freeze. The folio-layout split is E011's.

## 1. Hypothesis

| id | claim | pre-result prediction |
|---|---|---|
| **H015** | The local scorecard is **specific**: it rejects G5 when the target text is meaningful Latin | **Falsified** (subjective p ≈ 0.65): G5 NOT_REJECTED on both corpora, because every item is local and Latin's local statistics are learnable. G0 REJECTED on ≥ 1 corpus (p ≈ 0.6). |

Per-corpus label, evaluated in this order:

1. `SPECIFIC` if G5 is REJECTED (≥ 1 FAIL among the 12 pairs);
2. `UNDERPOWERED` if G5 is NOT_REJECTED and the power anchor G0 is also NOT_REJECTED;
3. `NOT_SPECIFIC` if G5 is NOT_REJECTED and G0 is REJECTED.

H015 status:

| PLINY \ ITTB | SPECIFIC | NOT_SPECIFIC | UNDERPOWERED |
|---|---|---|---|
| SPECIFIC | SUPPORTED | MIXED | INCONCLUSIVE |
| NOT_SPECIFIC | MIXED | **FALSIFIED** | INCONCLUSIVE |
| UNDERPOWERED | INCONCLUSIVE | INCONCLUSIVE | INCONCLUSIVE |

## 2. Corpora (licences verified at pin; local only, never committed)

| id | text | pin | licence |
|---|---|---|---|
| **PLINY** | Pliny, *Naturalis Historia*, **books 20–27** (medicines from plants), Mayhoff ed., Perseus TEI | PerseusDL/canonical-latinLit `ec4cd4e`, blob `01c917ea…` | CC BY-SA 4.0 |
| **ITTB** | Index Thomisticus Treebank (medieval Latin), `la_ittb-ud-train.conllu` | UniversalDependencies/UD_Latin-ITTB `16cc97f`, blob `710eb569…` | CC BY-NC-SA 3.0 |

- Extraction: `voynichlab.latin` (`tei_book_tokens`, `conllu_tokens`, ligature
  map, NFKD, lowercase, `[a-z]+`). Fetch with `scripts/fetch_latin_controls.py`.
- Alphabets: Pliny `abcdefghilmnopqrstuvxyz`, ITTB `abcdefghilmnopqrstuxyz`.
- Totals: Pliny 20–27 has 76,736 tokens; ITTB train has 335,633 tokens.

## 3. Layout and pouring

- Layouts are the real VMS E011 layouts per Currier language: the same
  population rule, folios, lines and token counts per line, with TRAIN = E008
  folds {3, 4} and EVAL = E008 folds {0, 1, 2}.
- Pouring: for each corpus, take the token stream from its start.
  1. Fill the Currier-A layout, covering all A folios (TRAIN ∪ EVAL) in
     `sorted()` folio order and lines in order, consecutively.
  2. Continue with the next tokens and fill the Currier-B layout the same way.
  3. This uses 7,809 + 17,755 = 25,564 tokens per corpus.
- TRAIN and EVAL therefore hold interleaved passages of one continuous text.
- Line breaks are artificial (the text is reflowed). Items I3 and I4 are
  expected to carry little or no signal on Latin. That is recorded here in
  advance and is not a defect.

## 4. Entrants (code reused unchanged)

`G0_bag`, `G1_2`, `G3S` come from E008 `run.py` @ `c1529a4`. `G1_2E` and `G5`
(closure and calibration) come from E011 `run.py` @ `15c935f`.

- G5's calibration runs on the Latin TRAIN, with the calibration seeds frozen
  in E011 (20261230–37).
- The closure is fit on the Latin TRAIN.
- G0 is the **power anchor**.

Generation seeds: `20261240 + s`, s = 0..4. Bootstrap: `default_rng(20261245)`,
B = 2000, per (corpus, layout).

## 5. Items, α and FAIL rule

- Items I1, I3, I4, I5, I6, I7 are computed exactly as in E008, using the
  imported functions.
- **I2 (`y → qo`) is excluded**, because it is defined on VMS glyphs. In
  Latin, "ends in y" is nearly empty, so the item is undefined or degenerate.
- Pairs per corpus: 6 items × 2 layouts = 12, with α = 0.05/12.
- FAIL rule as in E008: the paired folio-bootstrap CI at level 1−α excludes 0
  **and** |D| > |C_ref|, with C_ref = stat(Latin TRAIN) − stat(Latin EVAL).
- Undefined and UNSTABLE handling as in E008 Amendment 001 §11. An UNSTABLE
  pair is descriptive.
- An entrant is REJECTED (per corpus) iff it FAILS ≥ 1 of the 12 pairs.

## 6. Descriptive outputs (no decisions)

- The G5 calibrated copy rates on Latin, compared with E011's VMS values (are
  deliberate copy rates near zero for meaningful text?).
- The Latin item values beside the VMS values.
- Per-item D for all entrants.

## 7. C family

C is **deferred to E008c**. A simple letter substitution leaves every item
invariant up to relabelling, so it would reproduce the plaintext result
exactly. Non-trivial ciphers (homophonic or verbose) need their own frozen
tables and power analysis.

## 8. Claim ceiling

At most: *"On reflowed Latin (Pliny 20–27; ITTB) the scorecard does / does not
reject the calibrated local generator."*

- A NOT_SPECIFIC result means that passing the scorecard cannot separate
  meaningful from meaningless text. It does **not** mean the VMS is meaningful.
- A SPECIFIC result does not mean the VMS is meaningless.
- No decipherment or language claim is made.

## 9. Implementation contract

- `run.py` imports E008 `run.py` and E011 `run.py` unchanged.
  - FAIL logic is E011 `compare`, extended only by G0 and the E008
    undefined-value rule: real undefined → pair not failed; generator
    undefined and real defined → FAIL.
- It writes `results.json` before `REPORT.md`.
- `validate.py` independently checks the following:
  1. Source blob identities.
  2. The poured texts reproduce the VMS layout exactly: same folios, lines
     and tokens per line.
  3. Each poured corpus is one contiguous slice of the extracted stream,
     A then B, starting at index 0.
  4. A recomputation of every real-Latin TRAIN and EVAL item value with
     E008's independent validator `items()`.
  5. The C_ref arithmetic, the FAIL arithmetic from the reported D/CI/C_ref,
     the verdicts, the per-corpus labels and H015, all against this plan.
- Raw texts stay in `data/raw/`. Only derived numbers are committed. No
  Latin text excerpts beyond single tokens appear in committed files.
