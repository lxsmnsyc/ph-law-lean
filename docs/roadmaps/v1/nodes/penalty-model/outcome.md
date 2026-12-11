# Outcome: penalty-model

Phase 1 done. The `cite`s are not written yet; see "Cites to add".

## Built

- `PhLaw/Penalty/Basic.lean`: `Divisible`, `Indivisible`, `Period`, `Days`, `Penalty`, and the tables `range` (Art. 27), `period` (Art. 76), `scale1`, `scale2` (Art. 71) and `art70Scale` (Art. 70). All tables are reducible data.
- `PhLaw/Penalty/Degree.lean`: `lowerDegree` (Arts. 61 and 71), `apply` (Arts. 63 and 64), `threeFold`, `cap`, `perpetualService` (Art. 70).
- `PhLaw/Penalty/Theorems.lean`: the theorems below. `PhLaw/Penalty.lean` imports the three.
- `data/findings/penalty.json`: 8 findings, category `model`, proof `lean`, `quotes` empty in phase 1.

Day counting: 1 month = 30 days, 1 year = 360 days. A range "from 12 years and 1 day to 20 years" is the closed day interval [4321, 7200]. The 40-year cap is 14400 days. The README should state this.

## Today's text per article

- Art. 25: 1930 text (Act No. 3815). Not amended by RA 7659 or RA 10951 (every section heading read).
- Art. 27: RA 7659 (1993) Sec. 21, https://lawphil.net/statutes/repacts/ra1993/ra_7659_1993.html. Adds reclusion perpetua, 20 years and 1 day to 40 years.
- Art. 61: Commonwealth Act No. 217 (1936) Sec. 1. It replaces "scale prescribed in article 70" with "respective graduated scale prescribed in article 71".
- Art. 63, 64, 76: 1930 text, unamended.
- Art. 70: Commonwealth Act No. 217 Sec. 2. It adds the three-fold rule, the 40-year cap and "perpetual penalties computed at thirty years". The 1930 text in `data/rpc/versions/1932-01-01.json` has none of this.
- Art. 71: Commonwealth Act No. 217 Sec. 3. It is now "Graduated scales" with scales 1 and 2. The 1930 text is "Fine".
- CA 217 source: https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/29/15348 (Lawphil had no page at the usual path).
- Art. 26 (RA 10951 Sec. 2) is not modelled.

## Theorems (all in `PhLaw.Penalty`, file `PhLaw/Penalty/Theorems.lean`)

- Art. 76 tiling: `tiles_of_ne_arrestoMayor`, `periods_cover`, `periods_disjoint`.
- Counterexample: `arrestoMayor_period_outside_range`, `arrestoMayor_tiles_fails`, `arrestoMayor_other_joints`.
- `ranges_adjacent`, `range_destierro_eq_prisionCorreccional`.
- `lowerDegree_lighter`, `lowerDegree_follows_scale1`, `lowerDegree_follows_scale2`, `lowerDegree_rule5_analogy_example`, `lowerDegree_rule5_analogy_shape`, `lowerDegree_arrestoMayor_longer`, `lowerDegree_fine`.
- Art. 63: `art63_gap`, `applyPair_two_aggravating`, `apply_pair_none`, `apply_indiv`.
- Art. 64: `apply_div_equal`, `apply_div_aggravated`, `apply_div_mitigated`, `apply_div_rule5`, `apply_div_offset_not_rule5`, `apply_div_not_heavier`, `apply_spanning_example`, `art64_total` (against the rules as written).
- Art. 70: `threeFold_le_cap`, `threeFold_le_sum`, `threeFold_le_three_longest`, `threeFold_nil`, `threeFold_one_perpetual`, `threeFold_two_perpetual`, `threeFold_most_severe_readings`.
- `destierro_order_differs`.

## Findings

- Counterexample, Art. 76: the minimum period of arresto mayor is "From 1 to 2 months", one day before Art. 27's "one month and one day". The only gap is that day. The result does not depend on the month length. Candidate for `contradiction` or `typo` at the README gate.
- Lower degree is lower on the Art. 71 scale, not shorter: the degree below arresto mayor is destierro, which is longer (`lowerDegree_arrestoMayor_longer`).
- Art. 63 has no rule for two or more aggravating circumstances with no mitigating one. Art. 64 has no such gap.
- Art. 70's scale puts destierro below arresto menor. Art. 71 scale 1 puts it above.
- Reclusion perpetua is indivisible in Art. 63 and Art. 71, has a 20-year-and-1-day to 40-year range in Art. 27, and counts as 30 years in Art. 70.

## Cites to add

Quote text is the 1930 reading unless the article is marked amended.

- Art. 25 (definitions of the penalty classes): "Reclusion perpetua,", "Reclusion temporal,", "Prision mayor.", "Prision correccional,", "Arresto mayor,", "Destierro.", "Arresto menor,", "Public censure.", "Fine, and".
- Art. 27 (`range`; today's text): "The penalty of reclusion temporal shall be from twelve years and one day to twenty years.", "shall be from six years and one day to twelve years", "shall be from six months and one day to six years", "shall be from one month and one day to six months", "shall be from one day to thirty days".
- Art. 27 (reclusion perpetua, for the finding): "The penalty of reclusion perpetua shall be from twenty years and one day to forty years."
- Art. 61 (`lowerDegree`; today's text): "the penalty next lower in degree shall be that immediately following that indivisible penalty in the respective graduated scale prescribed in article seventy-one of this Code", "the penalty next lower in degree shall be composed of the period immediately following the minimum prescribed".
- Art. 63 (`apply`, `applyPair`): "it shall be applied by the courts regardless of any mitigating or aggravating circumstances", "When in the commission of the deed there is present only one aggravating circumstance, the greater penalty shall be applied.", "When there are neither mitigating nor aggravating circumstances in the commission of the deed, the lesser penalty shall be applied."
- Art. 64 (`applyDiv`): "they shall impose the penalty prescribed by law in its medium period", "they shall impose the penalty in its minimum period", "they shall impose the penalty in its maximum period", "the court shall reasonably offset those of one class against the other according to their relative weight", "the court shall impose the penalty next lower to that prescribed by law", "the courts shall not impose a greater penalty than that prescribed by law, in its maximum period".
- Art. 70 (`threeFold`, `art70Scale`; today's text): "the maximum duration of the convict's sentence shall not be more than threefold the length of time corresponding to the most severe of the penalties imposed upon him", "Such maximum period shall in no case exceed forty years.", "the duration of perpetual penalties (pena perpetua) shall be computed at thirty years", and the scale from "Death," to "Public censure".
- Art. 71 (`scale1`, `scale2`; today's text): "SCALE NO. 1" through "10. Fine.", "SCALE NO. 2" through "5. Fine."
- Art. 76 (`period`): the five table rows, each as one quote, for example "From 1 to 2 months." for the minimum period of arresto mayor.

The Art. 70 and Art. 71 texts of CA 217 and the Art. 27 text of RA 7659 come from the edits the other nodes build; the quotes above are from those laws.

## Deviations

- `Penalty` has extra constructors (`spanning`, `indivPair`, `censure`, `perpetualAbsoluteDisqualification`, `temporaryAbsoluteDisqualification`, `suspension`). Scale 1 needs public censure, scale 2 needs the disqualifications, Art. 61 needs blocks across two penalties, Art. 63 needs a pair. See `contracts/penalty-model.change-request.md`.
- `scale1` and `scale2` end with `fine 0`: the pesos of a fine are not part of a scale.
- `lowerDegree` of a fine is `none`: Art. 75 (fines) is not modelled. `apply` returns other shapes unchanged: Arts. 65, 66, 75 and 77 are not modelled.
- `apply` offsets aggravating and mitigating circumstances by number. The text says "relative weight".
- Art. 61 rules 2 to 4 are modelled by one rung-block rule; a penalty of one or two indivisible penalties plus the maximum period of a divisible one has no constructor.
- `threeFold` reads "most severe" as longest, since its input is durations only. `threeFoldAround` takes the severest length as a parameter. For arresto mayor (6 months) plus destierro (6 years) the scale reading caps the total at 18 months and the length reading gives 6 years and 6 months (`threeFold_most_severe_readings`).
- `lowerDegree` of two periods of one penalty (for example prision mayor medium and maximum) is Art. 61 rule 5 by analogy, not rule 4 (which names periods of different penalties). The rule 4 pattern is applied by the model. The same holds for a single maximum period (`lowerDegree_rule5_analogy_*`).
- `apply` handles three periods of one penalty (`div`) and three periods across two penalties (`spanning` of exactly three rungs). Art. 64's "three different penalties, each one of which forms a period" (Art. 77) has no constructor, so it is not modelled. Other shapes are returned unchanged.
- Rule 5 of Art. 64 is applied only when no aggravating circumstance is present. After an offset, remaining mitigating circumstances give the minimum period (`apply_div_offset_not_rule5`).
- `period` is the table as printed, including the one-day overreach for arresto mayor.

## Stubs left

- No `cite`s. The orchestrator resumes this node when the RPC text is in Lean.

## Gotchas

- `isl` must wildcard-match `Penalty`.
- `PhLaw/Penalty/Theorems.lean` avoids `split_ifs` and `by_contra` (Mathlib tactics).
- Findings have empty `quotes` until the `cite`s exist. `tools/audit.sh` runs the axiom check on every name in `data/findings/penalty.json`.

## Verification

- `lake build`, `uv run pytest -q`, `bash tools/audit.sh`: see the final report of the worker.

## Size

- Estimated M, actual M.
- Risk estimated medium, measured medium. The model is sound, but the legal reading choices (offset by count, longest as most severe) may need the maintainer's view.

## Landed

- Phase 1 (model and theorems) landed as commit `7e1abaa`, 2026-12-11. The `cite`s moved to node `penalty-cites`.
