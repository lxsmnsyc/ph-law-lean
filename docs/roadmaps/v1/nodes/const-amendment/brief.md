---
id: const-amendment
title: Art. XVII vote counts, joint or separate
status: todo
priority: later
type: feature
milestone: constitution
outline: true
size: M
depends_on:
  - on: constitution-text
    kind: hard
    why: needs the generated Constitution text
---

# Art. XVII vote counts, joint or separate

## Goal

Model the three ways to propose amendments in Art. XVII and prove what the unclear phrase "upon a vote of three-fourths of all its Members" allows under each reading.

## Notes from the first draft

Written for a separate repo, before the plan merged into this one. Rename paths to `PhLaw/` and ids to `const.` when refining.

- [ ] `cite`s for Sec. 1, Sec. 2 (12% of voters, 3% per district, once every five years), Sec. 3 and Sec. 4.
- [ ] Theorem: with the chamber sizes as parameters, a joint vote reaches three-fourths with zero Senators whenever House members are at least three-fourths of the total. Instantiate it with the current sizes (24 Senators, House size from the Ordinance and the latest apportionment law, stated as a parameter).
- [ ] Theorem: under separate voting, 7 Senators can block any proposal.
- [ ] Theorem comparing Sec. 1 (three-fourths) with Sec. 3 (two-thirds to call a convention).
- [ ] `data/findings/amendment.json` lists each claim, its kind and its theorem name.
- The House size is not fixed by the Constitution. Keep it a parameter, and use a named constant with a comment for the instantiated theorem.
