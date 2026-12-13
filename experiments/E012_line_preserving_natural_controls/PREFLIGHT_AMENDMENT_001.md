# E012 preflight amendment 001: unique page identifiers

Status: written **before** any target metric was computed. The first run
attempt (after the pre-reveal code commit 513b99f) stopped at corpus loading
on an assertion, before any sample, split or item was computed.

## Problem

PLAN §1 defines the page id as the file stem without `.chocomufin`. In
CREMMA-Medieval-LAT, 6 stems (for example `41r`) occur in more than one
manuscript directory, so the stem does not identify a page. The run asserts
uniqueness and stopped.

## Amendment

The page id is the file path **relative to the dataset root**
(`data/raw/htr/<dataset>/`), POSIX separators, with the suffix
`.chocomufin.xml` removed. Example: `data/SBB_PK_Hdschr25/SBB_PK_Hdschr25_062r`.

- The rule applies to both corpora, so it stays uniform; FRO has no
  collisions, but its hashes change too.
- Hash ordering (`E012:` + corpus + `:` + page_id) and the split
  (`E012-SPLIT:` + page_id) are otherwise unchanged.
- The original (non-ChocoMufin) files used for the descriptive sensitivity
  are matched by the same relative path with `.xml` removed.
- The inventory counts in PLAN §1 (pages, lines, tokens) were descriptive
  and pre-freeze; the counts actually used are reported in `results.json`.

No other scientific choice changes.
