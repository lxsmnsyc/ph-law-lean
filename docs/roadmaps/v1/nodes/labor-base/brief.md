---
id: labor-base
title: Parse the 1974 Labor Code text
status: done
spent: 451449
priority: should
type: feature
milestone: labor
size: M
risk: medium
added: 2026-12-14
verify: uv run pytest -q tests/test_labor_base.py
owns:
  - data/labor/instrument.json
  - data/labor/versions/1974-*.json
  - data/labor/corrections.json
  - tools/parse_labor.py
  - tests/test_labor_base.py
  - PhLaw/Labor.lean
  - PhLaw/Labor/**
  - PhLawTest/LaborBase.lean
shared:
  - data/labor/sources/SHA256SUMS
  - data/labor/sources/*.html
  - PhLaw.lean
  - Audit.lean
  - README.md
  - tools/readme.py
depends_on:
  - on: labor-survey
    kind: hard
    why: the survey says which laws took effect with the code, which decides the base text
---

# Parse the 1974 Labor Code text

## Goal

Parse the Labor Code (PD 442) as it stood on its effective date into `data/labor/versions/<effective>.json`, and write `data/labor/instrument.json` with its unit (`Article`), base law and module groups. After this node, `tools/gen_lean.py labor` generates the base text and `lake build` passes.

## Context

- Layout: `contracts/instrument-layout.md`. Text format: `contracts/edit-format.md`. Follow `tools/parse_civil.py` and `tools/parse_family.py`.
- Article ids use the pre-2015 numbering of the Lawphil consolidated PD 442 page (the numbers in force from about 1987 to 2015), the numbering `data/labor/amendments.json` uses (`contracts/amendment-list.md` v4). The code was renumbered by PD 570-A, PD 626 (1975-01-01), PD 850 and BP 70 before that; the base text is keyed by the pre-2015 ids, mapped by article heading. Read the `labor-survey` outcome for the mapping and its uncertain cases.
- Base text: PD 442 as signed, plus PD 570-A, which the `labor-survey` outcome found is the only law effective on or before the code's own effective date (both 1974-11-01), the way the Family Code base folds in EO 227. Give the evidence in `instrument.json`'s `base` and in `outcome.md`.
- Finding an as-enacted text is the hard part: Lawphil shows the code as amended. Look for an as-enacted copy (E-Library, Official Gazette volume 70, Chan Robles, a law library scan). If none exists, build the base from the consolidated text by undoing the survey's later amendments only where their original wording is quoted somewhere, and list every article whose 1974 wording is not known. Record the method in `outcome.md`. Do not guess text.
- Groups: one module per Book (Preliminary Title and Books I to VII), split where a Book is large, so no module is much larger than the largest `civil` module. Keep each module near 1 GB peak RSS or less (`/usr/bin/time -l lake env lean <file> -o /dev/null`).
- Add a README row for the Labor Code, as `tools/readme.py` does for the others.

## Acceptance

- [ ] `data/labor/versions/<effective>.json` holds every article of the base, in order, with heading and text, and validates against `edit-format`.
- [ ] `data/labor/instrument.json` validates; every article is in exactly one group, each group one contiguous run.
- [ ] `uv run python tools/gen_lean.py labor` and `lake build` pass, and a test `cite`s one article.
- [ ] Every OCR or source fix is in `data/labor/corrections.json`, each with two copies confirming it.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- Change no code in `tools/replay.py`, `tools/gen_lean.py` or `PhLaw/Kernel/`. If the pipeline cannot take the Labor Code, write `contracts/instrument-layout.change-request.md`.
- Run `python3 tools/gen_root.py` after the modules exist, and `bash tools/audit.sh` to regenerate `Audit.lean`.
- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
