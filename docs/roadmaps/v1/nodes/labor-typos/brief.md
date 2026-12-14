---
id: labor-typos
title: Labor Code typo findings
status: done
spent: 367866
priority: could
type: feature
milestone: labor
size: S
risk: low
added: 2026-12-14
verify: lake build PhLaw.Findings.LaborTypos && uv run pytest -q tests/test_findings.py
owns:
  - PhLaw/Findings/LaborTypos.lean
  - data/findings/labor-typos.json
shared:
  - data/labor/sources/SHA256SUMS
  - data/labor/sources/*
  - data/labor/corrections.json
  - tests/test_labor_survey.py
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
depends_on:
  - on: labor-refs
    kind: hard
    why: one node at a time
---

# Labor Code typo findings

## Goal

Typo findings on the Labor Code's text, each checked against a second copy, in the style of `civil-typos` and `og-copy`'s Family Code typo. A typo that two other copies correct is a correction in `data/labor/corrections.json` instead, carried through the history.

## Context

- Leads, from the `labor-base`, `labor-edits-b` and `labor-refs` outcomes (archived ones: `git log --all --oneline -- docs/roadmaps/v1/nodes/<id>/outcome.md`):
  - About 25 OCR garbles in the base kept as printed because only one copy confirmed them (`arc`, `lo`, `die`, `aye`, `testily`, `GS1S`, `PI2` and others).
  - Misprints kept as printed in later laws: EO 47 Art. 215, EO 111 Art. 244 ("employees"), RA 9347 slips, "Department of Labor and Management" in RA 6715 Arts. 265 and 277.
  - Art. 167 word differences from Lawphil (for example (y) "preceding" against "following"), Art. 253 "exists"/"or" against "is"/"nor", Art. 284 "us-one", Art. 82 stray quotation marks.
- Copies: the E-Library and Lawphil pages already saved, lexifina at the pinned commit (`data/lexifina/SOURCE.md`; it prints the E-Library text, so it is not independent), legaldex and Chan Robles.
- A correction changes the text, so rerun `tools/replay.py labor`, `tools/gen_lean.py labor`, `tools/gen_numbering.py`, `tools/gen_refs.py`, `tools/gen_root.py`, `bash tools/audit.sh` and `tools/readme.py`, and add those generated paths to the list of files you touched in `outcome.md`. Ask the orchestrator before the first correction if it would touch generated files outside this brief.
- Style: `PhLaw/Findings/CivilTypos.lean`. Dated `cite`s.

## Acceptance

- [ ] Each lead is a finding, a correction, or rejected in `outcome.md` with the reason.
- [ ] Findings follow `finding-format`.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
