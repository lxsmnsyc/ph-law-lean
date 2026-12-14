---
id: refs-check
title: Prove every reference in today's text resolves
status: done
spent: 324391
priority: should
type: feature
milestone: integrity
size: M
risk: medium
added: 2026-12-14
verify: lake build PhLaw.Refs && uv run pytest -q tests/test_refs_check.py
owns:
  - PhLaw/Kernel/Ref.lean
  - PhLaw/Refs.lean
  - PhLaw/Refs/**
  - tools/gen_refs.py
  - tests/test_refs_check.py
  - data/refs/**
  - data/findings/refs-check.json
  - PhLaw/Findings/RefsCheck.lean
shared:
  - PhLaw.lean
  - Audit.lean
  - README.md
  - FINDINGS.md
  - tools/audit_axioms.py
depends_on:
  - on: numbering-proofs
    kind: hard
    why: same generated root files; one node at a time
---

# Prove every reference in today's text resolves

## Goal

Read every reference in today's text of every instrument, and prove in Lean that each one resolves. A reference is "Article N", "Sec. N", "this Code", or "Article N of the Civil Code". It resolves when the cited unit exists in today's text and has text. A reference that does not resolve becomes a finding, unless an existing finding already covers it.

## Context

- Prior art: lean-ph-law (https://github.com/aaronher1030-glitch/lean-ph-law) proves 1,493 references sound on a date, 90 of them across instruments. Read for ideas only; write the code from scratch.
- Existing reference findings: `data/findings/civil-refs.json`, `nirc-refs.json`, `family-refs.json`, `fossils.json`, and the Constitution's `tools/const_refs.py`. Do not duplicate them. Link each reference that fails to the finding that covers it.
- Kernel: a `Ref` type with source unit, target instrument and target unit. A decidable `Ref.ok` on today's text. Generated per-instrument lists, proved by `decide +kernel`. References that fail are listed apart, each with the finding that covers it, and a theorem proves each one fails.
- Resolution across instruments: Civil Code mentions in the Family Code and the RPC, and Constitution mentions. Mentions of a law that is not an instrument here (for example "Republic Act No. 7610") are counted and listed, not proved.
- Mentions in words ("article seventy-one") and relative ones ("the preceding article") are out of scope. Count them in `outcome.md`.
- Measure the build cost it adds as CPU and peak RSS per module (`/usr/bin/time -l lake env lean <file> -o /dev/null`). Keep each module near 1 GB or less. The build-speed and heavy-modules outcomes (archived; `git log --all -- docs/roadmaps/v1/nodes/heavy-modules/outcome.md`) explain how: `List.rec`/`Nat.rec` helpers proved equal to the plain definition, string ids parsed once, and big lists proved in slices.
- Add the new theorems to the axiom audit in `tools/audit_axioms.py`, as `numbering_theorems` does for `PhLaw/Numbering`.

## Acceptance

- [ ] Every reference the reader finds is either proved to resolve or listed as failing with a linked finding.
- [ ] A pytest checks that the generated lists match the reader's output and that a mutated reference fails the build.
- [ ] New failures are findings in `refs-check.json` (`reference` category, Lean proof).
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: one reader, one kernel module, generated proofs for eight instruments.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
