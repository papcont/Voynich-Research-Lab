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

`E007_p70_replication` — **COMPLETED, REPRODUCED_BUT_NOT_VALIDATED** (first reveal 2026-12-13T19:55:36Z, pre-reveal code `6e26c74`, Amendments 001+002, independent validator PASS).

- R1 REPRODUCED on ZL3b: non-degenerate 99.6 %, empty core 55.3 % (published 52.7), total chain entropy 10.113 (published 10.311). The zero residual is an identity.
- R2: P70 has the lowest prequential KT description length overall (15.033 bits/token; A0 16.906). It beats A1, A2, A3, A5, A6, A7, A8 by ≥0.18 bits/token in 5/5 folds and is lowest in Currier A, B and sections S, H, B.
- **Gate 5 fails in section P** (A6 no-suffix lower by 0.073), so H009 "uniquely explanatory" is not supported.
- A random matched 4-cut (A8) already gains 0.95 bits/token over the whole token; the P70-specific gain is 0.92 over A8.
- The result is NON-PROSPECTIVE. The section-P exception is exploratory.

## Active frontier

`E008_mechanism_competition` — **PLAN_FROZEN** (see `experiments/E008_mechanism_competition/PLAN.md`). Eight entrants (G0 bag, G1_1–3 char Markov, G2 token bigram, G3 self-citation, G3S self-citation + place rules, G4 P70 slots), seven items (edge MI, y→qo, line-start/-end JSD, length, exact/near repeat), per Currier language. Stage 1 (D1→D2, development only) selects informative items and is committed before Stage 2 (development→holdout). Hypotheses H011 (G3S sufficient) and H012 (Markov ≤3 insufficient). N/C deferred to E008b. No metric computed. Inputs: E007 benchmark machinery (`voynichlab.mdl`, `p70`), the 2026-12-13 scouting in `external/repos.yml` (voynich-scribe, voynich-testbench), and the unscheduled ideas in `ROADMAP.md`.

## Previously completed

- `E007_p70_replication` — REPRODUCED_BUT_NOT_VALIDATED (P70 best overall, not in section P; H009 not supported as uniquely explanatory).
- `E006_canonical_sequence_holdout` — INCONCLUSIVE_UNDERPOWERED (1 qualifying holdout chain < floor 3; H008 unresolved; no tuning of the revealed holdout).

## After E006

- E007 — independently reimplement and stress-test the P70 4-slot grammar.
- E008 — common-scorecard competition between language/cipher/generator/state-module models.
- E009 — independent blind implementation/test of the Deshuffling Matrix.
- E010 — stress-test external full-decode claims without treating their glosses as truth.
