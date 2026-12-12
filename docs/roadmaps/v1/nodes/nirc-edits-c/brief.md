---
id: nirc-edits-c
title: Extract NIRC edits, 2024 to 2026
status: done
spent: 196000  # review and fix rounds; worker usage not recorded
priority: should
type: feature
story: nirc-history
milestone: tax
size: L
risk: medium
added: 2026-12-12
owns:
  - data/nirc/edits/c/**
  - tools/extract_nirc_c.py
  - tests/test_nirc_edits_c.py
depends_on:
  - on: nirc-survey
    kind: hard
    why: extracts the laws the survey lists, after the gate
---

# Extract NIRC edits, 2024 to 2026

## Goal

Write one `data/nirc/edits/c/<law>.json` (contract `edit-format`) for each of these laws in `data/nirc/amendments.json`: RA 11976 (Ease of Paying Taxes), 12023, 12066 (CREATE MORE), 12079, 12214, 12235, 12253, 12316. Each file holds every change the survey lists for that law, with the full new text of each section as the law prints it.

## Context

- The list, with the sections per law and the renumbering rules: `nodes/nirc-survey/outcome.md` (Laws listed, Gotchas). The saved pages are in `data/nirc/sources/`.
- Section ids and the text format of the base: `nodes/nirc-base/outcome.md`. Edits name sections by these ids.
- How rpc did it: `tools/extract_pre1986.py`, `tools/extract_post1986.py`. Write your own extractor for these laws; copy no code across nodes.
- Two other nodes extract the other eras at the same time into `data/nirc/edits/<a|b|c>/`. `tools/replay.py nirc` reads every subfolder.
- RA 12066 amends sections that CREATE inserted (292 to 311) and inserts new ones between them.
- RA 12214 title says Sec. 259 but the body amends 258; RA 11976 title says Sec. 169 but the body amends 242 and 269(j). Follow the body.

## Acceptance

- [ ] One edits file per listed law of this era, valid under `edit-format`.
- [ ] Every `changes` entry of these laws has a matching edit, and every edit matches a `changes` entry (`tests/test_nirc_edits_c.py`).
- [ ] Every edit's text is found in its saved page after the corrections listed in the file (`corrections`, each `from` occurring once).
- [ ] The edits apply in order to the base for this era's laws alone (a test that applies them with `tools/replay.py`'s apply logic, skipping laws of other eras, may report sections those laws touched; list them in the outcome).

## Notes for the worker

- Work on the story branch: `git reset --hard feat/nirc-history` before your first commit, and name your branch `feat/nirc-edits-c`.
- Do not run `tools/replay.py nirc` or `tools/gen_lean.py nirc` to write files, and do not commit `data/nirc/versions/` or `PhLaw/Nirc*`: `nirc-replay` does that once all edits exist. `tests/test_instrument.py` fails for nirc until then; that is expected on the story branch.
- Tables: one line per row, cells joined by ` | `, header first, as in the base.
- Do not write `data/nirc/text.json`.
