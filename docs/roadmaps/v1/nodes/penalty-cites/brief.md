---
id: penalty-cites
title: Cite the article text behind the penalty model
status: active
priority: must
type: feature
milestone: v1
size: S
risk: low
added: 2026-12-11
verify: lake build PhLaw.Penalty && bash tools/audit.sh
owns:
  - PhLaw/Penalty/Cites.lean
  - data/findings/penalty.json
depends_on:
  - on: gen-lean
    kind: hard
    why: the cites need the RPC text with history in Lean
  - on: penalty-model
    kind: hard
    why: adds cites to the finished model
---

# Cite the article text behind the penalty model

## Goal

Add a dated `cite` for each quote listed under "Cites to add" in the `penalty-model` outcome, and fill `quotes` and `names` in `data/findings/penalty.json` with them. Split from `penalty-model` so `isl` can start on the finished model.

## Acceptance

- [ ] Every "Cites to add" quote is a `cite` against `rpc.art<N>` at a date when that text is in force.
- [ ] Every finding in `data/findings/penalty.json` has non-empty `quotes`, and `bash tools/audit.sh` passes.
- [ ] A quote that the RPC history does not contain is reported in `outcome.md`, not dropped.

## Sizing

S: one Lean file and one JSON update.
