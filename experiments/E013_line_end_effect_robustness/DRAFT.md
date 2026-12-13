# E013 draft (NOT frozen): robustness of the VMS vs manuscript line-end contrast

Status: DRAFT. Nothing here is computed yet.

E012 showed EVAL I4 = 0.0077 in two CREMMA corpora against 0.032 / 0.038 in
the VMS (E011). All of these values are already seen. This is therefore a
**robustness check** of the E012 FALSIFIED reading, not a holdout. Its
evidence class is at most FROZEN_ROBUSTNESS, and it is exploratory with
respect to the I4 values.

## Concerns to address

1. **Inventory size.** JSD in nats grows with the number of glyph types.
   The VMS has about 20–25 frequent glyphs; the controls have 67–88 types.
2. **Position confound.** Is "line-final" special, or is any late position
   in the line? A contrast to consider is last-token vs penultimate-token
   last-glyph distribution.
3. **Page heterogeneity.** A within-page permutation null: shuffle token
   order within each line, recompute I4, and compare against the observed
   value.

## Candidate frozen measures

The plan must fix one primary measure per concern before any number is
computed:

- `I4n = I4 / H(last glyph)`, with Miller–Madow H on the same EVAL pages;
- the I4 excess over a within-line shuffle null (1000 shuffles, seeded);
- the I4 shift on a glyph inventory collapsed to the 20 most frequent last
  glyphs, with the rest pooled.

The decision rule must be fixed before running: the E012 contrast **survives**
iff every primary measure keeps the VMS (both A and B) above the upper CI
bound of both manuscript corpora.

## Optional extension (human decision)

A non-Latin-script line-preserving corpus, such as an HTR-United Hebrew or
Arabic set. This needs licence verification before any data is copied.
