---
id: civil-succession
title: Legitimes as Lean functions
status: done
spent: 405000
priority: should
type: feature
milestone: civil
size: M
risk: low
added: 2026-12-13
verify: lake build PhLaw.Civil.Legitime PhLaw.Findings.CivilLegitime && uv run pytest -q tests/test_findings.py
owns:
  - PhLaw/Civil/Legitime.lean
  - PhLaw/Findings/CivilLegitime.lean
  - PhLawTest/CivilLegitime.lean
  - data/findings/civil-legitime.json
shared:
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
depends_on:
  - on: civil-edits
    kind: hard
    why: cites the legitime articles as in force today
  - on: civil-refs
    kind: hard
    why: same generated files; one node at a time
---

# Legitimes as Lean functions

## Goal

Build `contracts/succession-model.md` exactly: the legitimes of a legitimate decedent's compulsory heirs under Civil Code Arts. 888 to 901, as a computable Lean function in `PhLaw/Civil/Legitime.lean`, each fraction cited against its article, with the proved properties the contract lists and the `model` finding in `data/findings/civil-legitime.json`.

## Context

- Contract: `contracts/succession-model.md` (public, approved by the user). Build its Interface and Design; add no public field or function it does not list.
- Style: `PhLaw/Nirc/IncomeTax.lean` (cited reducible data, `decide +kernel` proofs) and `PhLaw/Penalty/`.
- Text: `PhLaw.civil.art888` and the rest, version 2018-08-17. Generated modules under `PhLaw/Civil/` are not yours: `Legitime.lean` is a new hand-written module beside them. Check that `tools/gen_lean.py civil --check` still passes (it must not delete or flag your file).

## Acceptance

- [ ] `legitimes` matches the contract's examples; a test file checks at least one case per article 888 to 901.
- [ ] Every property in the contract is a theorem, with the bound (all counts, or up to 20 per class) stated in its docstring.
- [ ] The `model` finding validates against `finding-format`.
- [ ] `tools/audit_axioms.py` and `tools/readme.py` rerun. Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`.

## Sizing

M: one model module, one findings module.

## Notes for the worker

- 8 GB of RAM: one `lake build` at a time, in the foreground. `decide +kernel` over 21^3 x 2 x 2 cases may be slow; measure, and lower the bound with a change request if it does not fit.
- Never bypass the commit hooks.
