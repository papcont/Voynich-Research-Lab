# E011 — Preflight Amendment 001 (implementation notes, pre-reveal)

Authored 2026-12-13 after the plan freeze `cecc06e`, before any E011
computation. Only the synthetic selftest has run.

1. **Closure RNG.** The closure draws from the same `default_rng` stream as
   the entrant's base generation, continuing after the base output is
   complete. Results are deterministic per seed.
2. **Calibration measures the entrant's actual output.** G5's per-class
   generated shares are measured on the post-closure output, which is what is
   scored. Windows *during* generation use pre-closure tokens (plan §4).
3. **Rate parametrisation.** G5 passes `(e_c, q_c / (1 − e_c))` to E008's
   unchanged `G3.generate`, which takes the conditional near-copy probability.
   This realises the plan's unconditional `(e_c, q_c)` exactly.
4. **Class backoff for targets and measurements.** A class with fewer than 5
   windowed tokens uses the pooled share, for both the target and the measured
   value.
