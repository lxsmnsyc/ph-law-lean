---
id: numbering-proofs
title: Prove every instrument's numbering has no gap and no duplicate
status: done
spent: 143199
priority: should
type: feature
milestone: integrity
size: S
risk: low
added: 2026-12-14
verify: lake build PhLaw.Numbering && uv run pytest -q tests/test_numbering.py
owns:
  - PhLaw/Kernel/Numbering.lean
  - PhLaw/Numbering.lean
  - PhLaw/Numbering/**
  - tools/gen_numbering.py
  - tests/test_numbering.py
shared:
  - PhLaw.lean
  - Audit.lean
  - README.md
depends_on:
  - on: family-refs
    kind: hard
    why: same generated root files; one node at a time
---

# Prove every instrument's numbering has no gap and no duplicate

## Goal

For every instrument, and for every dated version of the ones with history, a Lean theorem proves that the unit ids run as the instrument numbers them: no gap, no duplicate, and in order. A missed or doubled article then fails `lake build`, not only a pytest.

## Context

- Prior art: lean-ph-law (https://github.com/aaronher1030-glitch/lean-ph-law) builds an `Index` per numbered series whose construction is the check. Read for ideas only; write the code from scratch.
- Instruments: `rpc`, `nirc`, `civil`, `family`, `const`, `ra9346`, `ra9344`, `act4103`. Each numbers its units its own way. Examples: suffixed articles like `266-A`, NIRC sections like `22`, `24`, `32-A`, and the Constitution's Article and Section pairs. The kernel function takes the expected numbering from data. The rule is "next integer, or the same integer with the next letter suffix". Each instrument's exceptions are listed in `tools/gen_numbering.py` with the reason, and the outcome names them.
- A repealed unit with no text keeps its number, so it is not a gap.
- Proofs by `decide +kernel` on the generated lists, as the replay theorems do. Measure the build time it adds and report it.
- Change nothing in `tools/gen_lean.py` or the existing kernel modules. Add a new kernel module and a new generator.

## Acceptance

- [ ] One theorem per instrument version, generated, built by `lake build`.
- [ ] A pytest mutates one list (drop a unit, duplicate a unit) and shows the generated theorem fails.
- [ ] Every exception to the numbering rule is listed with its reason.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
