# E011 — REPORT (interpretation, written after results.json)

**Outcome: DISCRIMINATING.**

- **H013 NOT_FALSIFIED**: the calibrated self-citation generator G5 is
  NOT_REJECTED on all 13 scorecard pairs, contrary to the pre-result
  prediction.
- **H014 FALSIFIED**: the line-end closure on an order-2 chain (G1_2E) fails
  I4 in Currier B.

Provenance:

- Evidence class `FROZEN_HOLDOUT` (role-swapped: E008 holdout folios = TRAIN,
  E008 development folios = EVAL).
- Plan `cecc06e`, code and Amendment 001 `15c935f` (before the reveal).
- The E008 scorecard and generator code are imported unchanged (`c1529a4`).
- α = 0.05/13. Seeds: generation 20261220–24, bootstrap 20261225,
  calibration 20261230–37.
- Independent `validate.py` PASS.

## Results (D = generated − real; `*` = FAIL; [99.6 % CI])

| item | lang | real | G1_2 | G3S | G1_2E | **G5** |
|---|---|---|---|---|---|---|
| I1 edge MI | A | .098 | +.041* | −.017 | +.037* | +.017 [−.017, +.039] |
| I2 y→qo | A | .077 | −.008 | −.010 | −.008 | −.005 [−.042, +.031] |
| I3 line start | A | .051 | −.005 | −.019* | −.005 | −.007 [−.019, +.004] |
| I4 line end | A | .032 | −.031* | −.013* | −.009 | +.003 [−.010, +.012] |
| I5 length | A | 4.82 | +.004 | +.056 | +.004 | +.005 [−.108, +.124] |
| I6 exact repeat | A | .080 | −.021* | +.039* | −.023* | −.005 [−.021, +.011] |
| I7 near repeat | A | .203 | −.034* | +.092* | −.034* | −.009 [−.028, +.009] |
| I1 edge MI | B | .179 | +.017 | −.064* | +.017 | −.014 [−.039, +.017] |
| I2 y→qo | B | .257 | −.010 | −.094* | −.011 | −.034 [−.077, +.023] |
| I3 line start | B | .070 | +.001 | −.034* | +.000 | −.015 [−.030, +.001] |
| I4 line end | B | .038 | −.038* | −.019* | −.021* | −.005 [−.016, +.008] |
| I6 exact repeat | B | .101 | −.033* | +.040* | −.035* | −.004 [−.023, +.015] |
| I7 near repeat | B | .249 | −.028* | +.114* | −.030* | −.004 [−.025, +.015] |

Failed pairs (of 13):

- G1_2: 7
- G3S: 10
- G1_2E: 6
- **G5: 0**

I5 in B is descriptive only; G5 exceeds the ceiling there, but it is not a
scorecard pair.

**G5 calibration on TRAIN.** Final unconditional per-class (copy-exact,
copy-edit) probabilities, with targets in parentheses (the observed exact and
near shares):

| lang | initial | internal | final |
|---|---|---|---|
| A | .005, .018 (.034, .105) | .031, .044 (.097, .212) | .022, .062 (.067, .191) |
| B | .015, .070 (.043, .196) | .050, .058 (.115, .259) | .003, .001 (.063, .195) |

The last-iteration residuals are ≤ 0.018 in absolute value.

## Interpretation (within the claim ceiling)

1. **Most of the observed local repetition is chance, not copying.**
   - Once copy rates are calibrated net of the chance matches produced by a
     position-conditioned order-2 character model, very little deliberate
     copying is needed. Internal positions need about 3–5 % exact and 4–6 %
     edited copies.
   - At the line end in B, almost none is needed (0.3 % / 0.1 %), even though
     6 % / 20 % of tokens repeat or nearly repeat a window token.
   - E008's G3/G3S overshoot came entirely from double counting.
   - This weakens repetition rates as evidence of a copying scribe. A small,
     vocabulary-like glyph distribution makes near-repeats common by itself.
2. **A local, meaningless mechanism reproduces the whole 13-pair scorecard at
   this power.** The components are:
   - character context of order 2;
   - position-specific word models;
   - a boundary rule (first glyph given the previous token's last glyph);
   - a line-end closure;
   - light calibrated copying.

   This agrees with voynich-scribe's broader claims, but it is our own
   independent minimal reimplementation.

   This is **not** evidence that the text is meaningless. The tables are
   learned from the text itself, so G5 describes *how local glyph statistics
   combine*, not where they come from. A natural-language or cipher text with
   the same local statistics could pass too, which is why E008b (N/C planted
   controls) is needed. Power is also limited: I2 CIs are about ±0.05 against
   real values of 0.08–0.26.
3. **The line-end shift is not just a last-glyph rewrite (H014 falsified).**
   - Re-drawing only the final glyph of the line-final token reproduces I4 in
     Currier A, but only about 44 % of it in B (D = −.021 of .038).
   - G5 reproduces it in both languages. G5 adds a line-final word model on
     top of the closure.
   - In B, then, line-final tokens differ in more than their last glyph. That
     is exploratory, and the exact component responsible has not been
     isolated.
4. **Order-2 character chains are sensitive to training size.**
   - With the smaller role-swapped TRAIN (A: 2,985 tokens), G1_2 overshoots
     edge MI in A (+.041). In E008 it matched.
   - Sparse high-order tables exaggerate edge dependence. G5's backoff design
     does not.

Maximum claim:

> On role-swapped held-out folios, a calibrated local generator (order-2 glyph
> context, position-specific word models, boundary rule, line-end closure,
> about 5 % copying) is not rejected on any of the 13 E008 scorecard pairs. A
> last-glyph closure alone does not reproduce the Currier-B line-end shift.

No semantics, no meaninglessness claim.

## Limitations

- The design was motivated by E008 holdout results. The role swap keeps those
  folios out of evaluation, but the real-text aggregates of the evaluation
  folios were computed in E008.
- The scorecard has 13 pairs. Other known regularities (paragraph structure,
  gallows-initial lines, long-range page similarity) are not tested.
- Lines containing uncertain readings were dropped.
- Section was not conditioned.
