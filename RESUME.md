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

`E010_external_claim_stress_tests` — **NOT_EXECUTABLE** (2026-12-14). Audit: `audit.py` → `results.json`, validator PASS.

- No pinned semantic claim has an executable, pinned and licensed mapping.
- One repository is excluded as a suspected lure (do not download from it).
- The stress protocol S1–S4 is frozen for future claims.

## Active frontier

`E012_line_preserving_natural_controls` — **PLAN_FROZEN** (2026-12-14).

- Data: CREMMA Latin and Old French manuscript ground truth with real line breaks. Fetch with `python scripts/fetch_htr_controls.py` (gitignored `data/raw/htr/`).
- Tests: H019 (line-end I4 at VMS scale), H020 (line-start I3), H021 (G1_2 fails I4), H022 (G5 still rejected).
- Next: implement, commit before the reveal, run.

## Previously completed

- `E010_external_claim_stress_tests` — NOT_EXECUTABLE (no executable pinned decode; one lure repo excluded).
- `E008e_g5_artefact_repair` — VMS_FIT_LOST (repaired generator fails the VMS too; G5 contrast implementation-fragile; H018 falsified).
- `E008d_dense_neighbourhood_controls` — ALL_SPECIFIC (abjad reaches VMS-level density; rejection thin; H017 falsified).
- `E008c_c_family_encoding_control` — ALL_SPECIFIC (3 encodings of Latin still rejected; near-repeat density far below VMS; H016 falsified).
- `E008b_latin_specificity_control` — BOTH_SPECIFIC (scorecard rejects G5 on meaningful Latin via near-repeat density; H015 supported).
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
