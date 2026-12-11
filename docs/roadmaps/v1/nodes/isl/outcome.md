# Outcome: isl

## Built

- `PhLaw/Isl.lean`, namespace `PhLaw.Isl`. Sec. 1 for RPC offenses: `maxRange prescribed aggravating mitigating` (span of `apply` result) and `minRange prescribed` (span of `lowerDegree prescribed`), `Sentence`, `Admits`. Sec. 2: `excluded`, `excludedPenalties`, `Offender`, `Bar`, `bars`, `Applies`.
- 12 `cite`s on Act No. 4103 Secs. 1 and 2 (`sec1_*`, `sec2_*`), all compile.
- Theorems: `minimum_range_below_maximum_range`, `apply_div_period`, `two_period_minimum_range_below_maximum_range` (theft and estafa shapes, for any circumstances), `rule5_minimum_range_covers_maximum_range`, `rule5_minimum_range_reaches_above_maximum`, `arrestoMayor_no_minimum`, `arrestoMayor_not_admitted`, `arrestoMayor_maximum_within_one_year`, `arrestoMayor_never_applies`, `two_period_lowerDegree_differs`, `excluded_iff`, `excludedPenalties_excluded`, `excluded_no_maxRange`, `applies_clean`, and `not_applies_*` for each other Sec. 2 clause.
- Worked examples (`example` blocks): homicide with one mitigating circumstance (Art. 249, reclusion temporal), theft (prision correccional in its minimum and medium periods), estafa (prision correccional maximum to prision mayor minimum).
- `data/findings/isl.json`: 8 findings.
- `docs/roadmaps/v1/contracts/penalty-model.change-request.md`: a two-period `lowerDegree` (Art. 61 rules 4 and 5). `PhLaw.lean` and `Audit.lean` regenerated.

## Deviations

- The brief says "the minimum never exceeds the maximum". `Admits` now requires it. The proved content is that the minimum range lies below the maximum range for reclusion temporal, prision mayor and prision correccional (`minimum_range_below_maximum_range`), and for the theft and estafa shapes. Rule 5 is the exception (`rule5_minimum_range_reaches_above_maximum`). Arresto mayor has no minimum (`arrestoMayor_no_minimum`).
- The minimum ranges for theft and estafa are the model's, not settled practice (Corpuz v. People, 2014). The cause is `lowerDegree` in `PhLaw/Penalty/`, not changed here; see the change request. Finding `isl-two-period-lower-degree-gap`.
- Theft and estafa penalties come from the 1930 shapes of Arts. 309 and 315. RA 10951 changed the peso amounts; the penalty shapes are assumed unchanged. Check them against today's text when `penalty-cites` lands. No peso amount is used.

## Reading choices

- Output is ranges. A sentence is admitted when the minimum is in the minimum range and the maximum in the maximum range. Sec. 1 does not require minimum below maximum, so `Admits` does not.
- Minimum range is the whole span of `lowerDegree` of the prescribed penalty, even when circumstances lower the maximum ("next lower to that prescribed", not to the result).
- "Life imprisonment" (Sec. 2) is read as reclusion perpetua. A prescribed pair "reclusion perpetua to death" is read as punished with death. Excluded by the prescribed penalty, not by the one imposed.
- Destierro, and any penalty including it, is banishment and not a prison sentence: no maximum range (a destierro result from rule 5) and no minimum range (arresto mayor, whose next lower penalty is destierro).
- Sec. 2 "punished with death or life imprisonment" is read as the prescribed penalty, not the one imposed.
- Rule 5: `apply` returns the whole lower degree, so the model's maximum range is all of it. The text says the period the court deems applicable.
- `Admits` requires minimum at most maximum. The text does not say so.
- Shapes `apply` leaves unchanged (two-period penalties; Art. 65 not modelled) give the whole prescribed span as the maximum range, an outer bound.
- "Does not exceed one year" is at most 360 days, per the model's day count.
- Sec. 2's "already sentenced by final judgment" is a flag; Sec. 5 is not modelled. Only offenses of the RPC are covered; the "other law" branch of Sec. 1 is not.
- `span` of arresto mayor in periods uses Art. 76 as printed (the minimum period starts at day 30), as in the penalty model.

## Stubs left

- None. Unproved: minimum at most maximum for penalties of one period spanning other shapes (for example prision mayor minimum and medium); only the whole-penalty, theft and estafa shapes are proved.

## Gotchas

- The findings quote only Act No. 4103. The RPC side (Art. 25 has no "life imprisonment") is not cited until `penalty-cites` puts the RPC in Lean.
- Candidates for the README gate: `isl-arresto-mayor-no-minimum`, `isl-rule5-minimum-range-covers-maximum`.

## Proposed learnings

- None.

## Verification

- `lake build`: passes. `uv run pytest -q`: 226 passed, 1 skipped. `bash tools/audit.sh`: ok (63 names, no extra axioms).
- `pytest` needs `lake build` first for the dump tests.

## Size

- Estimated M, actual M.
- Risk estimated medium, measured medium. The reading choices above are the legal risk.

## Landed

- On `main`, 2026-12-11. Change request to `penalty-model` accepted as node `penalty-two-period`.
