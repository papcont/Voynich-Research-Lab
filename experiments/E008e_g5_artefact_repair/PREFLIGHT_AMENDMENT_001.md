# E008e — Preflight amendment 001 (before any repaired generator was fitted)

Date: 2026-12-14. This amendment was written while implementing the plan,
before any E008e fit, generation or item computation on any text.

## 1. Leave-one-folio-out scoring of the λ grid (resolves PLAN §1 R1)

When TRAIN folio h is held out, the table P_λ(f | l) is built from the
remaining TRAIN folios. Each pair (l, f) of folio h is then scored as follows:

- **Unseen previous glyph.** If l has no boundary pair in the remaining
  folios, the generator would draw no boundary glyph. The pair's score would
  be the same for every λ, so it is **excluded** from the score.
- **First glyph outside the marginal.** If f has zero marginal mass in the
  remaining folios, its probability is 0 for every λ. Counting it would make
  every total −∞, so it is also **excluded**.
- **All other pairs** add log P_λ(f | l) to the total.
  - At λ = 0, a pair with n(l, f) = 0 scores −∞.

Selection then follows the plan: the largest total wins, and ties go to the
smaller λ. The numbers of excluded pairs are reported for each cell and
layout.

## 2. Representation (no scientific change)

- At λ = 0 the shrunk table equals the original plug-in table: zero-weight
  keys are never sampled.
- The selftest checks that, with λ forced to 0 and R2 off, the generator
  reproduces E011 G5 exactly.
