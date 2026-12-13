# E012 report — line-preserving natural-language controls

Status: **COMPLETE**. Validator: PASS. Evidence class: FROZEN_CONTROL.

Provenance:
- plan frozen at `2c9f0ff`;
- pre-reveal code at `513b99f`;
- preflight amendment 001 (unique page ids) at `a997813`, written after a
  crash at corpus loading and before any sample, split or item was computed;
- run on 2026-12-13 UTC.

Raw numbers are in `results.json`. This report interprets them.

## Outcome

| hypothesis | result | prediction |
|---|---|---|
| H019 VMS-scale **line-end** shift (I4 ≥ 0.0161, CI excludes 0) in both corpora | **FALSIFIED** | SUPPORTED (p≈0.5), wrong |
| H020 VMS-scale **line-start** shift (I3 ≥ 0.0253) in both corpora | **MIXED** (FRO yes, LAT no) | SUPPORTED (p≈0.45) |
| H021 line-agnostic G1_2 fails I4 in both corpora | **MIXED** (LAT yes, FRO no) | SUPPORTED (p≈0.55) |
| H022 G5 rejected (SPECIFIC) in both corpora | **SUPPORTED** | SUPPORTED (p≈0.7), correct |

## Samples

| corpus | pages total | pages sampled | tokens | TRAIN / EVAL pages | EVAL tokens / lines | glyph types |
|---|---|---|---|---|---|---|
| LAT (CREMMA-Medieval-LAT, ChocoMufin) | 120 | 57 | 26,476 | 19 / 38 | 16,330 / 1,821 | 88 |
| FRO (cremma-medieval, ChocoMufin) | 279 | 53 | 25,714 | 18 / 35 | 16,963 / 2,551 | 67 |

## Line effects (EVAL, nats; CI is the page bootstrap at level 1 − 0.05/4)

| | LAT | FRO | VMS A / B (E011) |
|---|---|---|---|
| I4 line-end JSD | 0.0077 [0.0057, 0.0172] | 0.0077 [0.0060, 0.0190] | **0.0322 / 0.0379** |
| I3 line-start JSD | 0.0178 [0.0090, 0.0489] | 0.0415 [0.0158, 0.0921] | 0.0505 / 0.0699 |

Descriptive checks:
- Full corpus, all pages:
  - LAT: I4 0.0068, I3 0.0281;
  - FRO: I4 0.0096, I3 0.0471.
- Original (non-ChocoMufin) transcriptions, same EVAL pages:
  - LAT: I4 0.0081, I3 0.0179;
  - FRO: I4 0.0106, I3 0.0417.
  - Normalisation does not drive the result.
- Lines with a raw final hyphen: 1.3 % (LAT), 0 % (FRO).
- Last-glyph entropy, line-final vs non-final:
  - LAT: 2.985 vs 3.045;
  - FRO: 2.401 vs 2.408.
  - The line-final position is barely more constrained than any other word end.

Both natural corpora show a line-end shift that is statistically non-zero but
about **4–5× smaller** than the VMS. Both VMS values lie above the upper CI
bound in both corpora.

The line-start shift is closer to the VMS. In FRO it reaches VMS scale.
Tokenisation keeps case, so line-initial capitals and decorated initials can
contribute to this. That was not separated here.

## Scorecard (α = 0.05/6 per corpus; failed items)

| entrant | LAT | FRO |
|---|---|---|
| G0_bag | I3, I4, I6 | I1, I3, I6 |
| G1_2 | I1, **I4**, I6, I7 | I1, I6 |
| G1_2E | I1, I6, I7 | I1, I6 |
| G5 | I1, I5, I7 | I1, **I4**, I7 |
| label | **SPECIFIC** | **SPECIFIC** |

- **H021 MIXED.**
  - In LAT, G1_2 fails I4: D = −0.0063, and C_ref is only −0.0014.
  - In FRO, D is −0.0046, but C_ref = 0.0177 is large. The FRO TRAIN pages
    have I4 = 0.0254 against EVAL 0.0077. That is between-manuscript
    heterogeneity, which the TRAIN–EVAL reference absorbs.
- **H022 SUPPORTED.**
  - G5 is again rejected through the edge-MI overshoot (I1) and near-repeat
    excess (I7). This is the same pattern as in E008b–E008d.
  - In FRO, G5 also *overshoots* I4 (+0.0186). The closure fitted on the
    high-I4 TRAIN pages imports a line-end effect that EVAL lacks.
  - Calibration of G5 in LAT did not converge for line-final q: the residual
    is −0.218. The fit is imperfect.
  - E008e showed that the G5 specificity contrast is implementation-fragile,
    and that still applies.

## Interpretation (within the claim ceiling)

1. The strongest remaining VMS feature, the line-end glyph shift, is **not
   reproduced at VMS scale** by two medieval manuscript corpora with real
   line breaks and graphemic transcription. These include abbreviation marks
   as separate combining glyphs.
   - Latin is about 4× smaller and Old French about 4–5× smaller.
   - "Line breaks alone produce such effects in manuscripts" is therefore not
     supported for these corpora.
2. This does **not** show that the VMS is meaningless.
   - Natural explanations of the line-end effect remain open: line-final
     scribal conventions specific to one scribe or tradition, or a script
     whose glyph inventory and segmentation differ from these Latin-alphabet
     corpora.
   - JSD in nats is not normalised for inventory size: VMS ~20–25 frequent
     glyphs vs 67–88 types here.
   - What the result does show: the VMS line-end effect is **unusual relative
     to these manuscripts**, which is the plan's FALSIFIED reading.
3. The line-start shift is *not* unusual. FRO reaches it, probably partly
   through capitalisation.
4. A line-agnostic chain does not fail I4 reliably on natural text, and
   heterogeneity across manuscripts can hide the effect. A G1_2 failure on I4
   therefore separates the VMS from these controls only partly.

## Limitations

- Only two corpora are used, both Latin-alphabet and western, with scribes and
  genres mixed and not controlled.
- The page sample is about 26 k tokens per corpus, and the EVAL arm has about
  35–38 pages.
- Case was kept, as frozen.
- The unit of hyphen detection is the raw string. CREMMA guidelines may
  encode line-break hyphenation in ways that are not seen here.
- Only I3 and I4 were tested for scale. No other VMS feature was compared to
  these corpora.
