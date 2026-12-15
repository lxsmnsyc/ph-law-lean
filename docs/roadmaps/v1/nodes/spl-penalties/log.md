# Log: spl-penalties

- Read brief, contract, Penalty and Isl modules, spl-text and spl-refs outcomes.
- Model: `PhLaw/Spl/Model.lean` (types, `higherDegree`, `islRange`, `islExcluded`, `barredByRa9346`). Contract's `Term` and `Fine` could not hold several clauses; additions in `contracts/spl-penalty-model.change-request.md`.
- `section` is a Lean keyword: the field is `«section»`.
- Clauses written by a script (kept out of the repo) that checks each quote against the latest text before writing the `cite`: 36 RA 9165, 14 RA 10175, 2 BP 22, 2 RA 3019, 7 PD 1612, 13 RA 9262 = 74. Review added two the first pass missed: RA 9165 Sec. 91 third paragraph and Sec. 98 (minor offender), 76 in all.
- Not clauses: "maximum penalty ... shall be imposed" (selects an end of a modeled clause), referrals ("in accordance with the RPC", "punished under Section nine", "punished as a fence"), rehabilitation as first-offense penalty (RA 9165 Sec. 15). Listed in `PhLaw/Spl/Clauses.lean`.
- `higherDegree` first version searched blocks heaviest first and returned odd answers (arresto mayor lifted to a block starting in reclusion temporal): `lowerDegree` is not injective. Fixed by searching whole penalties of both scales first.
- Gotcha: an old script of another node's, `gen.py` in the shared scratchpad, was run by mistake and rewrote `data/ra10175/amendments.json`. Restored with `git checkout` before any commit.
- Findings: 12, in `data/findings/spl-penalties.json`, proved in `PhLaw/Findings/SplPenalties.lean`.
