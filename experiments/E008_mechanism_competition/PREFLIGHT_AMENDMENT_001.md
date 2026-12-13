# E008 — Preflight Amendment 001 (implementation clarifications, pre-Stage-1)

- Authored: 2026-12-13, after the plan freeze `b061499` and **before any E008
  statistic** (Stage 1 or Stage 2) was computed.
- None of these points changes an entrant, an item, a seed value, an α or the
  decision rule. They fix details the plan leaves open, in the reading closest
  to its wording.

1. **Entropy unit.** All entropies use natural logs (nats). The plan's
   Miller–Madow term `(K−1)/(2N)` is then the standard correction exactly. MI
   and JSD are therefore reported in nats.
2. **RNG streams.** A generation replicate s uses a fresh
   `numpy.random.default_rng(20261214 + s)` for each (entrant, language, arm),
   as frozen. The bootstrap uses a fresh `default_rng(20261219)` for each
   (stage, language). Each draws a B × F matrix of folio indices, and the same
   matrix is applied to the real text and to all entrants and replicates
   (paired).
3. **Percentile CI.** `numpy.percentile` (linear interpolation) at `100·α/2`
   and `100·(1−α/2)`, over the non-discarded resamples.
4. **Edit derivation (G3/G3S).**
   - Equal length: a substitution at the first differing index, giving
     (old, new).
   - Target longer by 1: an insertion of `target[i]`, where i is the first
     index at which the strings differ (or the end).
   - Target shorter by 1: a deletion.
   - Edit statistics are pooled over position classes for G3S; the plan
     specifies class-specific values only for p_exact, p_near and the new-word
     model.
5. **Class backoff (G3S).**
   - For p_exact/p_near: if fewer than 5 training tokens of a class have a
     non-empty window, the pooled values are used.
   - For the new-word model, at each order m (2, then 1, then 0): use the class
     distribution for that context if the class has seen the context ≥ 5
     times. Otherwise use the pooled distribution if it has seen the context at
     all. Otherwise move to order m−1.
6. **Boundary rule (G3S).** If the previous token's last character never
   occurred as a context in training, the first character comes from the
   class new-word model at context `"<<"`. After the first character c, the
   word continues from context `"<" + c`.
7. **G1 redraw.** If `"."` is drawn while the current token is empty, the next
   draw uses the highest-order seen context whose distribution has non-`"."`
   mass, with `"."` removed and the rest renormalized.
8. **Window order for "first window token at distance 1".** Reading order:
   previous-line tokens first, then the tokens already in the current line.
9. **Stage-2 git guard.** `stage1.json` must be tracked and unmodified
   relative to HEAD (`git ls-files --error-unmatch` and
   `git diff --quiet HEAD --`).
10. **p_near is conditional.** The plan generates "otherwise, with probability
    p_near". To make the generated near-copy rate equal to the training share,
    `p_near = n_near / (n_window − n_exact)`, i.e. the share among windowed
    tokens that are not exact copies. The unconditional shares
    (`n_exact / n_window`, `n_near / n_window`) are recorded in the `fits`
    output.
11. **UNSTABLE is per entrant.** Discarded resamples are counted for each
    (entrant, item, language).
    - Stage 1: an item with any UNSTABLE entrant is not informative.
    - Stage 2: an UNSTABLE entrant-item is descriptive and never counts as a
      failure for that entrant.
    - A generated point estimate that is undefined is always a FAIL (plan §7).
