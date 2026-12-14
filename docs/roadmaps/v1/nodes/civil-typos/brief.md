---
id: civil-typos
title: Civil Code typo findings and the 1950 effective date
status: done
spent: 148000
priority: should
type: feature
milestone: civil
size: S
risk: low
added: 2026-12-14
verify: lake build PhLaw.Findings.CivilTypos && uv run pytest -q tests/test_findings.py
owns:
  - PhLaw/Findings/CivilTypos.lean
  - data/findings/civil-typos.json
shared:
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
  - data/civil/sources/SHA256SUMS
  - data/civil/sources/*.html
  - data/civil/corrections.json
depends_on:
  - on: civil-refs
    kind: hard
    why: same generated files; one node at a time
---

# Civil Code typo findings and the 1950 effective date

## Goal

Settle the open typo leads of the Civil Code with a third copy, and record the ones that hold as `typo` findings in `data/findings/civil-typos.json` with `PhLaw/Findings/CivilTypos.lean`. Record the 1950 effective date question as a `history` finding.

## Context

- Leads: Arts. 534, 574, 717 ("article" for "artifice"), 831 ("later"/"latter"), 1008, 1460 ("physical segregated"), 1783, 1998, 1841, 1865, 1810(3), Art. 1146 final period and item (1) "Upon injury". Details in `nodes/civil-edits/outcome.md` and the archived `civil-base` outcome (`git show 8ee5b81^:docs/roadmaps/v1/nodes/civil-base/outcome.md`).
- Style: `PhLaw/Findings/NircTypos.lean` and `data/findings/nirc-typos.json` ("second-copy checks").
- Third copies: any public as-enacted printing that `curl` can fetch, saved with `tools/survey.py civil fetch`. The Official Gazette, Chan Robles and the Senate library refuse automated access; do not use the browser.
- A lead settled as a source misprint whose true word is confirmed by two other copies may be fixed in `data/civil/corrections.json` (with `source`), then `tools/replay.py civil` and `tools/gen_lean.py civil` rerun. Otherwise it is a finding about the printed text, or a rejected lead.
- Effective date: Lara v. Del Rosario (1954) held 1950-08-30; dates debated before it were 1950-06-30, 1950-07-01 and 1950-08-31. Case law is a non-goal for findings: the finding states only what Art. 2 says and which dates its wording allows, with a `cite` of Art. 2 (1950 text).

## Acceptance

- [ ] Each lead is a finding, a correction, or rejected in `outcome.md` with the reason.
- [ ] Findings follow `finding-format`, with dated `cite`s.
- [ ] `tools/audit_axioms.py` and `tools/readme.py` rerun. Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`.

## Sizing

S: about a dozen leads and one small module.

## Notes for the worker

- 8 GB of RAM: one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
