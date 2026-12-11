# Log: penalty-two-period

- Branch reset to `main` at 17eaf0d.
- `lowerDegree` now checks the width of the given block: when its lightest rung is one below its heaviest (`l = h + 1`), the result is `ofRungs (l + 1) (l + 2)`. Other blocks keep the three-rung step.
- Edge: a two-period penalty whose lightest rung is 18 gives `ofRungs 19 20`, which is `none`. The old code also gave `none` there.
- `lowerDegree_lighter` and the scale theorems built with no change to their proofs.
- `lowerDegree_rule5_analogy_example` restated: prision mayor medium and maximum now lowers to prision mayor minimum and prision correccional maximum.
- Isl: minimum ranges for theft and estafa changed; `two_period_lowerDegree_differs` became `two_period_lowerDegree_matches_practice` (equalities instead of inequalities).
- Review fix: `indivPair` has rungs (0, 1) and matched the two-period test. Added `2 ≤ h`. Named the estafa and theft examples as theorems.
