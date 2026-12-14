---
id: family-legitime
title: Legitimes under the Family Code
status: done
spent: 96754
priority: could
type: feature
milestone: civil
size: S
risk: low
added: 2026-12-14
verify: lake build PhLaw.Family.Legitime PhLawTest.FamilyLegitime
owns:
  - PhLaw/Family/Legitime.lean
  - PhLawTest/FamilyLegitime.lean
shared:
  - PhLaw.lean
  - Audit.lean
  - README.md
depends_on:
  - on: build-speed
    kind: hard
    why: one node at a time; builds after the memory work lands
---

# Legitimes under the Family Code

## Goal

Build `contracts/family-legitime-model.md` once the user approves its design: `PhLaw/Family/Legitime.lean` with the proved properties it lists, and tests in `PhLawTest/FamilyLegitime.lean`.

## Context

- The Civil model: `PhLaw/Civil/Legitime.lean` and `contracts/succession-model.md` (v2). Do not change it. Import it.
- Art. 176's sentence: today's Family Code text, `data/family/versions/2013-06-15.json`.
- Related findings: `family-art176-vs-civil-895` and `family-art176-civil-sentence-dropped` in `data/findings/family-refs.json`.

## Acceptance

- [ ] The Interface as written, with every listed theorem.
- [ ] A test for each Design example, and for the empty and the cut cases.
- [ ] README: the legitime bullet names the Family Code model.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
