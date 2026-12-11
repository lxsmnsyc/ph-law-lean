---
id: const-martial-law
title: Art. VII Sec. 18 has no cap on extensions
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

# Art. VII Sec. 18 has no cap on extensions

## Goal

Model the martial law and habeas corpus rules of Art. VII Sec. 18 as a state machine over days, and prove that the total length has no bound: any number of days is reachable by lawful extensions.

## Notes from the first draft

Written for a separate repo, before the plan merged into this one. Rename paths to `PhLaw/` and ids to `const.` when refining.

- [ ] `cite`s for every rule the model uses: "not exceeding sixty days", the 48-hour report, Congress revoking or extending, the 30-day Supreme Court review.
- [ ] Theorem: for every `n`, a lawful sequence of steps keeps martial law in force for more than `n` days.
- [ ] Theorem: the first proclamation alone never exceeds 60 days.
- [ ] `data/findings/martial-law.json` lists each claim, its kind (Lean) and its theorem name.
- Context for the README only, not modeled: Congress extended the 2017 Mindanao proclamation three times, and Lagman v. Medialdea (2017 and 2018) upheld it.
