---
id: penalty-model
title: Penalty scale, periods, degrees and the three-fold rule
status: active
priority: must
type: feature
milestone: v1
size: M
risk: medium
verify: lake build PhLaw.Penalty
owns: [PhLaw/Penalty/**, PhLaw/Penalty.lean, data/findings/penalty.json]
provides: [penalty-model]
depends_on:
  - on: kernel
    kind: behavior
    via: lean-text-api
  - on: gen-lean
    kind: behavior
    via: lean-text-api
---

# Penalty scale, periods, degrees and the three-fold rule

## Goal

Build the `penalty-model` contract from Arts. 25, 27, 61, 64, 70, 71 and 76 as in force today, cite the text each definition models, and prove its basic properties.

## Acceptance

- [ ] Theorem: for each divisible penalty, the three periods of Art. 76 cover its Art. 27 range with no gap and no overlap. A counterexample is a finding, not a failure.
- [ ] Theorem: `lowerDegree` never gives a heavier penalty.
- [ ] Theorem: Art. 64 with equal aggravating and mitigating counts gives the medium period.
- [ ] Theorem: `threeFold` never exceeds the Art. 70 cap.
- [ ] Each definition has `cite`s of the article text it models.
- [ ] `data/findings/penalty.json` lists each claim, its kind and its theorem name.

## Sizing

M: one model, several short proofs.

## Notes for the worker

- Write the functions first against `PhLawTest/Stub.lean`. Add the `cite`s once `gen-lean` is done.
