# RESUME — deterministic restart point

## Read order

1. `CLAUDE.md`
2. `RESEARCH_STATE.json`
3. `RESEARCH_PROTOCOL.md`
4. `research/STATUS.md`
5. `research/hypothesis-ledger.tsv`
6. active experiment plan

## Current accepted state

No plaintext decipherment is accepted.

Retained structural observations:

- Voynich tokens have highly constrained internal form.
- Currier A/B is statistically real but not identical to scribal hand.
- The same LFD hand can produce different Currier regimes.
- Previous token-final glyphs strongly predict next token-initial classes in some regimes, especially Biological-B `y -> qo`.
- Complete previous-token identity appears much less informative for the next initial than the edge class, so a short-memory boundary/state layer is plausible.
- Families such as `qokal/okal`, `qokar/okar`, `qokedy/okedy`, `qokeedy/okeedy` support compositional testing; semantics remain unknown.
- Short finals such as `ar`, `al`, `aiin`, `or`, `ol`, `am` occur both free and inside longer forms.
- Candidate attachment pairs include `otar.ar <-> otarar`, `otar.al <-> otaral`, `otar.aiin <-> otaraiin`, `otar.am <-> otaram`, `okar.ar <-> okarar`, `okar.al <-> okaral`.
- q-bearing families do not show identical attachment behavior; e.g. `qokar.ar` is observed while exact `qokarar` has not been located in the current ZL3b search. This is exploratory.
- Simple "remove q" normalization did not reveal normal repeated phrase structure.
- Simply merging highly predictable token boundaries did not create compelling repeated multi-token units.
- Section, hand, regime, locus and line effects must be separated before semantic claims.

## Last completed experiment

`E011_calibrated_selfcitation_line_end` — **COMPLETED, DISCRIMINATING** (2026-12-13; plan `cecc06e`, code `15c935f`, validator PASS). Role-swapped split: E008's holdout is TRAIN and its development folios are EVAL. The E008 scorecard is reused unchanged.

- G5 (calibrated self-citation + place/boundary rules + line-end closure) is NOT_REJECTED on 13/13 pairs, so H013 is not falsified.
- G1_2E (order-2 chain + closure) fails I4 in B, so H014 is falsified.
- Calibrated copy rates are small, which means most local repetition is chance.
- This is not evidence of meaninglessness.

## Active frontier

`E008b_latin_specificity_control` — **PLAN_FROZEN** (2026-12-13). Meaningful-text control: Pliny NH 20–27 and UD Latin ITTB poured into the VMS layouts and scored with the E008/E011 scorecard (I2 excluded, 12 pairs per corpus, G0 as power anchor). Fetch the corpora with `python scripts/fetch_latin_controls.py` (gitignored `data/raw/`). Next: implement run.py/validate.py, commit them before the reveal, then run. After that: `E010_external_claim_stress_tests` (READY_TO_FREEZE_PLAN, stub).

## Previously completed

- `E011_calibrated_selfcitation_line_end` — DISCRIMINATING (G5 passes all 13 pairs; closure-only fails line-end in B).
- `E009_deshuffling_blind_test` — NOT_EXECUTABLE (pinned upstream no longer reachable; H010 untested).
- `E008_mechanism_competition` — ALL_REJECTED (line-end effect unexplained by all eight generators; edge effect reproduced by order-2 char context).
- `E007_p70_replication` — REPRODUCED_BUT_NOT_VALIDATED (P70 best overall, not in section P; H009 not supported as uniquely explanatory).
- `E006_canonical_sequence_holdout` — INCONCLUSIVE_UNDERPOWERED (1 qualifying holdout chain < floor 3; H008 unresolved; no tuning of the revealed holdout).

## After E006

- E007 — independently reimplement and stress-test the P70 4-slot grammar.
- E008 — common-scorecard competition between language/cipher/generator/state-module models.
- E009 — independent blind implementation/test of the Deshuffling Matrix.
- E010 — stress-test external full-decode claims without treating their glosses as truth.
