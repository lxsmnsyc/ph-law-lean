---
id: nirc-merge
title: Fill partial NIRC amendments into full section text
status: done
spent: 615000
priority: should
type: feature
story: nirc-history
milestone: tax
size: L
risk: medium
added: 2026-12-12
owns:
  - data/nirc/printed/**
  - data/nirc/edits/**
  - data/nirc/sources/**
  - tools/merge_nirc.py
  - tests/test_nirc_merge.py
  - tests/test_nirc_edits_a.py
  - tests/test_nirc_edits_b.py
  - tests/test_nirc_edits_c.py
depends_on:
  - on: nirc-edits-a
    kind: hard
    why: merges the extracted edits
  - on: nirc-edits-b
    kind: hard
    why: merges the extracted edits
  - on: nirc-edits-c
    kind: hard
    why: merges the extracted edits
---

# Fill partial NIRC amendments into full section text

## Goal

Many NIRC amending laws print only the changed part of a section, with "x x x" for the rest. The three era nodes stored those sections as printed, with `"partial": true`. This node turns every edit into full section text, so `tools/replay.py nirc` can run unchanged (contracts `edit-format` v2.2, `instrument-layout` v3).

1. Move every era file `data/nirc/edits/<a|b|c>/<law>.json` to `data/nirc/printed/<a|b|c>/<law>.json`, unchanged (`git mv`). Update the three era tests to read from there.
2. Write `tools/merge_nirc.py`. It walks the laws in date order from the base text (`data/nirc/versions/1998-01-01.json` or the base the pipeline reads), keeps the running text of each section, and writes `data/nirc/edits/<law>.json` with full text for every edit. A full edit passes through. A partial edit fills each `x x x` with the running text it stands for: match printed paragraphs to running paragraphs by their labels (`(A)`, `(1)`, `(a)`) and opening words, replace the matched ones, keep the rest. A `note` repeal of a paragraph removes that paragraph.
3. Where the matching is ambiguous, the tool stops with the section and law, and the decision goes into `data/nirc/printed/merge.json` (one entry per law and section, saying which running paragraphs each `x x x` keeps). Never guess silently.
4. `tools/merge_nirc.py --check` regenerates every file in `data/nirc/edits/` and fails on any difference.

## Context

- Era outcomes: `nodes/nirc-edits-a/outcome.md`, `nodes/nirc-edits-b/outcome.md`, `nodes/nirc-edits-c/outcome.md` (partial counts, open items).
- Survey: `nodes/nirc-survey/outcome.md` (laws, dates, renumbering of RA 9243 Secs. 174 to 180).
- Base text and ids: `nodes/nirc-base/outcome.md`.
- The replay apply logic: `tools/replay.py`. Reuse it by import if it fits; write no second replay.

## Acceptance

- [ ] No file under `data/nirc/edits/` has a `partial` edit or an `x x x` line.
- [ ] Every non-`x x x` line of every printed edit occurs in the full text of the matching merged edit, in the same order.
- [ ] Every merged section that was partial keeps the running paragraphs the `x x x` stood for, and only those: a test checks each against the previous text.
- [ ] `tools/merge_nirc.py --check` passes. `tests/test_nirc_merge.py` covers the three acceptance items above and fails when one merged file is edited by hand.
- [ ] The merged edits apply in order with `tools/replay.py`'s apply logic, with no missing or doubled section (do not commit `data/nirc/versions/`).
- [ ] Every second copy the era nodes saved under `data/nirc/edits/<a|b|c>/sources/` (RA 11256's E-Library page among them) moves to `data/nirc/sources/` with its line in `SHA256SUMS`; corrections and tests point there.
- [ ] Laws that print fewer paragraphs without "x x x" (RA 9337 Secs. 111 and 117) are checked against the law's wording ("is hereby amended to read as follows" means full text). The outcome says which way each went and why.

## Notes for the worker

- Work on the story branch: `git reset --hard feat/nirc-history`, branch `feat/nirc-merge`.
- RA 12253 Sec. 151-A(A) may lack a paragraph (2) on the saved page. Use what `nirc-edits-c` found; invent no text.
- Keep the law's own typos as printed (for example RA 11467 Sec. 141 "Fifty-two pesos (P59.00)"). List them in the outcome as leads for `nirc-findings`.
- Do not run `tools/replay.py nirc` or `tools/gen_lean.py nirc` to write files, and do not commit `data/nirc/versions/` or `PhLaw/Nirc*`. `nirc-replay` does that. `tests/test_instrument.py` fails for nirc until then.
- Do not change `PhLaw/Kernel/` or the `edit-format` keys.
