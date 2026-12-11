---
id: kernel
title: "Dated text, cite, #quote and #history"
status: active
priority: must
type: feature
milestone: v1
size: M
risk: medium
verify: lake build PhLawTest
owns: [PhLaw/Kernel/**, PhLaw/Kernel.lean, PhLaw/Dump.lean, PhLawTest/**, spike/**]
shared: [PhLaw.lean]
provides: [lean-text-api]
depends_on:
  - on: kernel-spike
    kind: hard
    why: the encoding choice decides every type in this node
---

# Dated text, cite, #quote and #history

## Goal

Build the `lean-text-api` contract with the encoding chosen in `kernel-spike`: `Date`, `Article` with history, `ContainsAt`, the `text!`, `date!`, `article`, `provision` and `register_instrument` forms, the `cite` command in both forms, `#quote`, `#history`, and `lake exe dump`.

## Acceptance

- [ ] `PhLawTest/Stub.lean` defines Art. 12 (two versions) and Art. 266-A (one version) by hand, in the generated form from the contract.
- [ ] `lake exe dump stub --at 2026-01-01` prints the JSON shape from the contract.
- [ ] `PhLawTest/Cite.lean`: true quotes compile. A mutated quote, a wrong date, and `is repealed` on a live article each fail with the article id and date in the message (`#guard_msgs`).
- [ ] The measured time for one `cite` is in `outcome.md`. The orchestrator copies it into the contract.
- [ ] `spike/` is deleted.

## Sizing

M: elaborators for three commands, pattern known after the spike.

## Notes for the worker

- The proof term must not depend on `@[implemented_by]` or `unsafe` code. Search helpers may only give the elaborator a hint that the kernel rechecks.
