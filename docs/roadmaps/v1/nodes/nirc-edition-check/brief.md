---
id: nirc-edition-check
title: Check post-2021 NIRC sections against a newer consolidated edition
status: done
priority: should
type: feature
milestone: tax
size: M
risk: low
verify: uv run pytest -q tests/test_nirc_compare.py
owns:
  - tools/compare_nirc.py
  - tests/test_nirc_compare.py
  - data/nirc/compare.json
  - data/nirc/sources/consolidated/**
added: 2026-12-12
spent: 372000  # worker 267k incl. fix round, review 105k
depends_on:
  - on: nirc-typos
    kind: hard
    why: nirc-typos may correct the replayed text and owns compare.json while it runs
---

# Check post-2021 NIRC sections against a newer consolidated edition

## Goal

`nirc-replay` compared the replayed NIRC with the 2022 FAOLEX copy of the BIR edition, so it checks the text only up to 2021-12-10. The 89 sections changed later (RA 11976, 12023, 12066, 12214, 12253 and others) are not checked against any edition. Find a consolidated copy newer than 2025 (the BIR site loads its text through an API; an E-Library or other consolidated copy may do), save it with `SHA256SUMS`, and extend `tools/compare_nirc.py` to compare today's text with it, with the same causes.

## Acceptance

- [ ] A consolidated edition dated after 2025-01-01 is saved under `data/nirc/sources/consolidated/` with `SHA256SUMS`, and `outcome.md` says where it came from and what it says it includes.
- [ ] `tools/compare_nirc.py` compares the version in force on that edition's date with it, for every section, with the same causes (`law`, `edition`, `merge`, `extract`, `unknown`). The 2022 comparison may be replaced or kept; say which.
- [ ] No `unknown` and no `extract` cause is left, or each is fixed in the data through the pipeline (with the rule R1 of `nirc-typos`) or listed in `outcome.md`.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`.
- [ ] If no such edition can be fetched without a login or a paid copy, stop: write `outcome.md` with what was tried, and change nothing else.

## Notes for the worker

- `nirc-replay` gotchas: change `EDITION_DATE`, `PDF`, `TEXT` and the section regex in `tools/compare_nirc.py` for a new edition. `tools/pdftxt.swift` makes a PDF text layer on macOS.
- Do not call a site's private API in bulk. One saved page or PDF is enough.
- Never bypass the commit hooks.
