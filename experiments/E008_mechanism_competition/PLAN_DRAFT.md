# E008 — common-scorecard mechanism tournament (DRAFT, not frozen)

Status: **READY_TO_FREEZE_PLAN**. This is a draft. No E008 metric has been
computed. Every item here may be changed during the freeze audit, but not
after it.

## Question

On one held-out scorecard with explicit complexity and tuning cost, which
mechanism families reproduce the measurable structure of the VMS text, and
which fail? The families are N (natural or technical language), C (cipher),
G (meaningless generator) and M (mixed).

## Candidate entrants (to be fixed at freeze)

- G1: character Markov surrogates of order 1, 2 and 3, trained on development
  folios. Report the order, because voynich-testbench shows that the null
  order decides detection.
- G2: a copy-and-mutate generator, **reimplemented from the published
  description** of voynich-scribe (MIT). This means local copying with a
  one-glyph change, two-glyph-memory new words and positional rules. The
  author's outputs and battery are not gold.
- G3: a P70-slot generator that samples slots from development counts. It
  links to E007.
- N/C: planted controls (natural-language text, and homophonic or verbose
  ciphers of the same text), used only to measure the power of each scorecard
  item.

## Candidate scorecard (to be fixed at freeze)

Prequential/held-out token bits (E007 machinery), line-position effects (start
and end forms), the edge state `y -> qo` (H003), the attachment pairs (H007),
repetition at distance, type-token growth, and Currier A/B split statistics.
Each item needs its planted-signal power stated before the reveal.

## Must decide at freeze

- A fresh folio split, domain-separated from E006 and E007 (for example the
  prefix "E008:").
- Tuning budget per entrant, counted as degrees of freedom.
- The decision rule, for example "family X is falsified on item k iff it
  falls outside the real-text odd/even ceiling interval on holdout".
- Dependency unit = folio. Confounds: Currier, hand, section, line position.
- The claim ceiling: reproducing statistics does not prove absence of meaning.

## Known tensions to target

voynich-testbench reports that no generator reproduces the held-out
line-position effects. voynich-scribe claims that it reproduces line start and
end forms. A good E008 item should discriminate between these two claims.
