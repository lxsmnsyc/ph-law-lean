---
id: isl
title: Indeterminate Sentence Law over the penalty model
status: active
priority: must
type: feature
milestone: v1
size: M
risk: medium
verify: lake build PhLaw.Isl
owns: [PhLaw/Isl.lean, data/findings/isl.json]
depends_on:
  - on: penalty-model
    kind: hard
    why: proofs unfold the penalty tables and functions
  - on: statutes
    kind: behavior
    via: lean-text-api
---

# Indeterminate Sentence Law over the penalty model

## Goal

Model Sec. 1 of Act No. 4103 for RPC offenses: the maximum from the penalty after circumstances, the minimum from the range of the penalty one degree lower. Cite the text and prove its properties.

## Acceptance

- [ ] Theorem: the minimum never exceeds the maximum.
- [ ] Theorem listing the penalties the law excludes under Sec. 2 (for example death and life imprisonment), with `cite`s.
- [ ] Worked examples as `example` blocks for three textbook cases (homicide with one mitigating, theft, estafa).
- [ ] `data/findings/isl.json` lists each claim.

## Sizing

M: one module on top of the frozen penalty model.
