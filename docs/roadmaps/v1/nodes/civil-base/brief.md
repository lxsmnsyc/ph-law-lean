---
id: civil-base
title: Parse the 1950 Civil Code text
status: active
priority: should
type: feature
milestone: civil
size: M
risk: medium
added: 2026-12-13
verify: uv run pytest -q tests/test_civil_base.py
owns:
  - data/civil/instrument.json
  - data/civil/versions/1950-*.json
  - data/civil/corrections.json
  - tools/parse_civil.py
  - tests/test_civil_base.py
shared:
  - data/civil/sources/SHA256SUMS
  - data/civil/sources/ra386.html
depends_on:
  - on: instrument-pipeline
    kind: contract
    via: instrument-layout
---

# Parse the 1950 Civil Code text

## Goal

Parse the Civil Code of the Philippines (RA 386) as enacted into `data/civil/versions/<effective>.json`, and write `data/civil/instrument.json` with its unit (`Article`), base law and module groups. After this node, `tools/gen_lean.py civil` generates the base text with no edits and `lake build` passes.

## Context

- Layout: `contracts/instrument-layout.md` (v3). Text format: `contracts/edit-format.md`.
- How earlier codes did it: `tools/parse_base.py` with `data/rpc/corrections.json` (OCR fixes with `from` and `to`, each `from` occurring once in the source), and `tools/parse_nirc.py`.
- About 2,270 articles plus the transitional provisions (Arts. 2252 to 2270). Groups: one module per Book, split by Title where a Book is large (Book IV is), so no module is much larger than the largest `nirc` module.
- Effective date: Art. 2 says one year after publication. The code is commonly dated 1950-08-30; the Supreme Court has discussed 1950-08-30 against 1950-08-31. Pick one, give the evidence in `instrument.json`'s `base` and in `outcome.md`, and flag the other date as a lead for `civil-refs`.
- Source: https://lawphil.net/statutes/repacts/ra1950/ra_386_1950.html. Save it with `uv run python tools/survey.py civil fetch ra386 <url>`. Check that the page is the text as enacted and not a consolidated one (it must still hold the Book I articles the Family Code repealed). If it is consolidated, say so in `outcome.md` and find an as-enacted source.

## Acceptance

- [ ] `data/civil/versions/<effective>.json` holds every article of RA 386 in order, with heading and text, and validates against `edit-format`.
- [ ] `data/civil/instrument.json` validates; every article is in exactly one group, and each group is one contiguous run.
- [ ] `uv run python tools/gen_lean.py civil` and `lake build` pass with the base text alone, and a test `cite`s one article.
- [ ] Every OCR fix is in `data/civil/corrections.json`.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: one parser and one data file. The risk is Lean build time with about 2,270 articles; measure it and report it in `outcome.md`.

## Notes for the worker

- Do not write `data/civil/text.json`.
- Change no code in `tools/replay.py`, `tools/gen_lean.py` or `PhLaw/Kernel/`. If the pipeline cannot take the Civil Code as it is, write `contracts/instrument-layout.change-request.md`.
- Run `python3 tools/gen_root.py` after the modules exist.
- Never bypass the commit hooks.
