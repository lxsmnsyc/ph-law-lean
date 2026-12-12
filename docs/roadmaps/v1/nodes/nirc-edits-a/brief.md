---
id: nirc-edits-a
title: Extract NIRC edits, 2003 to 2016
status: done
spent: 227000  # review and fix rounds; worker usage not recorded
priority: should
type: feature
story: nirc-history
milestone: tax
size: M
risk: medium
added: 2026-12-12
owns:
  - data/nirc/edits/a/**
  - tools/extract_nirc_a.py
  - tests/test_nirc_edits_a.py
depends_on:
  - on: nirc-survey
    kind: hard
    why: extracts the laws the survey lists, after the gate
---

# Extract NIRC edits, 2003 to 2016

## Goal

Write one `data/nirc/edits/a/<law>.json` (contract `edit-format`) for each of these laws in `data/nirc/amendments.json`: RA 9224, 9238, 9243, 9294, 9334, 9337, 9361, 9504, 9648, 10001, 10021, 10026, 10351, 10378, 10653, 10864. Each file holds every change the survey lists for that law, with the full new text of each section as the law prints it.

## Context

- The list, with the sections per law and the renumbering rules: `nodes/nirc-survey/outcome.md` (Laws listed, Gotchas). The saved pages are in `data/nirc/sources/`.
- Section ids and the text format of the base: `nodes/nirc-base/outcome.md`. Edits name sections by these ids.
- How rpc did it: `tools/extract_pre1986.py`, `tools/extract_post1986.py`. Write your own extractor for these laws; copy no code across nodes.
- Two other nodes extract the other eras at the same time into `data/nirc/edits/<a|b|c>/`. `tools/replay.py nirc` reads every subfolder.
- RA 9243 renumbers Secs. 174 to 180: model it as the survey's Gotchas say (a rewrite of each id).
- RA 9238 Secs. 121 and 122 are `amend` ("restored with amendments"; nothing removed them).

## Acceptance

- [ ] One edits file per listed law of this era, valid under `edit-format`.
- [ ] Every `changes` entry of these laws has a matching edit, and every edit matches a `changes` entry (`tests/test_nirc_edits_a.py`).
- [ ] Every edit's text is found in its saved page after the corrections listed in the file (`corrections`, each `from` occurring once).
- [ ] The edits apply in order to the base for this era's laws alone (a test that applies them with `tools/replay.py`'s apply logic, skipping laws of other eras, may report sections those laws touched; list them in the outcome).

## Notes for the worker

- Work on the story branch: `git reset --hard feat/nirc-history` before your first commit, and name your branch `feat/nirc-edits-a`.
- Do not run `tools/replay.py nirc` or `tools/gen_lean.py nirc` to write files, and do not commit `data/nirc/versions/` or `PhLaw/Nirc*`: `nirc-replay` does that once all edits exist. `tests/test_instrument.py` fails for nirc until then; that is expected on the story branch.
- Tables: one line per row, cells joined by ` | `, header first, as in the base.
- Do not write `data/nirc/text.json`.
