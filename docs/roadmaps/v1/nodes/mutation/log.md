# Log: mutation

- Baseline cold `lake build` (main 6a4e13f, `.lake` absent): 3m43s real, 1m04s user, 2m21s sys. The machine was swapping (8 GB, a browser open), so real time is noisy; user time is the better number.
- First design: replay each mutant's changed step from `endState` and compare with the original step's result (`same`). Measured: 163 date mutants alone took 15 s user, 39 s sys, 2.5 GB. The step of RA 10951 (index 71, 97 edits) is 90% of the cost: a replay costs a 379-article state per edit. Four kinds would take about 60 s user. Dead end.
- Grouping mutants by step, so the original step replays once, did not help: the cost is in the mutant replays.
- Final design: a witness per mutant instead of a replay (see `PhLawTest/Mutation/Core.lean`). Lemmas: `apply_get`, `replay_append`, `replay_untouched`, `replay_written`, `hint_sound`, `mutant_rejected`, `rejected_of`. The kernel checks about 920 witnesses in about 10 s user for the whole of `PhLawTest/Mutation.lean`.
- `tools/gen_mutation.py` proposes the witnesses and classifies each mutant with its own Python replay. The kernel does not trust the hints: `<kind>_proved` makes it check them.
- Swap: all 210 adjacent swaps are equivalent. No step edits one article twice (checked by `test_no_step_edits_one_article_twice`), so edits of a step commute. The kernel does not prove the equivalence; Python simulation does.
- `Edit.value` and `Edit.flip` are defined in `PhLawTest/Mutation/Core.lean` as `PhLaw.rpc.Edit.*` (`_root_` names), because `Replay.lean` belongs to `gen-lean`.
- `decide +kernel` on `rfl` for `stepLaws_eq` takes under 1 s.
