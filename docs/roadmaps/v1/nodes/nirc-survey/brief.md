---
id: nirc-survey
title: List every law that changed the NIRC text
status: done
priority: should
type: feature
story: nirc-history
milestone: tax
size: M
risk: medium
spent: 365000
gate: true
added: 2026-12-12
verify: uv run pytest -q tests/test_nirc_survey.py
owns:
  - data/nirc/amendments.json
  - data/nirc/sources/[!S]*.html
  - tests/test_nirc_survey.py
shared:
  - data/nirc/sources/SHA256SUMS
depends_on:
  - on: instrument-pipeline
    kind: contract
    via: instrument-layout
---

# List every law that changed the NIRC text

## Goal

Write `data/nirc/amendments.json`: every law that changed the text of the National Internal Revenue Code of 1997 (RA 8424) from its effectivity to today, with the sections each one changed. Save each amending law's page (not RA 8424 itself, which `nirc-base` saves) with `tools/survey.py nirc fetch`. The user reviews the list before edits are extracted (gate).

## Context

- Format: `contracts/amendment-list.md`, unchanged except that `changes[].article` holds a section id (`"24"`, `"24-A"`), as `contracts/instrument-layout.md` says.
- How the rpc survey did it: same contract; the rules there on express repeal, implied repeal, restore and effectivity dates apply here too.
- Known amending laws include RA 10963 (TRAIN, 2018), RA 11534 (CREATE, 2021), RA 11976 (Ease of Paying Taxes, 2024) and RA 12066 (CREATE MORE, 2024). There are many more (estate tax amnesty, sin tax laws, VAT and excise changes). Find them from Lawphil, the BIR's annotated NIRC, and the laws' own amendatory clauses.
- Source pages: Lawphil, for example https://lawphil.net/statutes/repacts/ra1997/ra_8424_1997.html. Official Gazette pages return 403 to `curl`.

## Acceptance

- [ ] `data/nirc/amendments.json` validates against `amendment-list`, sorted by `effective`.
- [ ] Every listed law's page is saved under `data/nirc/sources/` with its SHA-256 in `SHA256SUMS`, and `survey.py nirc verify` passes.
- [ ] Each entry's `evidence` says where the law and its changed sections were found. Each effective date follows the law's effectivity clause and publication date, or says it could not be found.
- [ ] Laws that only change how the code applies, without amending its text (for example a tax amnesty that grants relief without rewriting a section), are listed in `outcome.md` with the reason they are left out.
- [ ] Fast check passes: `lake build && uv run pytest -q`

## Sizing

M: one data file and about 30 saved pages. The risk is a missed law, which the gate and `nirc-replay`'s comparison catch.

## Notes for the worker

- Do not write `data/nirc/text.json`: it moves the history names to `PhLaw.nirc.history.*`.
- `nirc-base` saves the RA 8424 page in the same `sources/` folder at the same time. Both append to `SHA256SUMS`; a conflict there is resolved by keeping both lines, sorted.
