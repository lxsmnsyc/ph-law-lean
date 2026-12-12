---
id: nirc-tax-model
title: Income tax tables as Lean functions
status: todo
priority: should
type: feature
milestone: tax
outline: true
size: M
added: 2026-12-12
depends_on:
  - on: nirc-history
    kind: hard
    why: models the tables of each dated version, which must be final
---

# Income tax tables as Lean functions

## Goal

The individual income tax tables (Sec. 24) of each version as computable Lean functions, each cited against its text, with proved properties: tax is continuous at every bracket edge, never decreases as income rises, and how TRAIN and its 2023 step changed the tax at each income. Needs a public design (`tax-model`) approved by the user first.
