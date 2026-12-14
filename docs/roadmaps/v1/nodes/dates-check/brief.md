---
id: dates-check
title: Cross-check every effective date against lexifina's law list
status: done
spent: 241588
priority: should
type: feature
milestone: integrity
size: S
risk: low
added: 2026-12-14
verify: uv run pytest -q tests/test_dates_check.py
owns:
  - data/lexifina/**
  - data/dates-check.json
  - tests/test_dates_check.py
  - tools/dates_check.py
shared:
  - data/*/amendments.json
  - data/*/instrument.json
  - data/*/versions/**
  - data/*/edits/**
  - PhLaw/**
  - PhLawTest/**
  - data/findings/**
  - tests/**
  - PhLaw.lean
  - Audit.lean
  - README.md
depends_on:
  - on: family-refs
    kind: hard
    why: one node at a time; family dates settle first
---

# Cross-check every effective date against lexifina's law list

## Goal

Compare every `effective` date in `data/*/amendments.json`, and every base date in `data/*/instrument.json`, with the in-force date in lexifina's `data/laws.csv`. Every difference is explained in `data/dates-check.json`. Where lexifina is right, fix our date.

## Context

- Source: https://github.com/lexifina/philippines-law at commit `204a42f73a4b6e5cbf184f95b1bb145fc5a13b1c`. Fetch `data/laws.csv` from `raw.githubusercontent.com` at that commit. Save it as `data/lexifina/laws.csv` with its SHA-256 and the commit in `data/lexifina/SOURCE.md`.
- Its dates follow each law's effectivity clause and the publication the E-Library cites (see its README, "Dates"). Laws in force before 1970 carry the real day in `In-force`.
- Open questions to settle:
  - `family`: RA 8533 (1998-03-15 or -16).
  - `family`: RA 10572 (one newspaper found).
  - `civil`: the 1950 effective date.
  - The RPC's and the NIRC's earliest laws.
- Explanations in `dates-check.json`, one per difference:
  - `ours-wrong`: fixed, with evidence.
  - `theirs-wrong`: with evidence.
  - `reading`: the clause allows both dates. Say which reading each side used.
  - `missing`: not in the CSV.
- A date fix changes the version file names and the generated Lean. Rerun `tools/replay.py <id>`, `tools/gen_lean.py <id>`, `tools/gen_numbering.py`, `tools/gen_root.py`, `bash tools/audit.sh` (it regenerates `Audit.lean`) and `tools/readme.py`. A finding, test or `cite` that names the old date must move to the new one with the same text; grep for the old date. List each fix and every file it touched in `outcome.md`.
- The shared paths above are wide only so a date fix can be carried through. Edit them only for that.

## Acceptance

- [ ] The pytest fails on any unexplained difference.
- [ ] Every difference is in `dates-check.json` with a kind and evidence.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
