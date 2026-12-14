---
id: og-copy
title: Settle open typo leads with lexifina's Gazette copy
status: done
spent: 120431
priority: should
type: feature
milestone: integrity
size: S
risk: low
added: 2026-12-14
verify: lake build PhLaw.Findings.CivilTypos PhLaw.Findings.FamilyTypos && uv run pytest -q tests/test_findings.py
owns:
  - PhLaw/Findings/FamilyTypos.lean
  - data/findings/family-typos.json
shared:
  - PhLaw/Findings/CivilTypos.lean
  - data/findings/civil-typos.json
  - data/findings/family-refs.json
  - data/civil/sources/SHA256SUMS
  - data/civil/sources/*
  - data/family/sources/SHA256SUMS
  - data/family/sources/*
  - data/civil/corrections.json
  - data/family/corrections.json
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
  - tools/audit_axioms.py
  - data/civil/versions/**
  - data/family/versions/**
  - PhLaw/Civil/**
  - PhLaw/Family/**
  - PhLaw/Numbering/**
  - PhLaw/Refs/**
  - data/refs/**
  - PhLaw/Findings/FamilyRefs.lean
  - PhLawTest/**
  - tests/**
depends_on:
  - on: dates-check
    kind: hard
    why: uses the pinned lexifina commit that dates-check saves; one node at a time
---

# Settle open typo leads with lexifina's Gazette copy

## Goal

Use the Official Gazette and E-Library text that lexifina/philippines-law holds to settle the open typo leads of the Civil Code and the Family Code. Record the Family Code typos that hold as findings.

## Context

- Source: lexifina/philippines-law at the commit pinned in `data/lexifina/SOURCE.md`. Fetch provision files from `raw.githubusercontent.com` at that commit, and save them under each instrument's `sources/` with SHA-256.
  - Civil Code: `ra/1949/386/`. Family Code: `eo/1987/209/`. Check `data/paths.json`.
  - Its README says the Civil Code and the Family Code were built from pages with "as amended" notes. Use them only where the article was never amended.
- Civil Code leads: the unsettled final period of Art. 1146 item (2). Also the typo findings in `data/findings/civil-typos.json` that rest on one copy.
- Family Code leads, from `nodes/family-base/outcome.md` and the archived family outcomes:
  - Art. 73 "; and".
  - The missing "of" in Art. 8.
  - Art. 103 "one year" against "six months".
  - Spelling variants.
- `family-refs` records `family-art103-vs-art130` (Art. 103 "one year" against Art. 130 "six months") on the E-Library text of Art. 103. If the Gazette copy settles Art. 103 differently, correct it and update or withdraw that finding in `data/findings/family-refs.json`, which this node then also edits.
- A correction needs two other copies confirming the true word. Otherwise the lead is a finding about the printed text, or is rejected.
- Style: `PhLaw/Findings/CivilTypos.lean`.
- A correction changes the base text, so regenerate as the instrument's tools do (`tools/replay.py`, `tools/gen_lean.py`, `tools/gen_numbering.py`, `tools/gen_refs.py`, `tools/gen_root.py`, `bash tools/audit.sh`, `tools/readme.py`). The wide shared paths above exist only for that. List every file a correction touched in `outcome.md`.
- Keep each new Lean module near 1 GB peak RSS or less; report CPU and RSS per new or changed findings module.

## Acceptance

- [ ] Each lead is a finding, a correction, or rejected in `outcome.md` with the reason.
- [ ] Findings follow `finding-format`, with dated `cite`s.
- [ ] `tools/audit_axioms.py` and `tools/readme.py` rerun. Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
