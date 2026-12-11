# Outcome: penalty-two-period

## Built

- `PhLaw/Penalty/Degree.lean`: `lowerDegree` of a penalty of two periods returns the two periods below it (rungs `l + 1` to `l + 2`), per Art. 61 rule 4 and rule 5 by analogy. Whole divisible penalties and single periods keep the three-period block. Indivisible penalties keep the one-rung step. A pair of indivisible penalties (rungs 0 to 1) is excluded from the two-period test by `2 ≤ h`. So "reclusion perpetua to death" still lowers to the whole of reclusion temporal (rule 1).
- `PhLaw/Penalty/Theorems.lean`: new `lowerDegree_two_periods` (any block with `toRungs p = some (h, h + 1)`, `2 ≤ h` and `h + 3 ≤ 19` lowers to `ofRungs (h + 2) (h + 3)`). New `lowerDegree_indivPair_rule1`. Two named theorems, `lowerDegree_rule4_estafa` and `lowerDegree_rule5_theft`. Estafa (prision correccional maximum to prision mayor minimum) lowers to prision correccional minimum and medium. Theft (prision correccional minimum and medium) lowers to arresto mayor medium and maximum.
- `contracts/penalty-model.md`: v3, with a changelog line.
- `data/findings/isl.json`: `isl-two-period-lower-degree-gap` restated as `isl-two-period-lower-degree` (the minimum range matches settled practice). `data/findings/penalty.json`: the four new theorems added to `penalty-lower-degree-lighter`.
- `Audit.lean` regenerated.

## Proof

- base: on `main` (17eaf0d), `PhLaw.Isl.two_period_lowerDegree_differs` proves the estafa and theft minimum ranges differ from practice.
- branch: `PhLaw.Isl.two_period_lowerDegree_matches_practice` proves they are equal to practice, by `decide`.

## Restated theorems

- `PhLaw.Penalty.lowerDegree_rule5_analogy_example`: prision mayor medium and maximum now lowers to `.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .maximum)` (was three periods down to prision correccional medium).
- `PhLaw.Isl.two_period_lowerDegree_differs` renamed `two_period_lowerDegree_matches_practice`; `≠` became `=`.
- `PhLaw.Isl.two_period_minimum_range_below_maximum_range`: same statement. Its internal range facts changed (theft minimum from 2 months and 1 day, estafa from 6 months and 1 day).
- Isl worked examples for theft and estafa: new minimum ranges, "model's range" label dropped.
- All other theorems in `PhLaw/Penalty/` and `PhLaw/Isl.lean` build unchanged.

## Deviations

- The finding id changed from `isl-two-period-lower-degree-gap` to `isl-two-period-lower-degree`, since it no longer states a gap. No test or doc outside the roadmap referenced the old id.

## Uses of `lowerDegree`

- `PhLaw/Isl.lean` `minRange`: affected for two-period prescribed penalties only (theft, estafa). Theorems on `.div` shapes (`minimum_range_below_maximum_range`, `rule5_*`, `arrestoMayor_*`) are unchanged.
- `PhLaw/Penalty/Degree.lean` `applyBlock` (Art. 64 rule 5): not affected. Its `self` is `.div` or a three-rung `.spanning`, never two periods.
- `PhLaw/Penalty/Theorems.lean`: `lowerDegree_lighter` and the scale theorems are general and still hold. `apply_div_rule5` and `apply_div_not_heavier` use `.div` only.
- Arts. 68, 69 and 71 privileged-mitigation paths: no code calls `lowerDegree` for them. They are not modelled.

## Stubs left

- None.

## Gotchas

- Arresto menor medium and maximum (rungs 17 to 18) lowers to `none` on purpose. Rung 19 is arresto menor minimum and rung 20 is censure, which form no one penalty of the model. The `lowerDegree` doc block says so. The old code also gave `none`.
- `docs/roadmaps/v1/nodes/isl/outcome.md` still says the theft and estafa minimum ranges are the model's. It is a past record. The orchestrator may want a note.

## Proposed learnings

- None.

## Verification

- `lake build`: passes (89 jobs).
- `uv run pytest -q`: 287 passed.
- `bash tools/audit.sh`: ok, 70 names use only `Classical.choice`, `Quot.sound`, `propext`.

## Size

- Estimated S, actual S.
- Risk estimated medium, measured low. The change is one branch in `lowerDegree`; every proof outside the two-period cases built unchanged.
