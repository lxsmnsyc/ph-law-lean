---
id: labor-edit-slips
title: Correct the misprints carried in Labor Code edit files
status: done
spent: 123539
priority: could
type: fix
milestone: labor
size: S
risk: low
added: 2026-12-15
verify: uv run pytest -q tests/test_labor_edits.py tests/test_findings.py && uv run tools/gen_lean.py labor --check
owns:
  - data/labor/edits/**
shared:
  - data/labor/corrections.json
  - data/labor/sources/SHA256SUMS
  - data/labor/sources/*
  - data/labor/versions/**
  - data/findings/labor-typos.json
  - PhLaw/Findings/LaborTypos.lean
  - PhLaw/Labor/**
  - PhLaw/Numbering/**
  - PhLaw/Refs/**
  - data/refs/**
  - PhLaw/Renumbering/**
  - PhLawTest/**
  - tests/test_labor_edits.py
  - tests/test_labor_base.py
  - tests/test_labor_survey.py
  - PhLaw.lean
  - Audit.lean
  - README.md
  - FINDINGS.md
depends_on:
  - on: labor-typos
    kind: hard
    why: its findings name the slips
---

# Correct the misprints carried in Labor Code edit files

## Goal

Fix the slips `labor-typos` found inside edit files it did not own, where two other copies confirm the true word, and update its findings to match.

## Context

- Read `labor-typos`'s outcome (archived: `git log --all --oneline -- docs/roadmaps/v1/nodes/labor-typos/outcome.md`) and `data/findings/labor-typos.json`.
- Slips:
  - EO 111 Art. 244 "employees" for "employers" (`eo111.json`): the E-Library page of EO 111, Lawphil's consolidated page and Chan Robles print "employers".
  - PD 850 Art. 82 quotation marks (`pd850.json`): the opening mark of "Field personnel" was dropped and the block's closing mark kept. This is an extraction slip against the saved PD 850 page itself, not a reading.
  - Arts. 212 `am`, 218 `die` and `testily`, 241 `that` and `lie`: the base correction and the edit texts of PD 643, PD 850, BP 227 and RA 6715 must change together; `test_replaced_text_is_printed_in_the_law` checks edit text against the law's page, so record each edit-text fix in that edit file's own correction list, as `labor-edits-a` did for its OCR slips.
  - EO 47 Art. 215, RA 9347 Art. 214, RA 6715 "Labor and Management": fix only where two other copies of that law's own text confirm the word, and say which.
- Every fix keeps the rule: two other copies of the same sentence, not a consolidated text of a later version. A slip with fewer copies stays a finding.
- Regenerate with the repo tools only: `tools/replay.py labor`, `tools/gen_lean.py labor`, `tools/gen_numbering.py`, `tools/gen_refs.py`, `tools/gen_labor_renumbering.py`, `tools/gen_root.py`, `bash tools/audit.sh`, `tools/readme.py`. A `cite` whose quoted words change moves to the corrected text only when its finding's claim stays true.

## Acceptance

- [ ] Each slip is fixed with two copies named, or stays a finding with the reason.
- [ ] `data/findings/labor-typos.json` matches: fixed slips leave the "kept as printed" findings and join a corrected list.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
