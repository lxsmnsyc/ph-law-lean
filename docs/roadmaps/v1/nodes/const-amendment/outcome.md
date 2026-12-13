# Outcome: const-amendment

## Built

- `PhLaw/Const/Amendment.lean`: model. `reaches` (three-fourths `3*total ≤ 4*votes`, two-thirds `2*total ≤ 3*votes`, majority `total < 2*votes`), `passesJoint` (`vs+vh` of `s+h`), `passesSeparate` (each House), `senateNamed = 24`, `houseNamed = 250`, Sec. 2 petition (`District`, `twelvePercent`, `threePercentEach`, `petitionOk`, `Spaced` years), Sec. 4 window (`plebiscitePlace`, `windowDays`).
- `PhLaw/Findings/ConstAmendment.lean`: 12 `cite`s and restated theorems.
- `data/findings/const-amendment.json`: 8 findings. README.md and FINDINGS.md regenerated; `PhLaw.lean` and `Audit.lean` regenerated.

## Model choices

- Abstentions and absences count as not in favor. "All its Members" is the full body size (`s`, `h` or `s+h`). No vacancies.
- Both readings are given, neither chosen. Revision and amendment are not told apart.
- House size is a parameter. 250 is only the number the text names ("not more than ... unless otherwise fixed by law"). No later number is used. The instances say so.
- Sec. 2: total registered voters is the sum over districts. Signers are not checked to be at most registered voters. Five-year rule is on whole years (y1 ≥ r+5, gaps ≥ 5). Sec. 4: window ends included, days are numbers. Votes cast at the plebiscite are not modeled.

## Findings and theorems (all in `PhLaw.Findings.ConstAmendment`)

- `const-amendment-vote-phrase-two-readings` (read): cites `sec1_three_fourths`, `sec3_two_thirds`, `jointly_art7`, `senate_size`, `house_size`.
- `const-amendment-joint-zero-senators`: `joint_zero_senators` (3(s+h) ≤ 4h gives pass with 0 Senators, all House), `joint_zero_senators_iff` (iff 3s ≤ h).
- `const-amendment-joint-named-sizes`: `joint_named_sizes` (24, 250, 0 Senators yes, 250 House yes passes).
- `const-amendment-separate-seven-senators-block`: `separate_seven_block` (≥ 7 Senators not in favor block, any h, vs, vh), `separate_six_do_not_block`.
- `const-amendment-two-thirds-not-three-fourths`: `joint_three_fourths_two_thirds`, `separate_three_fourths_two_thirds` (all sizes), `joint_two_thirds_only` (183 House votes), `separate_two_thirds_only` (16 Senators, 167 House) at named sizes.
- `const-amendment-initiative-percentages`: `petition_ok_iff`, `three_each_not_twelve`, `twelve_not_three_each`.
- `const-amendment-initiative-five-years`: `five_years_after_ratification`, `five_years_count`.
- `const-amendment-plebiscite-window`: `plebiscite_window_31`, `plebiscite_window_days`.

## Deviations

None. Unused-in-findings but proved in `PhLaw/Const/Amendment.lean`: `reaches_two_thirds_majority` (two-thirds implies majority when total > 0).

## Gotchas

- `reaches t votes total`: votes come first.
- The brief's 3(s+h) ≤ 4h condition equals 3s ≤ h.
- Full check: `lake build && uv run pytest -q && bash tools/audit.sh` passes (1688 passed, 7 skipped; 580 names, standard axioms only).
