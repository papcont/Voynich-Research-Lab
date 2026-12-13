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

`E008d_dense_neighbourhood_controls` — **COMPLETED, ALL_SPECIFIC** (2026-12-13; plan `6fd83a4`, code `a766e83`, validator PASS). Mechanisms: D1 contraction + homophony, D2 abjad (Latin), D3 natural Vietnamese (UD VTB, two disjoint samples).

- H017 is FALSIFIED, as predicted.
- ITTB abjad reaches VMS-level near-repeat density (0.225 / 0.235). G5 is rejected there only thinly (A I1 plus the I4 artefact).

## Active frontier

`E008e_g5_artefact_repair` — **PLAN_FROZEN** (2026-12-14). R1 shrinks the boundary tables (λ by TRAIN leave-one-folio-out), R2 applies the closure only to new words. Entrants: G0, G5, G5B, G5C, and the decision entrant G5R. Cells: the VMS (E011 setting) and 14 controls. Tests H018. Next: implement, commit before the reveal, run. After that: `E010_external_claim_stress_tests`.

## Previously completed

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
