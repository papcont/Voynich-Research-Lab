# E010 — external full-decode claim stress tests: REPORT

**Result: `NOT_EXECUTABLE`.** None of the three pinned semantic-claim
repositories offers a fixed, pinned and licensed mapping that could be
stress-tested.

- Plan: `PLAN.md`, with the executability rule E1–E3 and the future stress
  protocol S1–S4.
- Audit: `audit.py` → `results.json`. Validator: `E010 VALIDATION PASS`.
- Clones were read only. Nothing from them was executed, and no linked
  resource was fetched.

## 1. Per claim

| claim | pin | verdict | reasons |
|---|---|---|---|
| Voynich-Deshuffling-Matrix | `36b747b` | NOT_EXECUTABLE | upstream unavailable since E009; no vendored copy |
| manuscript-phoneme-decipher | `f50d92f` | **EXCLUDED (suspected lure)** | see below |
| voynichmanuscriptdecoded.github.io | `e374aeb` | NOT_EXECUTABLE | E1, E2 and E3 all fail; see below |

**manuscript-phoneme-decipher**

- At the pin there are only `README.md`, `index.html`, two SVGs and two
  randomly named `.github` files.
- One of those files is a workflow scheduled hourly. It writes a timestamp
  file through the GitHub API and commits it with a random message such as
  "convert trace #8595". Over 1,300 commits came from this.
- The README promises an "inference engine", a "4,591-entry lexicon" and a
  "validation suite". None of them exists in the repository.
- Repeated "Download" buttons point to a Pages site.
- This is the pattern of a lure repository, not of research. The download
  links were deliberately **not** followed.

**voynichmanuscriptdecoded.github.io**

- The repository contains static pages and folio photographs only.
- The "Glyph Key" and all data are embedded Google Sheets and a Google Drive
  folder. These are external, mutable and cannot be pinned.
- The newer HEAD adds third-party report PDFs. They state that "the full
  computational packages are available on request".
- There is no licence file.
- The claim cannot be reproduced at a pin. Reconstructing it from
  screenshots or sheets would break provenance (CLAUDE.md rules 10–12).

## 2. Consequences

- No external decode is accepted or rejected. None was testable.
- The stress protocol S1–S4 in PLAN.md is frozen for any future claim that
  publishes an executable, pinned and licensed mapping. S1 includes running
  the mapping on E011 G5 output and on the E008b–d meaningful-text controls
  as blind inputs.
- `external/repos.yml` now records the lure indicators, so that nobody
  downloads from that repository.
