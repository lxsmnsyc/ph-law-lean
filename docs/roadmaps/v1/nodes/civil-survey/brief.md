---
id: civil-survey
title: List every law that changed the Civil Code text
status: done
priority: should
type: feature
milestone: civil
size: M
risk: medium
gate: true
added: 2026-12-13
spent: 278000
verify: uv run pytest -q tests/test_civil_survey.py
owns:
  - data/civil/amendments.json
  - tests/test_civil_survey.py
shared:
  - data/civil/sources/SHA256SUMS
  - data/civil/sources/*.html
depends_on:
  - on: instrument-pipeline
    kind: contract
    via: instrument-layout
---

# List every law that changed the Civil Code text

## Goal

Write `data/civil/amendments.json`: every law that changed the text of the Civil Code of the Philippines (RA 386) from its effectivity to today, with the articles each one changed or repealed. Save each amending law's page (not RA 386 itself, which `civil-base` saves) with `tools/survey.py civil fetch`. The user reviews the list before edits are extracted (gate).

## Context

- Format: `contracts/amendment-list.md`. `changes[].article` holds an article id (`"52"`, `"2208"`).
- The rules of the rpc and nirc surveys on express repeal, implied repeal, restore and effectivity dates apply here too. Only express changes to the text are edits. An implied repeal is listed in `outcome.md` as a lead for `civil-refs`, not as an edit.
- The big one: the Family Code (EO 209, as amended by EO 227) Art. 254 repeals Titles III to XV of Book I of the Civil Code, with stated exceptions, and other provisions. List each repealed article; do not leave a range unexpanded. Check its effectivity (1988-08-03 is the usual date; confirm from the publication record).
- Other leads to confirm or reject: PD 603 (Child and Youth Welfare Code) on Book I; RA 6809 (age of majority, 1989); laws on legal interest, usury and prescription; RA 8533; RA 10951 (amounts in the RPC, check whether it touched the Civil Code); the Labor Code; PD 1529; RA 11642 (adoption); RA 9858; RA 11596. Read the amendatory clause of each.
- Source pages: Lawphil (https://lawphil.net/statutes/repacts/ra1950/ra_386_1950.html for the code). Official Gazette pages return 403 to `curl`; the browser may be needed.

## Acceptance

- [ ] `data/civil/amendments.json` validates against `amendment-list`, sorted by `effective`.
- [ ] Every listed law's page is saved under `data/civil/sources/` with its SHA-256 in `SHA256SUMS`, and `survey.py civil verify` passes.
- [ ] Each entry's `evidence` says where the law and its changed articles were found. Each effective date follows the law's effectivity clause and publication, or says it could not be found.
- [ ] Laws that change how the code applies without amending its text, and implied repeals, are listed in `outcome.md` with the reason they are left out.
- [ ] Fast check passes: `lake build && uv run pytest -q`

## Sizing

M: one data file and a few dozen saved pages. The risk is a missed law, which the gate and `civil-replay`'s comparison catch.

## Notes for the worker

- Do not write `data/civil/text.json`.
- `civil-base` saves `ra386.html` in the same `sources/` folder at the same time. Both append to `SHA256SUMS`; on a conflict keep both lines, sorted.
- Never bypass the commit hooks.
