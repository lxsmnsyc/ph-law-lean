---
id: lgc-survey
title: List every law that changed the Local Government Code text
status: done
spent: 341264
priority: should
type: feature
milestone: local-gov
size: M
risk: medium
added: 2026-12-15
verify: uv run pytest -q tests/test_lgc_survey.py
owns:
  - data/lgc/amendments.json
  - tests/test_lgc_survey.py
shared:
  - data/lgc/sources/**
  - data/dates-check.json
depends_on:
  - on: spl-penalties
    kind: hard
    why: one node at a time; the special-penal milestone is done
---

# List every law that changed the Local Government Code text

## Goal

Write `data/lgc/amendments.json`: every law that expressly changed the text of the Local Government Code of 1991 (RA 7160) from its effectivity to today, with the sections changed, inserted or repealed. Save RA 7160's pages and each amending law's page with `tools/survey.py lgc fetch`.

## Context

- Format: `contracts/amendment-list.md` (v4). Section ids are RA 7160's own numbers, with letter suffixes as the amending law prints them.
- Leads to confirm or reject by reading each amendatory clause (not exhaustive; laws with unrelated titles amend the Code, as RA 11930 did for RA 10175, so also search for "Republic Act No. 7160" in amending clauses): RA 8553 (1998), RA 9009 (2001, Sec. 450 cityhood), RA 9244, RA 9264, RA 9640 (amusement tax, Sec. 140), RA 10156 (2011, sanggunian membership), RA 10742 (2016, Sangguniang Kabataan), RA 11292 (2019), and later laws on barangay and SK officials, local taxes and the internal revenue allotment.
- Only express changes to the text are edits. Implied repeals, court rulings (case law: the repo does not use it) and implementing rules are not entries; list left-outs in `outcome.md` with the reason. A law that changes how the Code applies without amending its text (a law on the national tax allotment base, for example) is left out with that reason.
- Each effective date follows the law's effectivity clause and its first publication, as `data/dates-check.json` records for other instruments. Check against `data/lexifina/laws.csv` and add a `data/dates-check.json` entry for every difference; if an entry needs `data/lgc/instrument.json`, which this node does not write, list it in `outcome.md` for `lgc-base` instead.
- RA 7160 Sec. 536 sets effectivity on 1992-01-01; confirm from the text. Sources: Lawphil and the Supreme Court E-Library. Official Gazette pages return 403 to `curl`.

## Acceptance

- [ ] `data/lgc/amendments.json` validates against `amendment-list`, sorted by `effective`.
- [ ] Every listed law's page and RA 7160's pages are saved with SHA-256 in `SHA256SUMS`; `survey.py lgc verify` passes.
- [ ] Each entry's `evidence` says where the law and its changed sections were found and how the date was counted.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
