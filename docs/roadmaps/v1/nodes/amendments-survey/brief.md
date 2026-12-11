---
id: amendments-survey
title: List every law that changed the text
status: active
priority: must
type: spike
spike: true
gate: true
milestone: v1
size: M
risk: medium
verify: uv run pytest -q tests/test_amendments.py
owns: [tools/survey.py, data/rpc/amendments.json, data/rpc/sources/laws/**, tests/test_amendments.py]
provides: [amendment-list]
depends_on:
  - on: scaffold
    kind: hard
    why: needs pyproject.toml and the test setup
---

# List every law that changed the text

## Goal

Build `data/rpc/amendments.json`: every Act, CA, RA, PD, BP and EO that changed the text of Act No. 3815 from 1932 to today, with dates, articles and a fetched source page. Freeze the `amendment-list` contract.

## Steps

- [ ] Collect candidates from at least two independent places: the "as amended by" notes in an unofficial consolidated edition (for example ChanRobles), Lawphil's statute index, and a full text search of Lawphil for "Act No. 3815" and "Revised Penal Code".
- [ ] For each candidate, fetch the law and confirm it amends, inserts or repeals RPC text. Save the page under `data/rpc/sources/laws/` with its SHA-256.
- [ ] Record laws that only affect application (for example RA 9346) in `outcome.md`, not in the list.
- [ ] Write `tests/test_amendments.py` for the contract rules.

## Acceptance

- [ ] Every entry has a fetched source and an `evidence` line.
- [ ] `outcome.md` lists candidates rejected and why, and every article that the consolidated edition marks as amended but no listed law covers.
- [ ] The user has seen the list (gate).

## Sizing

M: uncertainty high (no single list exists), but no code beyond a fetch script.

## Notes for the worker

- Known amending laws to expect, as a starting check, not a complete list: RA 7659 (1993), RA 8353 (1997), RA 10158 (2012), RA 10592 (2013), RA 10951 (2017), RA 11648 (2022).
- Marcos-era PDs often amend articles. Some were later repealed, which restores or replaces text. Record both laws.
- Official Gazette pages return 403 to `curl`. Ask the orchestrator for a browser fetch when a law is only there.
