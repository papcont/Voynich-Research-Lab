# E012 — line-preserving natural-language controls: do real manuscript lines show VMS-like line effects? (FROZEN PLAN)

Status: **PLAN_FROZEN** (2026-12-14). **No item value has been computed on
either manuscript corpus.**

Only the following were inspected:

- the ALTO tag inventory;
- a few raw line strings, to check the format;
- page, line and token counts;
- character inventory sizes of the original and ChocoMufin versions.

## 0. Purpose

The strongest unexplained VMS feature in E008/E011 is the **line-end glyph
shift** (I4):

- real EVAL values are 0.032 (A) and 0.038 (B) nats;
- a line-agnostic order-2 glyph chain (G1_2) reproduces about 0 of it and
  fails in both layouts.

The **line-start shift** (I3: 0.050 and 0.070) is reproduced by G1_2, through
its line-start context.

Every natural-language control so far (E008b–d) used *reflowed* text, so its
line items were meaningless. E012 uses manuscripts whose **physical line
breaks** are transcribed, and asks:

- Do natural medieval manuscripts show line-end and line-start shifts of VMS
  magnitude?
- Do they defeat a line-agnostic generator in the same way?

## 1. Corpora (CC BY 4.0, pinned; local only)

| id | dataset | pin | content |
|---|---|---|---|
| **LAT** | HTR-United/CREMMA-Medieval-LAT | `2925259` | Latin manuscripts, 12th–16th c.; 120 pages, 6,422 main lines, 54,502 tokens |
| **FRO** | HTR-United/cremma-medieval | `bc4a105` | Old French manuscripts, 12th–15th c.; 279 pages, 21,423 main lines, 140,078 tokens |

**Version and population**

- Version: the **ChocoMufin-normalised** files (`*.chocomufin.xml`), which
  use the project's homogenised sign table. This is the primary analysis.
- The original files are used only for a descriptive I3/I4 sensitivity check.
- Population and tokenisation follow `voynichlab.alto`:
  - lines in `MainZone*` blocks;
  - `DefaultLine` or untagged lines;
  - NFD;
  - punctuation, digits, separators and control characters become spaces;
  - case is kept.
- A word split at a line end therefore stays a fragment on both lines, as it
  is on the page.

**Folio unit and page sample**

- The folio unit is the ALTO page (file stem without `.chocomufin`).
- Power is matched to the VMS:
  1. Pages are ordered by `sha256("E012:" + corpus + ":" + page_id)`.
  2. Pages are taken in that order until the cumulative token count reaches
     at least 25,564 (the E008b total).
- The split is TRAIN iff `sha256("E012-SPLIT:" + page_id) % 5 ∈ {3,4}`, and
  EVAL otherwise. This mirrors E011's 40/60 role.

## 2. Hypotheses

The VMS reference values come from E011 (real EVAL): I4 0.0322 / 0.0379 and
I3 0.0505 / 0.0699. Each threshold below is **half the smaller VMS value**.

| id | claim | decision | prediction |
|---|---|---|---|
| **H019** | Natural manuscripts show a VMS-scale **line-end** shift | SUPPORTED iff, in **both** corpora, EVAL I4 ≥ 0.0161 nats **and** its folio-bootstrap CI at level 1 − 0.05/4 excludes 0. FALSIFIED iff in both corpora either condition fails. MIXED otherwise. | SUPPORTED (p ≈ 0.5): line-final fragments and abbreviations |
| **H020** | Natural manuscripts show a VMS-scale **line-start** shift | Same rule for I3, with threshold 0.0253 | SUPPORTED (p ≈ 0.45): line-initial fragments |
| **H021** | A line-agnostic chain (G1_2) fails I4 on natural manuscripts, as it does on the VMS | SUPPORTED iff G1_2 FAILs the I4 pair in both corpora; FALSIFIED iff in neither; MIXED otherwise | SUPPORTED (p ≈ 0.55) |
| **H022** | With real lines the scorecard stays specific: G5 is rejected on natural text | Per corpus, the E008b label rule with entrants G0 and G5. SUPPORTED iff both SPECIFIC, FALSIFIED iff both NOT_SPECIFIC, MIXED or INCONCLUSIVE otherwise | SUPPORTED (p ≈ 0.7) |

The α for H019 and H020 is 0.05/4, for 2 items × 2 corpora.

## 3. Scorecard

- Entrants are those of E011, with G0 added: G0_bag, G1_2, G1_2E and G5.
  - The code is E008 `run.py` @ `c1529a4` and E011 `run.py` @ `15c935f`,
    unchanged.
  - The closure is fitted on TRAIN.
  - G5 calibration uses seeds 20261230–37.
- Items: I1, I3, I4, I5, I6 and I7. I2 is excluded because it is specific to
  VMS glyphs.
- There is a single layout per corpus, so there are **6 pairs per corpus**,
  and α = 0.05/6.
- FAIL rule, undefined-value rule and folio bootstrap are as in E008/E008b.
- Seeds: generation `20261320 + s` (s = 0..4), bootstrap `20261325`,
  B = 2000.

## 4. Descriptive outputs (no decisions)

- Full-corpus I3/I4 point values, using all pages.
- I3/I4 on the original (non-ChocoMufin) files.
- Fraction of main lines whose raw string ends in a hyphen-like character
  (`-`, `⸗`, `=`, `¬`).
- Entropy of line-final versus non-final last glyphs.
- Per-entrant D values; G5 calibration.

## 5. Dependency and confounds

- The page is the bootstrap unit.
- Pages from one manuscript fall into both arms, as with the VMS.
- Manuscripts differ in scribe and genre. This is not controlled, and it is
  declared.
- Hyphenation and abbreviation conventions follow the CREMMA guidelines. They
  are part of what is being tested, not a confound to remove.

## 6. Claim ceiling

At most: "Medieval Latin and Old French manuscripts, transcribed
graphemically with real line breaks, do / do not show line-end and
line-start glyph shifts of VMS magnitude, and do / do not defeat a
line-agnostic generator in the same way."

- If they do, the VMS line effects are not evidence against meaningful text.
- If they do not, the VMS line effects are unusual relative to these
  manuscripts. That would still not be evidence of meaninglessness.

## 7. Implementation contract

- `run.py` writes `results.json` before `REPORT.md`.
- `validate.py`:
  - imports no `run.py`;
  - re-reads the pages with its own ALTO parsing and tokenisation;
  - re-derives the sample and split;
  - recomputes the real items with E008's independent `items()`;
  - recomputes the real-item CIs from its own bootstrap with the same seed;
  - checks the FAIL arithmetic, the verdicts and H019–H022.
