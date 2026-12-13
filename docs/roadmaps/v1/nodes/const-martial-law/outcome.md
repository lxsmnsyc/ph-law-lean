# Outcome: const-martial-law

## Built

- `PhLaw/Const/MartialLaw.lean`: model of Art. VII Sec. 18, first paragraph. State `St` (`inForce`, `condition`, `reported`, `days`, `left`). Steps `Step`: `condition b`, `proclaim d`, `report`, `revoke majority`, `extend d initiative majority`, `tick`, `expire`. `step cap s x : Option St` (none = unlawful), `run cap`, `Lawful cap s xs`. `cap = none` is the wording; `some c` is an invented limit per extension.
- `PhLaw/Findings/ConstMartialLaw.lean`: 10 `cite`s and the finding theorems.
- `data/findings/const-martial-law.json`: 5 findings, category `model`, proof `lean`.
- `PhLaw.lean`, `Audit.lean`, `README.md`, `FINDINGS.md` regenerated.

## Model choices

- One proclamation kind: martial law and suspension of the writ have the same rules in the text, so no tag.
- One `condition` flag stands for "invasion or rebellion when public safety requires it" (proclaim) and "shall persist and public safety requires it" (extend). Who decides it is not modeled.
- Votes are flags (`majority`), initiative is a flag. Members are not counted.
- Report (48 h), convening (24 h), Supreme Court review (30 d) and the 3-day charge are duties, not stops. Only `report` is a step, and no step reads `reported`. Convening, review and 3-day charge are not modeled; they are cited only.
- A new proclamation after revocation or expiry is allowed (the text does not bar it), with the condition required again.
- `days` resets at each proclamation.

## Findings and theorems (all in `PhLaw.Findings.ConstMartialLaw`)

- `const-martial-law-first-proclamation-60`: `first_proclamation`. After one proclamation and only plain steps (no second proclamation, no extension), `days + left <= 60`.
- `const-martial-law-no-cap-on-extensions`: `no_cap` (for all n, a lawful sequence ends in force with `n < days`, one extension of n days, no report step) and `extension_conditions` (extend needs in force, initiative, majority, condition; adds any `d`).
- `const-martial-law-no-cap-with-sixty-day-extensions`: `no_cap_with_capped_extensions` (same with every extension at most 60, also lawful under the wording).
- `const-martial-law-revocation-needs-new-proclamation`: `revocation_stands` (after revoke, only `proclaim d` with `d <= 60` and condition restores) and `revoked_no_extension`.
- `const-martial-law-report-not-a-stop`: `no_cap` (witness has no `report` step), plus cites.

Model-level lemmas: `run_ticks`, `run_rounds`, `run_append`, `plain_bound`, `step_cap_mono`, `run_cap_mono`, `only_proclaim_restores`, `extend_any_length`.

## Deviations

None. No file outside the owned and shared paths was touched.

## Gotchas

- "Plain" in the 60-day theorem excludes proclamations and extensions: a second proclamation resets the count.
- No case law named; the statements describe the wording only.
