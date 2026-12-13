# E008 — REPORT (interpretation, written after results.json)

**Outcome: ALL_REJECTED.** Every one of the eight implemented entrants fails
at least one informative held-out item.

- **H011 (minimal self-citation + place rules suffices): FALSIFIED** for this
  implementation.
- **H012 (character Markov ≤ 3 insufficient): NOT_FALSIFIED**; the prediction
  held.

Provenance:

- Evidence class `FROZEN_HOLDOUT`. The folio split is fresh, but the corpus
  had been explored before (see PLAN).
- Plan `b061499`, Amendment 001 and code `c1529a4`, Stage 1 committed as
  `1c1e025` before the holdout ran.
- Seeds: generation 20261214–18, bootstrap 20261219, B = 2000.
- Independent `validate.py` PASS (stage 1 + 2).

## Stage 1 (development only)

D1 → D2 with α = 0.05/14. 13 of 14 (item, language) pairs were informative.
I5 (mean token length) in Currier B separated no mechanism and was excluded.

## Stage 2 (development → holdout; α = 0.05/13)

Values are D = generated − real (mean of 5 replicates). `*` marks FAIL: the
paired folio-bootstrap CI excludes 0 **and** |D| exceeds the real
development-vs-holdout discrepancy C_ref. MI and JSD are in nats.

| item (A) | real | C_ref | G0 | G1_1 | G1_2 | G1_3 | G2 | G3 | G3S | G4 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 edge MI | .114 | −.016 | −.098* | −.098* | +.004 | +.007 | −.015 | −.091* | −.040 | −.099* |
| I2 y→qo | .077 | .000 | −.074* | −.072* | +.005 | .000 | −.012 | −.074* | −.020 | −.067* |
| I3 line start | .043 | +.008 | −.042* | +.009 | +.007 | +.008 | +.006 | −.042* | −.009 | −.042* |
| I4 line end | .039 | −.007 | −.038* | −.037* | −.039* | −.037* | −.038* | −.038* | −.022* | −.038* |
| I6 exact repeat | .085 | −.004 | −.031* | −.004 | −.021 | −.026* | −.025* | +.033* | +.034* | −.029* |
| I7 near repeat | .195 | +.008 | −.037* | +.019 | −.017 | −.028* | −.032* | +.116* | +.118* | −.044* |

| item (B) | real | C_ref | G0 | G1_1 | G1_2 | G1_3 | G2 | G3 | G3S | G4 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 edge MI | .182 | −.003 | −.177* | −.176* | +.004 | +.008 | −.010 | −.175* | −.092* | −.176* |
| I2 y→qo | .251 | +.006 | −.249* | −.253* | .000 | −.002 | −.004 | −.253* | −.091* | −.245* |
| I3 line start | .066 | +.004 | −.066* | +.004 | +.003 | +.004 | +.001 | −.066* | −.026* | −.066* |
| I4 line end | .036 | +.002 | −.036* | −.036* | −.036* | −.036* | −.036* | −.036* | −.016* | −.036* |
| I6 exact repeat | .102 | −.002 | −.044* | −.013 | −.033* | −.042* | −.037* | +.039* | +.037* | −.043* |
| I7 near repeat | .246 | +.003 | −.033* | −.022 | −.018 | −.029* | −.024* | +.123* | +.121* | −.035* |

Number of failed informative pairs (of 13):

- G0: 12
- G1_1: 6
- G1_2: 3
- G1_3: 6
- G2: 6
- G3: 12
- G3S: 9
- G4: 12

Pre-result predictions:

| prediction | outcome |
|---|---|
| G0 fails I1–I4 and I6 | ✔ |
| G1_k with k ≥ 2 passes I1/I2 and fails I4 | ✔ |
| G3 fails I3/I4 | ✔ |
| H011, G3S NOT_REJECTED | ✘ |
| H012, all G1_k REJECTED | ✔ |

On H012's repetition clause: G1_1 failed no repetition item, G1_2 failed only
B-I6, and G1_3 failed all four repetition pairs.

## Interpretation (within the claim ceiling)

1. **The line-end effect (I4) is the one item no entrant reproduces.**
   - Real text shows a clear line-final shift in the last-character
     distribution, in both Currier A and B.
   - The Markov and bigram entrants have no knowledge of where a line ends,
     because the layout simply cuts them off. They reproduce essentially none
     of it.
   - G3S, which has a separate new-word model for line-final position,
     recovers only about half (A: −.022 of .039; B: −.016 of .036). Its
     copies ignore position, which dilutes the effect.
   - So a mechanism needs to "know" that the line is ending to produce this
     effect. This agrees with voynich-testbench's report that line structure
     is not explained by the generators it tested.
2. **The edge effect (`y → qo`, edge MI) is local and shallow.**
   - A character chain of order ≥ 2 over the space-separated stream, or a
     token bigram, reproduces I1/I2 within the ceiling in both languages.
   - Bag-of-tokens, the P70 slot generator and context-free self-citation do
     not.
   - This supports, and sharpens, the existing "short-memory boundary/state
     layer" observation (H003): two characters of context across the space
     are enough at this power.
   - It does not say what the edge state *means*.
3. **Line-start (I3) is reproduced by any line-stream model with a line-start
   context.** It is not a discriminating feature at this power.
4. **The self-citation result is an implementation-level falsification, with
   a clear defect.**
   - G3 and G3S **overshoot** exact repetition (+.03 to +.04) and near
     repetition (+.12).
   - The frozen estimation rule takes p_exact and p_near directly from real
     text. The new-word model then adds chance matches on top of them, so the
     share of chance matches is counted twice.
   - A calibrated self-citation generator, for example one that matches
     total repeat rates on development folios, could behave very differently.
   - H011 is therefore falsified **for this minimal implementation only**.
     It says nothing against voynich-scribe's own calibrated generator. Tuning
     on this holdout is forbidden, so any recalibration needs a new
     preregistration.
5. **The P70 slot generator (G4) reproduces token-internal shape but no
   inter-token structure.** It behaves like the bag-of-tokens baseline on
   every informative item. This fits with E007: P70 describes token form
   (word-internal structure), not sequence.

Maximum claim:

> On held-out folios, none of the eight implemented shallow or self-citation
> mechanisms reproduces the scorecard. The line-final character shift is
> unexplained by all of them. The `y → qo` edge effect is reproduced by
> order-2 character context.

This is not evidence of meaning, and not evidence of meaninglessness. N and C
families were not tested (they are deferred to E008b).

## Limitations

- Lines containing any uncertain token were dropped, about 25 % of lines.
- Section was not conditioned; the ceilings were small.
- I5 in Currier B was uninformative.
- G3S is a minimal reimplementation, not the voynich-scribe rulebook.
- Entropy-based items carry residual bias, partly removed by the Miller–Madow
  correction.
