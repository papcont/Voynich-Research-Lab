# Current research status

## Claim ceiling

**Structural analysis only. No accepted plaintext, language identification, phonetic key or semantic lexicon.**

## Token-edge state

The most important edge phenomenon is a short-memory relationship between the end of one visible token and the beginning of the next. `y -> qo` is a major candidate. This does not imply that `q` means a specific article, preposition or sound.

## Compositional/token grammar

Repeated families support structural decomposition tests:

- `qokal / okal`
- `qokar / okar`
- `qokey / okey`
- `qokedy / okedy`
- `qokeedy / okeedy`

Right-side families include `ar/al/aiin/or/ol/am` and B-heavy `dy/edy/eedy`. These are structural candidates, not translated morphemes.

## Regime, hand and section

Currier A/B differences are not reducible to different people writing differently, but hand/section/regime remain confounded enough to require joint controls.

## Variable attachment

Candidate pairs already discovered in ZL3b:

- `otar.ar` and `otarar`
- `otar.al` and `otaral`
- `otar.aiin` and `otaraiin`
- `otar.am` and `otaram`
- `okar.ar` and `okarar`
- `okar.al` and `okaral`

The stronger claim — same underlying unit sequence — has **not passed a context-based holdout test**.

## Weak/rejected simple models

- deterministic A `y` <-> B `dy`: rejected;
- q as universal prose-only marker: rejected;
- q as mandatory line-start marker: rejected;
- delete q and reveal ordinary phrases: not supported;
- merge all predictable token boundaries into larger words: not supported.

## Current frontier

E006 is **complete with an INCONCLUSIVE_UNDERPOWERED result** (first reveal
2026-08-31, seed 20260831, `results.json` + independent `validate.py`). On the
frozen hash holdout (folds 3–4, 88 folios) only **1** k=2 canonical chain
(`ok|al|or`) had ≥2 fused AND ≥2 spaced occurrences, below the preregistered
power floor of 3; the frozen design therefore computes no target JSD and H008
stays **unresolved** (neither supported nor falsified). N2 would also have been
degenerate (fused/spaced of the same chain never share a folio). The narrow k=2
same-chain co-occurrence is simply too rare in ZL3b to power this test. No
grammar/threshold tuning is permitted on this revealed holdout; a powered
retest would require a separate preregistration.

E007 is **complete: REPRODUCED_BUT_NOT_VALIDATED** (first reveal 2026-12-13,
pre-reveal code `6e26c74`, independent `validate.py` PASS). The published P70
layer-A parser reproduces on ZL3b (R1). Under the frozen prequential KT
benchmark it has the lowest description length overall (15.033 bits/token vs
whole-token 16.906), beats every tested segmentation by ≥0.18 bits/token in 5/5
cross-fitted folds, and is lowest in Currier A, Currier B and sections S, H, B.
It is **not** lowest in section P, where the no-suffix variant A6 is 0.073
lower, so gate 5 fails and H009 ("uniquely explanatory") is not supported. About
half of the gain over the whole-token code is generic: a random lossless 4-cut
matched to P70's slot lengths (A8) already saves 0.95 bits/token, and the part
specific to P70 is 0.92 bits/token over A8. This is NON-PROSPECTIVE (P70 was
built on the whole VMS). The section-P exception is exploratory and may not
redefine the gate.

E008 is **complete: ALL_REJECTED** (2026-12-13; Stage 1 committed `1c1e025`
before the holdout; validator PASS). None of the eight implemented mechanisms
reproduces the held-out scorecard: bag of tokens, character Markov k=1–3,
token bigram, self-citation with or without place rules, and the P70 slot
generator.

- The **line-final character shift (I4) is reproduced by no entrant**. The
  best, G3S with a line-final new-word model, recovers about half.
- The **`y → qo` edge effect and edge MI are reproduced by order-2 character
  context** across the word separator, and by a token bigram. The edge state
  is shallow and local at this power.
- Self-citation in this minimal implementation overshoots repetition, because
  its frozen copy rates double-count chance matches. H011 is therefore
  falsified only at the implementation level.
- H012 (Markov ≤ 3 insufficient) held.

E009 (Deshuffling Matrix, H010) is **not executable**: the pinned upstream
repository is no longer publicly reachable (checked 2026-12-13) and no copy was
vendored. H010 stays untested; reconstructing the rules from memory would
break provenance.

E011 is **complete: DISCRIMINATING** (2026-12-13, role-swapped split, code
`15c935f` before the reveal, validator PASS).

- A **calibrated local generator (G5)** is NOT_REJECTED on all 13 E008
  scorecard pairs (H013 not falsified; the prediction was REJECTED). G5 has
  order-2 glyph context, position-specific word models, a boundary rule, a
  line-end closure and about 5 % copying.
- **Most observed local repetition is chance.** Calibrated deliberate copy
  rates are small.
- A last-glyph closure alone reproduces the line-end shift in Currier A but
  not in B (H014 falsified). Line-final B tokens differ beyond their last
  glyph (exploratory).
- None of this is evidence of meaninglessness: the tables are learned from
  the text, power is limited, and N/C planted controls are untested.

E008b is **complete: both corpora SPECIFIC, H015 SUPPORTED** (2026-12-13;
plan `708b9ac`, code `d06c80e`, validator PASS; the prediction was wrong).
Pliny NH 20–27 and UD Latin ITTB were poured into the VMS A/B layouts.

- The same scorecard that G5 passes on the VMS **rejects G5 on meaningful
  Latin**, mainly on near-repeats (I7) in all four layouts.
- Latin has about 3–5 % one-edit near-repeats, roughly chance from its real
  vocabulary. G5's word model over-produces them, and the calibration
  floors at zero.
- The VMS has 20–25 %, which G5 matches.
- So passing the scorecard is non-trivial. The separating property is the
  density of one-edit neighbours.
- This is not evidence of meaninglessness: one language, reflowed lines, no
  cipher controls yet (E008c queued).

E008c is **complete: all six cells SPECIFIC, H016 FALSIFIED** (2026-12-13;
plan `d300c17`, code `1b75b38`, validator PASS; the prediction was wrong).
Three frozen encodings of the same Latin passages were tested: vowel
homophony, verbose two-glyph coding and contraction with a mark.

- The scorecard still rejects G5 in every cell.
- Near-repeat density rises at most to 0.107 (verbose coding lowers it). The
  VMS has 0.20–0.25.
- So far the VMS is the only text whose one-edit-neighbour density exceeds
  what G5 produces by chance.
- Family C is not excluded: only three schemes with one parameterisation each
  were tested.

E010 is **NOT_EXECUTABLE** (2026-12-14).

- None of the three pinned semantic-claim repositories has a fixed, pinned
  and licensed mapping.
- `manuscript-phoneme-decipher` is excluded as a suspected lure: an
  automated commit-padding workflow, a promised engine that is absent, and
  download buttons.
- `voynichmanuscriptdecoded` keeps its key in Google Sheets only and has no
  licence.
- The stress protocol S1–S4 is frozen for any future claim.

The human chose option (d). Active: **E012** (PLAN_FROZEN 2026-12-14), a
line-preserving natural-language control. It uses medieval Latin and Old
French manuscript ground truth with real line breaks (HTR-United CREMMA, CC BY
4.0) to test whether VMS-scale line-end and line-start shifts and the
failure of a line-agnostic generator also occur in natural manuscripts
(H019–H022). E008d is **complete: all six cells SPECIFIC, H017 FALSIFIED** (2026-12-13;
plan `6fd83a4`, code `a766e83`, validator PASS; the prediction was correct).

- An abjad of ITTB Latin reaches **VMS-level near-repeat density** (22–24 %),
  so density alone is not unique to the VMS. G5 is still rejected there, but
  thinly: one I1 pair, the known I4 closure–copy artefact and a modest I7
  overshoot.
- Natural Vietnamese (one glyph per diacritic) has low density (4–6 %).
- The most common G5 failure on meaningful text is I1, an overshoot of edge
  MI. This may be partly a TRAIN-noise artefact.
E008e is **complete: VMS_FIT_LOST, H018 FALSIFIED** (2026-12-14; plan
`4d35802`, code `ead352e`, validator PASS). It repaired the two G5 artefacts:
R1 shrinks the boundary tables, R2 applies the closure only to new words.

- The repaired G5R is still rejected on all 14 meaningful-text controls.
- But G5R is **also rejected on the VMS** (A I7, B I1, B I2).
- The original G5 replicates under fresh seeds: it passes the VMS and fails
  14/14 controls.
- The shrinkage confirms the plug-in I1 overshoot on the controls, but it
  overcorrects.
- So the "local generator matches the VMS but not meaningful text" contrast
  is **implementation-fragile**. Further G-family claims need
  robustness across a preregistered family of implementations (optional
  E008f).

E010 is **NOT_EXECUTABLE** (2026-12-14).

- None of the three pinned semantic-claim repositories has a fixed, pinned
  and licensed mapping.
- `manuscript-phoneme-decipher` is excluded as a suspected lure: an
  automated commit-padding workflow, a promised engine that is absent, and
  download buttons.
- `voynichmanuscriptdecoded` keeps its key in Google Sheets only and has no
  licence.
- The stress protocol S1–S4 is frozen for any future claim.

The human chose option (d). Active: **E012** (PLAN_FROZEN 2026-12-14), a
line-preserving natural-language control. It uses medieval Latin and Old
French manuscript ground truth with real line breaks (HTR-United CREMMA, CC BY
4.0) to test whether VMS-scale line-end and line-start shifts and the
failure of a line-agnostic generator also occur in natural manuscripts
(H019–H022).
