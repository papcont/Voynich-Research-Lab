# E008 — generator falsification scorecard (FROZEN PLAN)

Status: **PLAN_FROZEN** (2026-12-13). Freeze rule: this file fixes every
scientific choice before any E008 target statistic is computed. **No E008 item
value, generator output or bootstrap has been computed.** The only quantities
inspected are the population sizes in §3, which are allowed nuisance facts.

Evidence class: `FROZEN_HOLDOUT` (folio split). Honesty note: the ZL3b text as
a whole has been explored before (E001–E007, including whole-corpus edge
statistics in E002). What is unseen is the **comparison of generators trained
on development folios with real text on these holdout folios**. That comparison
is what this plan protects.

## 1. Question and scope

Can specific meaningless or shallow-statistical **generation mechanisms**,
trained only on development folios, reproduce a frozen scorecard of structural
statistics on held-out folios? Each statistic is compared against the real
text, with the real development-vs-holdout discrepancy as the ceiling.

Scope narrowing (explicit): E008 compares mechanisms from family **G** (and
shallow Markov models) only. Families **N** and **C** are **DEFERRED to
E008b**. Planted natural-language or cipher controls need a natural-language
corpus whose license and provenance are fixed, and none is fixed yet. E008 can
therefore **reject** a mechanism as a sufficient explanation of the scorecard.
It **cannot** decide between N, C and G.

## 2. Hypotheses (new ledger entries)

| id | claim | pre-result prediction | falsified iff |
|---|---|---|---|
| **H011** | A minimal self-citation mechanism with rules of place (G3S, a reimplementation of the class described by voynich-scribe) is sufficient for the informative scorecard items in both Currier languages | G3S NOT_REJECTED | G3S REJECTED (fails ≥ 1 informative item in A or B) |
| **H012** | Character Markov chains of order ≤ 3 are insufficient | G1_1, G1_2, G1_3 all REJECTED, with repetition items I6/I7 among the failures | any G1_k NOT_REJECTED |

Further predictions, recorded descriptively and not as hypotheses:

- G0 fails I1–I4 and I6.
- G1_k with k ≥ 2 passes the edge items I1/I2 but fails I4.
- G3 without place rules fails I3/I4.

## 3. Data, population, split

- Source: `data/raw/ZL3b-n.txt`, git blob `2a4533ab9bdfa85db9bad602d590978953055df1`.
- Lines: running-text loci (`loci.is_running_text`), folio Currier `$L ∈ {A, B}`
  (unclassified excluded), and **every token of the line strict**
  (`tokenize_surface`, `uncertain == False`; lines containing any uncertain
  token are dropped as whole lines), with ≥ 1 token. EVA characters are glyph
  codes, not sounds.
- Split: `f8(folio) = int(sha256(("E008:" + folio.lower()).encode()).hexdigest(), 16) % 5`.
  DEVELOPMENT = {0, 1, 2}, HOLDOUT = {3, 4}. This is domain-separated from E006
  (no prefix) and E007 (`E007:`).
- Power halves inside DEVELOPMENT:
  `p8(folio) = int(sha256(("E008-POWER:" + folio.lower()).encode()).hexdigest(), 16) % 2`,
  D1 = {0}, D2 = {1}.
- Order: folios in Python `sorted()` order of the folio-id string; lines in file
  order within a folio.
- Population (inspected, nuisance only):

| lang | arm | folios | lines | tokens | dropped lines |
|---|---|---|---|---|---|
| A | D1 | 34 | 349 | 2375 | 138 |
| A | D2 | 38 | 361 | 2449 | 132 |
| A | HOLDOUT | 41 | 421 | 2985 | 156 |
| B | D1 | 24 | 572 | 5231 | 135 |
| B | D2 | 21 | 571 | 5327 | 165 |
| B | HOLDOUT | 37 | 766 | 7197 | 214 |

Everything is done **separately per Currier language**. Each generator is
trained on one language's training folios and generates that language's
evaluation folios.

## 4. Layout

The evaluation layout is the real sequence of folios → lines → token count per
line. Every generator fills **exactly** this layout: same folios, same lines,
same number of tokens per line. It never sees the real evaluation tokens. Line
position (initial, final, internal) and the line window used by I6/I7 are
defined by the layout, so real and generated text are scored identically.

## 5. Entrants (all parameters estimated from the training folios by fixed rules; no manual tuning)

The unit is the EVA character. All sampling uses numpy `default_rng(seed)`,
and count tables are iterated in sorted key order.

- **G0 — bag of tokens.** Each token is drawn i.i.d. from the training token
  unigram distribution.
- **G1_k, k ∈ {1, 2, 3} — character Markov over the line stream.** Training
  string per line: `"^"*k + tok1 + "." + tok2 + "." + … + tokn + "."`. The model
  is the MLE `P(next | previous k symbols)`. Backoff: if the length-k context is
  unseen, use length k−1, and so on down to the unigram. Generation: start from
  `"^"*k` and sample symbols. `"."` closes a token. If `"."` is drawn while the
  current token is empty, redraw from the same distribution with `"."` removed
  and renormalized. The line stops after the layout's n-th token is closed.
- **G2 — token bigram within line.** `P(t_i | t_{i-1})` with `t_0 = "^"` (line
  start), MLE. If the previous token was never a context in training, sample
  from the unigram.
- **G3 — self-citation (copy-and-mutate), no place rules.**
  - Window for token i = the tokens already generated in the same line, plus
    all tokens of the previous line of the same folio (the previous line in the
    layout), in reading order.
  - Estimation on the training text, using the same window definition on real
    lines: `p_exact` = share of tokens with a non-empty window whose type
    occurs in the window. `p_near` = share whose type does not occur but is at
    Levenshtein distance 1 from some window token.
  - Edit statistics come from each near token paired with the **first** window
    token at distance 1: operation frequencies (substitute / insert / delete),
    the substitution table `P(new | old)` over characters, and the inserted
    character distribution.
  - Generation, if the window is non-empty: with probability `p_exact` copy a
    window token chosen uniformly. Otherwise, with probability `p_near`, copy
    a uniformly chosen window token and apply one edit.
    - The edit operation is drawn by frequency, and the position uniformly.
    - A substitution draws from `P(new | old)`. If `old` was never seen, it
      draws from the pooled substitution targets.
    - Deletions are not applied to length-1 tokens; the edit becomes a
      substitution instead.
  - Otherwise (and always when the window is empty) a **new word** is written:
    a within-token character model of order 2, with context = the previous two
    characters padded by `"<"`, an end symbol `">"`, MLE with backoff 2→1→0.
- **G3S — self-citation with rules of place (skribe-class, minimal).** As G3,
  plus:
  - (a) `p_exact`, `p_near` and the new-word model are estimated **separately
    per position class** (line-initial, line-final, internal; a 1-token line
    counts as initial). A class context seen fewer than 5 times backs off to
    the pooled model.
  - (b) **Boundary rule:** the first character of a new word (not line-initial)
    is drawn from `P(first char | last char of previous token)`, estimated on
    training within-line adjacent pairs. The rest of the word continues with
    the order-2 model.
  - This is a **minimal reimplementation of the mechanism class described** in
    voynich-scribe's README. It is **not** the author's 88-measure rulebook, and
    the author's outputs or code are not used.
- **G4 — P70 slot generator.** Tokens are drawn i.i.d. as P ~ P(P),
  G ~ P(G | P), C ~ P(C | P, G), S ~ P(S | P, G, C), with MLE from
  `voynichlab.p70.parse_p70` slots of the training tokens.

Generation seeds: `20261214 + s` for s = 0..4 (5 replicates), shared by all
entrants. The seed is the same across languages and arms, and each run makes
a fresh `default_rng` per (entrant, language, arm, s).

Degrees of freedom: the count tables listed above. The only scalar parameters
are p_exact and p_near (G3: 2; G3S: 6). The backoff threshold (5) and the
window definition are fixed here. The tuning budget is zero.

## 6. Scorecard items (scalar statistics; computed identically on real and generated text)

"Adjacent pair" means two consecutive tokens in the same line. Entropy-based
items use **Miller–Madow corrected** plug-in entropies: `H_MM = H_plugin +
(K−1)/(2N)`, with K = number of non-zero cells.

| item | definition |
|---|---|
| **I1 EDGE_MI** | MI_MM(final char of t_i ; initial class of t_{i+1}) over adjacent pairs; initial class = `"qo"` if the token starts with `qo`, else its first char. MI = H(X) + H(Y) − H(X, Y), each term MM-corrected. |
| **I2 EDGE_Y_QO** | P(t_{i+1} starts with `qo` \| t_i ends with `y`) − P(t_{i+1} starts with `qo` \| t_i does not end with `y`), over adjacent pairs. |
| **I3 LINE_START_JSD** | JSD_MM between the first-char distribution of line-initial tokens and that of all other tokens: H(mixture) − Σ w·H(part), with weights = token shares and MM-corrected entropies. |
| **I4 LINE_END_JSD** | The same for the last char of line-final tokens vs. all other tokens. |
| **I5 LEN_MEAN** | Mean token length in characters. |
| **I6 EXACT_REPEAT** | Among tokens with a non-empty window (§5 G3 definition), the share whose type occurs in the window. |
| **I7 NEAR_REPEAT** | Among the same tokens, the share with no exact match but some window token at Levenshtein distance 1. |

## 7. Comparison statistic, ceiling and uncertainty

For entrant e, item k, language L and evaluation arm X with real counterpart R:

- `D_e = mean over the 5 replicates of stat(gen_e,s on X) − stat(real X)`.
- Folio bootstrap with dependency unit = folio: B = 2000 resamples of X's
  folios with replacement, seed `20261219`. The same folio multiset is applied
  to the real text and to every replicate (paired). Statistics are recomputed
  from per-folio sufficient counts. Window items use per-folio counts; pair and
  position items use per-folio count tables.
- `CI_e` = percentile interval at level `1 − α`, with α defined in §8.
- Ceiling: `C_ref = stat(real training text) − stat(real X)`, as a point
  estimate. It is the discrepancy that real text from other folios of the same
  language already shows.

An entrant **FAILS** item k in language L iff `CI_e` excludes 0 **and**
`|D_e| > |C_ref|`.

Undefined values: if a statistic has a zero denominator, the following rules
apply.

- On a generated replicate's point estimate, the entrant **FAILS** that item
  in that language, because it does not produce the conditioning event.
- In a bootstrap resample, the resample is discarded for that item and the
  number discarded is reported. If more than 5 % are discarded, the item is
  marked `UNSTABLE`, which counts as not informative in Stage 1 and as
  descriptive only in Stage 2.
- On the real evaluation text, the item is uninformative for that language.

## 8. Two-stage decision (frozen)

**Stage 1 — informativeness (DEVELOPMENT only, computed before the holdout is
touched).** Train on D1, evaluate on D2, per language. α₁ = 0.05 / 14
(7 items × 2 languages). Item k is **INFORMATIVE in language L** iff at least
one entrant FAILS it in Stage 1. Uninformative items are reported descriptively
and excluded from the holdout verdicts. The list of informative items is
written to `stage1.json` and committed **before** Stage 2 runs.

**Stage 2 — holdout.** Train on all DEVELOPMENT folios (D1 ∪ D2), evaluate on
HOLDOUT, per language. α₂ = 0.05 / (number of informative (item, language)
pairs from Stage 1).

- An entrant is **REJECTED** iff it FAILS ≥ 1 informative (item, language)
  pair. Otherwise it is **NOT_REJECTED**.
- The number of reproduced informative pairs is reported for each entrant.
- H011 and H012 are judged by §2 from these verdicts.
- If Stage 1 yields **zero** informative pairs, E008 ends
  `INCONCLUSIVE_UNDERPOWERED` without running Stage 2.

Experiment outcome label:

- `DISCRIMINATING` if at least one entrant is REJECTED and at least one is
  NOT_REJECTED.
- `ALL_REJECTED` if every entrant is REJECTED.
- `NONE_REJECTED` if no entrant is REJECTED.
- `INCONCLUSIVE_UNDERPOWERED` as above.

## 9. Confounds

- Currier A/B: stratified (separate models and verdicts).
- Section: not conditioned. The ceiling `C_ref` absorbs the composition shift
  between training and evaluation folios. Section effects are a stated
  limitation.
- LFD hand: not modelled; descriptive only.
- Line position: explicit items I3/I4 and the G3S place rules.
- Uncertain EVA: whole lines dropped.
- Labels vs running text: running text only.
- Token length: item I5.

## 10. Claim ceiling

At most: *"Mechanism X (as implemented here), trained on development folios,
does / does not reproduce the informative held-out scorecard items within the
real-text ceiling at this power."*

- NOT_REJECTED does **not** show the text is meaningless, and does not show
  that the manuscript was produced this way.
- REJECTED applies to **this implementation**, not to the whole family.
- Nothing here concerns language identity or decipherment.
- voynich-scribe's own claims remain theirs, and are neither confirmed nor
  refuted beyond this minimal reimplementation.

## 11. Implementation contract

- `run.py --stage 1` writes `stage1.json`. `run.py --stage 2` refuses to run
  unless `stage1.json` exists and is committed in git.
- `validate.py` independently recomputes the real-text item values for the
  holdout and Stage 1 arms, checks the population, the split, α, and the
  decision arithmetic from the reported numbers.
- If implementation forces a scientific change, write a pre-reveal amendment;
  never change this plan after Stage 1 output exists.
