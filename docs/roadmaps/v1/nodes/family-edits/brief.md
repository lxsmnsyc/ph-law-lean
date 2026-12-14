---
id: family-edits
title: Family Code edits and replayed history
status: done
spent: 203000
priority: should
type: feature
milestone: civil
size: M
risk: medium
added: 2026-12-14
verify: uv run pytest -q tests/test_family_edits.py && uv run tools/gen_lean.py family --check
owns:
  - data/family/edits/**
  - data/family/versions/**
  - data/family/text.json
  - tests/test_family_edits.py
  - PhLawTest/FamilyEdits.lean
shared:
  - data/family/corrections.json
  - data/family/sources/SHA256SUMS
  - data/family/sources/*.html
  - PhLaw.lean
  - PhLaw/Family.lean
  - PhLaw/Family/**
  - README.md
  - tools/readme.py
depends_on:
  - on: family-base
    kind: hard
    why: edits apply to the parsed base text and the surveyed list of laws
---

# Family Code edits and replayed history

## Goal

Write `data/family/edits/<law>.json` for every law in `data/family/amendments.json`. Then replay them with `tools/replay.py family` to today's text, and generate Lean with `tools/gen_lean.py family`. The kernel then proves that replaying every edit from the 1988 text gives today's text.

## Context

- Format: `contracts/edit-format.md` (v2.2), full text only.
- Model: the Civil Code. See `data/civil/edits/`, `tests/test_civil_edits.py` and `PhLawTest/CivilEdits.lean`, and the archived outcome `git show <sha>^:docs/roadmaps/v1/nodes/civil-edits/outcome.md`. Find the sha with `git log --oneline -- docs/roadmaps/v1/archive.md`.
- Compare today's replayed text with a consolidated copy, for example Lawphil's or the Supreme Court E-Library's. Explain every difference in `outcome.md`: a missed law, a misprint, or an unclear amendment left as a lead for `family-refs`.

## Acceptance

- [ ] Every law in `amendments.json` has its edits, and `tools/replay.py family` writes every version.
- [ ] A Lean test proves that the replay of every edit equals today's text.
- [ ] Today's text read back from Lean equals the latest version JSON, byte for byte, in pytest.
- [ ] Every difference from the consolidated copy is explained in `outcome.md`.
- [ ] README.md covers the Family Code: a row in the instrument table, a `family-history` block rendered by `tools/readme.py` (like `civil-history`), and its sources and limits.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: a handful of amending laws, most of them a single article.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
