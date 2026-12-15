---
id: spl-survey
title: List every law that changed the six special penal laws
status: done
spent: 211175
priority: should
type: feature
milestone: special-penal
size: M
risk: medium
added: 2026-12-15
verify: uv run pytest -q tests/test_spl_survey.py
owns:
  - data/ra9165/amendments.json
  - data/ra10175/amendments.json
  - data/bp22/amendments.json
  - data/ra3019/amendments.json
  - data/pd1612/amendments.json
  - data/ra9262/amendments.json
  - tests/test_spl_survey.py
shared:
  - data/ra9165/sources/**
  - data/ra10175/sources/**
  - data/bp22/sources/**
  - data/ra3019/sources/**
  - data/pd1612/sources/**
  - data/ra9262/sources/**
  - data/dates-check.json
depends_on:
  - on: labor-pay
    kind: hard
    why: one node at a time; the labor milestone is done
---

# List every law that changed the six special penal laws

## Goal

Write `data/<id>/amendments.json` for each of the six special penal laws: `ra9165` (Comprehensive Dangerous Drugs Act of 2002), `ra10175` (Cybercrime Prevention Act of 2012), `bp22` (Bouncing Checks Law, 1979), `ra3019` (Anti-Graft and Corrupt Practices Act, 1960), `pd1612` (Anti-Fencing Law of 1979) and `ra9262` (Anti-Violence Against Women and Their Children Act of 2004). List every law that changed each one's text, with the sections changed, inserted or repealed. Save each law's own page and each amending law's page with `tools/survey.py <id> fetch`.

## Context

- Format: `contracts/amendment-list.md` (v4), one file per instrument. A law with no text amendments gets `{"laws": []}`.
- Leads to confirm or reject by reading each amendatory clause: RA 10640 (2014) amends RA 9165 Sec. 21; RA 3047 (1961), PD 77 (1972), PD 677 (1975) and BP 195 (1982) amend RA 3019. RA 10175, BP 22, PD 1612 and RA 9262 have no known text amendments; search the Lawphil and E-Library pages for "as amended by" notes and say what you found.
- Only express changes to the text are edits. Court rulings that struck down sections (for example on RA 10175) are case law: the repo does not use case law, so they are not entries. Implementing rules are not laws. List left-out items in `outcome.md` with the reason.
- Each effective date follows the law's effectivity clause and its first publication, as `data/dates-check.json` records for other instruments. Check each base law and amending law against `data/lexifina/laws.csv`, and add a `data/dates-check.json` entry for every difference (kind fixed, theirs-wrong, reading, missing or unsettled), so `tests/test_dates_check.py` passes.
- Sources: Lawphil and the Supreme Court E-Library. Official Gazette pages return 403 to `curl`.

## Acceptance

- [ ] Six `amendments.json` files validate against `amendment-list`, sorted by `effective`.
- [ ] Every listed law's page and each base law's page are saved with SHA-256 in each `SHA256SUMS`, and `survey.py <id> verify` passes for all six.
- [ ] Each entry's `evidence` says where the law and its changed sections were found, and how the effective date was counted. `outcome.md` gives each base law's effective date and its source.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
