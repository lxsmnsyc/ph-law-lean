---
id: family-refs
title: Family Code references, conflicts and reading findings
status: done
spent: 230000
priority: should
type: feature
milestone: civil
size: M
risk: low
added: 2026-12-14
verify: lake build PhLaw.Findings.FamilyRefs && uv run pytest -q tests/test_findings.py
owns:
  - PhLaw/Findings/FamilyRefs.lean
  - data/findings/family-refs.json
shared:
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
  - data/family/sources/SHA256SUMS
  - data/family/sources/*.html
  - data/family/corrections.json
depends_on:
  - on: family-edits
    kind: hard
    why: findings cite today's text and its history
---

# Family Code references, conflicts and reading findings

## Goal

Write the Family Code's findings in `data/findings/family-refs.json`, with `PhLaw/Findings/FamilyRefs.lean`.

## Context

- Format: `contracts/finding-format.md`. Style: `PhLaw/Findings/CivilRefs.lean` and `data/findings/civil-refs.json`.
- Leads:
  - **Fossils:** references in the Family Code's text to Civil Code articles that its own Art. 254 repealed, or to laws since repealed.
  - **Cross-instrument conflicts.** Family Code Art. 176 (one-half of a legitimate child's legitime for every illegitimate child) against Civil Code Arts. 895 and 287, which keep the natural and spurious classes. Both texts are in the repo now, so both can be cited. Do the same for Art. 254's repeal list against the Civil Code articles that `civil` shows as repealed.
  - **Age of majority:** RA 6809 against the Family Code articles that still say twenty-one, if any survive in today's text.
  - Leads from the `family-base` and `family-edits` outcomes: implied repeals and unclear amendments.
  - From the review of `family-edits`: Art. 26 as committed says "the Filipino spouse" (E-Library copy), while the saved EO 227 page prints "Filipino spouses". Settle which one EO 227 enacted. If the base text is wrong, fix it through `data/family/corrections.json` with its source.
- Case law is a non-goal. Findings state what the texts say.

## Acceptance

- [ ] Each lead is a finding or rejected in `outcome.md` with the reason.
- [ ] Findings follow `finding-format`, with dated `cite`s.
- [ ] `tools/audit_axioms.py` and `tools/readme.py` rerun. Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`.

## Sizing

M: one findings module of about ten findings.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
