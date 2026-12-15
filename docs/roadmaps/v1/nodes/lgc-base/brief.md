---
id: lgc-base
title: Parse the 1991 Local Government Code text
status: done
spent: 400934
priority: should
type: feature
milestone: local-gov
size: L
risk: medium
added: 2026-12-15
verify: uv run pytest -q tests/test_lgc_base.py && uv run python tools/gen_lean.py lgc --check
owns:
  - data/lgc/instrument.json
  - data/lgc/versions/1992-*.json
  - data/lgc/corrections.json
  - tools/parse_lgc.py
  - tests/test_lgc_base.py
  - PhLaw/Lgc.lean
  - PhLaw/Lgc/**
  - PhLawTest/LgcBase.lean
shared:
  - data/lgc/sources/**
  - data/dates-check.json
  - PhLaw.lean
  - Audit.lean
  - README.md
  - tools/readme.py
  - tests/test_instrument.py
  - tests/test_lgc_survey.py
depends_on:
  - on: lgc-survey
    kind: hard
    why: the saved pages and the laws that took effect with the Code
---

# Parse the 1991 Local Government Code text

## Goal

Parse RA 7160 as it stood on its effective date into `data/lgc/versions/<effective>.json`, and write `data/lgc/instrument.json` (unit `Section`, base law, module groups). After this node, `tools/gen_lean.py lgc` generates the base text and `lake build` passes.

## Context

- Layout: `contracts/instrument-layout.md` (v3). Follow `labor-base` and `spl-text` as built (`tools/parse_labor.py`, `tools/parse_spl.py`, `tests/test_labor_base.py`). Read `lgc-survey`'s outcome.
- The Code has 536 sections in four Books with Titles and Chapters. Group modules by Book and Title so each stays near 1 GB peak RSS (measure with `/usr/bin/time -l lake env lean <file>`). Split further if one goes over.
- Prefer the E-Library copy as base, Lawphil as second copy, as for labor and the special penal laws. Keep the text as printed. Correct a word in `data/lgc/corrections.json` only when two other copies of the same sentence print it.
- Add the dates-check entries `lgc-survey` deferred, if any.
- Lists and tables (the tax rate schedules in Book II, Secs. 143 and others) must keep every row: test their row counts.

## Acceptance

- [ ] `data/lgc/versions/<effective>.json` holds all 536 sections with headings; `tests/test_lgc_base.py` checks counts, headings, schedule rows and known sentences.
- [ ] `tools/gen_lean.py lgc --check` passes; `PhLawTest/LgcBase.lean` cites sections from each Book.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
