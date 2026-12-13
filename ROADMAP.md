# Roadmap

| ID | Status | Purpose |
|---|---|---|
| E001 | HISTORICAL_EXPLORATORY | Reproduce matched `qo-/o-` family line-position effect |
| E002 | HISTORICAL_EXPLORATORY | Previous-final -> next-initial state model |
| E003 | HISTORICAL_EXPLORATORY | Same-hand A/B controls |
| E004 | HISTORICAL_EXPLORATORY | Module compatibility grammar |
| E005 | HISTORICAL_EXPLORATORY | Attached vs spaced final discovery |
| E006 | DONE — INCONCLUSIVE_UNDERPOWERED | Canonical final-chain holdout test |
| E007 | DONE — REPRODUCED_BUT_NOT_VALIDATED | Independent P70 grammar replication |
| E008 | DONE — ALL_REJECTED | Mechanism tournament (G family + Markov; N/C deferred to E008b) |
| E009 | NOT_EXECUTABLE — upstream unavailable | Deshuffling Matrix blind test |
| E010 | NOT_EXECUTABLE — no pinned, licensed, executable mapping | External decode-claim stress tests; stress protocol S1–S4 frozen for future claims; one repo excluded as suspected lure |
| E008b | DONE — BOTH_SPECIFIC (H015 supported) | Specificity control: scorecard on meaningful Latin (Pliny NH 20–27, ITTB) poured into the VMS layouts; G5 rejected on Latin via near-repeat density |
| E008c | DONE — ALL_SPECIFIC (H016 falsified) | C-family controls: vowel-homophonic / verbose 2-glyph / contraction encodings of the same Latin; near-repeat density rises at most to 0.107 vs VMS 0.20–0.25; G5 still rejected |
| E008d | DONE — ALL_SPECIFIC (H017 falsified) | Dense-neighbourhood controls: abjad of ITTB reaches VMS-level near-repeat density but G5 still (thinly) rejected; Vietnamese density low; I1 overshoot is the most common G5 failure |
| E008e | DONE — VMS_FIT_LOST (H018 falsified) | G5 artefact repair: repaired G5R still rejected on all 14 controls but also on the VMS; the G5 VMS-vs-control contrast is implementation-fragile |
| E008f | OPTIONAL (human decision) | Preregistered robustness family of generator implementations (boundary estimator × closure scope); G-family claims must hold across all members |
| E012 | COMPLETE | Line-preserving natural controls (CREMMA Latin/Old French): line-end shift 4–5× below VMS (H019 FALSIFIED), H020/H021 MIXED, G5 still rejected (H022 SUPPORTED) |
| **E013** | **READY_TO_FREEZE_PLAN** | Robustness of the VMS-vs-manuscript line-end contrast: inventory-normalised I4, within-line position control, permutation null |
| E011 | DONE — DISCRIMINATING | Calibrated self-citation (copy rates matched on development net of chance matches) + explicit line-end mechanism, fresh preregistration and split |

## Unscheduled ideas (not preregistered, no claims)

| Idea | Note |
|---|---|
| Certified deductive exclusions (Lean 4) | For universal, finite claims of the form "no key in class K can produce property P" (family C exclusions, fixed-key output bounds). Python searches and emits a certificate; a small Lean checker verifies it, preferably by kernel `decide` rather than `native_decide`. Label results **MATHEMATICAL**, not empirical: a proof shows what follows from a definition, not that the definition models the VMS. Not for E007; parser and MDL invariants are better covered by property-based tests in Python. Candidate home: E010 or a new experiment. |
| Meaningless-copy null vs edge effects | Do `voynich-scribe` outputs reproduce `y -> qo` (H003) and attachment pairs (H007)? Needs a fresh preregistration; see `external/repos.yml`. |
| Generator line-position conflict | `voynich-testbench` reports that no tested generator reproduces held-out line-position effects; `voynich-scribe` claims line start/end forms. Candidate discriminating test for E008. |
