# E009 — REPORT: not executable (upstream unavailable)

**Outcome: UPSTREAM_UNAVAILABLE. H010 remains UNTESTED.** No plan was frozen
and nothing was computed.

Checked on 2026-12-13:

- The pinned repository `Halkosuoja/Voynich-Deshuffling-Matrix` @ `36b747b`
  (see `external/repos.yml`) is no longer publicly reachable.
  - `git ls-remote` demands authentication, which is GitHub's answer for a
    deleted or private repository.
  - GitHub repository search lists the author's other repositories
    (`Voynich-Manuscript-Functional-Syntax-Framework`,
    `Voynich-Manuscript-Structure-Analysis-An-Ideographic-Concept-Symbol-Hypothesis`)
    but not this one.
  - Code search for "Deshuffling Matrix" / "deshuffling" returns 0 hits.
- No local copy was ever vendored (`.external/` is absent), consistent with the
  policy of not vendoring by default.

Why we stop instead of reconstructing:

- The test requires an independent implementation of the **published,
  pinned** rules.
- Reconstructing them from memory or secondary descriptions would break
  provenance, which is a stop condition in `CLAUDE.md`.
- Substituting a different repository by the same author would test a
  different claim.

What reopens E009:

- The upstream becomes available again at the pin, or an archived copy with a
  verifiable hash (matching commit `36b747b…`) is supplied.
- Or a human designates a successor specification, which would be a new pin
  and a new plan.
