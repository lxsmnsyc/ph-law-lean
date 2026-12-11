---
id: penalty-two-period
title: Two-period next lower degree in the penalty model
status: active
priority: must
type: fix
milestone: v1
size: S
risk: medium
added: 2026-12-11
verify: lake build && bash tools/audit.sh
owns:
  - PhLaw/Penalty/**
  - PhLaw/Isl.lean
  - data/findings/penalty.json
  - data/findings/isl.json
  - docs/roadmaps/v1/contracts/penalty-model.md
depends_on:
  - on: isl
    kind: hard
    why: changes `lowerDegree`, which `isl` theorems use
---

# Two-period next lower degree in the penalty model

## Goal

Apply `docs/roadmaps/v1/contracts/penalty-model.change-request.md`: `lowerDegree` of a penalty that spans two periods returns the two periods below it (rungs `l + 1` to `l + 2`), per Art. 61 rules 4 and 5. Bump `penalty-model` to v3 with a changelog line.

## Acceptance

- [ ] Estafa (prision correccional maximum to prision mayor minimum) lowers to prision correccional minimum and medium. Theft (prision correccional minimum and medium) lowers to arresto mayor medium and maximum. Both are `example`s.
- [ ] Every theorem in `PhLaw/Penalty/` and `PhLaw/Isl.lean` still builds; restated ones are listed in `outcome.md`.
- [ ] `isl-two-period-lower-degree-gap` is dropped or restated, and the isl examples lose the "model's range" label.
- [ ] `bash tools/audit.sh` passes.
