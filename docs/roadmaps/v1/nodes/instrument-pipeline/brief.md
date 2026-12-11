---
id: instrument-pipeline
title: One history pipeline for any instrument
status: todo
priority: later
type: feature
milestone: tax
outline: true
size: L
added: 2026-12-12
depends_on:
  - on: gen-lean
    kind: hard
    why: generalizes the tools gen-lean finished
---

# One history pipeline for any instrument

## Goal

The survey, extract, replay and generator tools in `tools/` read `data/rpc/` by name. Make them take an instrument id, so a new code with amendment history is a data folder plus a run, as `GOAL.md` promises. Acceptance when refined: rerunning the pipeline for `rpc` regenerates every committed RPC file byte for byte, and one small second instrument goes through it end to end.
