# E010 — external full-decode claim stress tests (FROZEN PLAN)

Status: **PLAN_FROZEN** (2026-12-14). This plan was written after a
read-only inspection of the pinned repositories (file lists, README, page
text) and before any claim's output was computed. None could be computed:
see REPORT.md.

## 1. Scope

Every `semantic_claim` entry in `external/repos.yml` at its recorded pin:

| entry | pin |
|---|---|
| Voynich-Deshuffling-Matrix | `36b747b` |
| manuscript-phoneme-decipher | `f50d92f` |
| voynichmanuscriptdecoded.github.io | `e374aeb` |

The current HEAD of each is recorded for information only.

## 2. Executability rule (decided per claim)

A claim is **EXECUTABLE** iff all three conditions hold at the pin:

- **E1** The repository itself contains a fixed mapping or algorithm, as code
  or as a data table, that turns a public transcription (EVA or similar)
  into output text. Prose descriptions, screenshots and output tables do not
  count.
- **E2** That mapping does not depend on unpinnable external resources, such
  as live spreadsheets, cloud folders or packages "available on request".
- **E3** A licence permits reading and reimplementing the mapping. A
  repository without a licence is read-only, and its mapping tables may not
  be copied.

Otherwise the claim is **NOT_EXECUTABLE**, and the failed condition is named.

Additional rules:

- A repository whose structure indicates a lure or automated activity
  padding is **EXCLUDED**. Signs include missing promised code, scheduled
  workflows that only create commits, and download buttons. Nothing from it
  is downloaded or run, and the indicators are recorded.
- A claim is never reconstructed from prose or memory.

The audit is mechanised in `audit.py`:

- It is given local read-only clones.
- It checks the pin, lists the tracked files and flags code, licence and
  workflow files.
- It extracts external hosts referenced in HTML.
- It writes `results.json`.

The per-claim judgement under E1–E3 is recorded in `results.json` together
with the evidence behind it.

## 3. Stress protocol for any future EXECUTABLE claim (fixed now)

For a frozen mapping f and the claim's own success metric M (for example
dictionary hit rate or "readability"), every step below is preregistered
before f is applied to any new text.

- **S1 Blind controls.** Apply f to each of:
  - E011 G5 output on the same layouts, with seeds fixed in the follow-up
    plan;
  - within-line token-shuffled VMS;
  - glyph-shuffled VMS that keeps the token lengths;
  - a meaningful-text control from E008b–d, poured into the same layouts.

  The claim passes S1 only if M on the real VMS exceeds every control. The
  comparison uses a folio bootstrap and must be significant at α = 0.05
  divided by the number of controls.
- **S2 Degrees of freedom.** Report the size of the mapping (table entries,
  free choices, output vocabulary) against the evidence it explains. A
  mapping with more free choices than the tokens it is claimed to explain
  fails.
- **S3 Unseen folios.** Apply f to folios the authors have not published
  readings for. The claimed property (language, topic, grammar) must be
  stated before the reveal.
- **S4 No gold glosses.** The authors' own translations are never used as
  ground truth.

## 4. Hypothesis

No new hypothesis is introduced. E010 is an executability audit. H010
(Deshuffling) is already UNTESTED_UPSTREAM_UNAVAILABLE.

## 5. Claim ceiling

At most: "Claim X is / is not executable at its pin, for reason R." Nothing
about the truth of any decode.
