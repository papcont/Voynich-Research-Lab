# E007 — REPORT (interpretation, written after results.json)

**Decision: REPRODUCED_BUT_NOT_VALIDATED.** R1 = REPRODUCED. R2 gates 1–4 pass;
gate 5 (directional stability) fails in one major section (P). **H009 is not
supported as "uniquely explanatory".** P70 layer A is the best of the tested
segmentations overall, but not in every predeclared stratum.

- Evidence class: R1 `EXTERNAL_REPLICATION/REPRODUCTION`; R2
  `EXTERNAL_MODEL_EVALUATION`. Both are **NON-PROSPECTIVE**: P70 was built on
  the whole VMS. R3: DEFERRED.
- Source: ZL3b-n.txt, git blob `2a4533ab…`, sha256 `bf5b6d4a…`.
- Plan commit `2f77096`, Amendment 001 `d42d9f0`, Amendment 002 and code
  `6e26c74` (committed before the reveal).
- First reveal: `2026-12-13T19:55:36Z`, Python 3.13.18, numpy 2.5.3.
- Independent `validate.py` (own regex parser and own KT coder): **PASS**.

All numbers below come from `results.json`. The unit is bits per surface token
(bpt) over the 33,611 running-text strict tokens on 206 folios.

## R1 — reproduction of P70's structural values (ZL3b vs. their ZL_2b)

| quantity | ours (running text) | published (2b) | rule |
|---|---|---|---|
| non-degenerate parse | 99.60 % | — | ≥ 85 % ✔ |
| empty core | 55.27 % | 52.7 % | [42.7, 62.7] ✔ |
| total chain entropy | 10.113 bit | 10.311 bit | 10.311 ± 1.0 ✔ |
| H(P) / H(G\|P) / H(C\|P,G) / H(S\|P,G,C) | 2.793 / 1.367 / 3.291 / 2.662 | 2.788 / 1.374 / 3.622 / 2.527 | descriptive |

Inventory used: 8 prefixes, 9 gallows, 35 suffix values (published 33; the
difference is descriptive) and 1,490 distinct cores. On all strict tokens the
values are 54.82 % and 10.163 bit, which is descriptive only.

The chain-rule residual is 0 and H(W) equals the total. As frozen, this is
**an identity, not evidence**. R1 shows that the published layer-A parser can
be reimplemented and gives similar profile numbers on a newer transcription.
It does not show that the grammar is correct.

## R2 — predictive description length (primary, global prequential)

| model | data bpt | Δ vs P70 | total bpt (incl. model cost) | holdout bpt | P70 lower in folds |
|---|---|---|---|---|---|
| **P70** | **15.033** | — | **15.055** | **14.422** | — |
| A7 ch/sh not prefixes | 15.214 | +0.181 | 15.236 | 14.546 | 5/5 |
| A5 no gallows slot | 15.245 | +0.212 | 15.267 | 14.605 | 5/5 |
| A6 no suffix slot | 15.520 | +0.487 | 15.526 | 14.993 | 5/5 |
| A2 rest+suffix | 15.664 | +0.630 | 15.680 | 14.920 | 5/5 |
| A8 matched random 4-cut | 15.956 | +0.922 | 15.957 | 15.214 | 5/5 |
| A1 prefix+rest | 15.997 | +0.963 | 15.999 | 15.396 | 5/5 |
| A3 first/middle/last | 16.065 | +1.031 | 16.065 | 15.332 | 5/5 |
| A0 whole token | 16.906 | +1.872 | 16.906 | 16.111 | 5/5 |

Gates:

- **G1** reconstruction 100 % ✔.
- **G2** Δ(A0) = 1.872 ≥ 0.05 ✔.
- **G3** P70 beats every competitor by ≥ 0.18 bpt and in 5/5 cross-fitted
  folds ✔.
- **G4** total bpt is 15.055 vs 16.906 ✔. Model cost is ≈ 0.02 bpt. The
  core-escape share is 19.6 % of P70's data bits.
- **G5 ✘.** P70 is lowest in Currier A (15.83) and B (14.61), and in sections
  S, H and B. It is **not** lowest in section **P**: A6 has 16.996 vs P70's
  17.069 (Δ = −0.073) on 2,240 tokens and 16 folios. The frozen rule is
  "strictly lowest in every major section" with no margin, so the outcome is
  REPRODUCED_BUT_NOT_VALIDATED. Under this preregistration the label is final.

Descriptive only, not a gate:

- A folio bootstrap (2000 resamples) gives 95 % intervals for Δ against every
  competitor that exclude 0. The narrowest is A7 [0.154, 0.208].
- In manuscript file order the ranking is unchanged.
- The sensitivity readings move very little: A5_reparse Δ is +0.212 and
  A7_plain_removal Δ is +0.151, so P70's ch/sh-as-prefix call wins under both
  A7 readings.

## Interpretation (bounded by the claim ceiling)

1. **Much of the "factorization gain" is generic.** Any lossless 4-cut
   matched to P70's slot-length profile (A8) already saves 0.95 bpt relative
   to the whole-token code. Splitting lets novel tokens be coded from pieces
   that have been seen before. The part specific to P70's inventories is the
   remaining **0.92 bpt over A8**. That part is real in every fold and both
   Currier languages, and it is the effect size to cite, not the 1.87 against
   A0.
2. **Each P70 component earns its slot overall.** Removing the gallows slot
   costs 0.21 bpt, removing the suffix slot costs 0.49 bpt, and demoting ch/sh
   costs 0.18 bpt. These are modest effects compared with the ≈ 15 bpt totals.
3. **The suffix slot does not help in section P.** In section P, folding the
   suffix into the core codes better than separating it. This is a single
   stratum, observed after the reveal. Any account of why (for example, that
   pharmaceutical-section endings pattern differently) is **EXPLORATORY** and
   needs its own preregistration. It may not be used to redefine the
   E007 gate.
4. The benchmark only compares **segmentations** under one estimator. It says
   nothing about whether a meaningless generator (family G) or a cipher
   (family C) produces the same structure. That question belongs to E008.

Maximum claim permitted: *the published P70 layer-A four-slot factorization
reproduces on ZL3b and gives the lowest predictive description length among
the tested segmentations overall, in Currier A and B, and in three of four
major sections. It is not uniformly best (section P), so H009's "uniquely
explanatory" claim is not supported.* Morphemes, language and meaning are not
addressed.

## Not done / deferred

- A4 (Stolfi-inspired): DEFERRED_PRE_REVEAL.
- R3 transfer: DEFERRED.
- Layer B (`p70_rules_canonical.json`) and `enriched_records`: not used.
- Upstream "Super Grammar v03/v04" (added after our pin): out of scope.
