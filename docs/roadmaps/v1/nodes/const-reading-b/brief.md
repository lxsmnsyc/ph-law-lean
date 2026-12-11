---
id: const-reading-b
title: Reading findings, Articles X to XVIII and the Ordinance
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

# Reading findings, Articles X to XVIII and the Ordinance

## Goal

Read every section of the Articles X to XVIII and the Ordinance and list the places where two rules in force cannot both be followed as written, broken references, offices or bodies named that no longer exist, and typos in the source text.

## Notes from the first draft

Written for a separate repo, before the plan merged into this one. Rename paths to `PhLaw/` and ids to `const.` when refining.

- [ ] `data/findings/reading-b.json`: one entry per finding with kind (contradiction, reference, fossil, typo), the sections, a one-sentence statement, and the exact quotes.
- [ ] Every quote is a `cite` in `PhConst/Findings/ReadingB.lean`.
- [ ] Each entry is marked Read, or Lean when a theorem proves more than the presence of the quotes.
- [ ] Rejected candidates are listed in `outcome.md` with the reason, so the other reading node and the README do not repeat them.
- A finding needs two quotes that conflict as written, or one quote with a fact the text itself proves. Do not use case law as evidence.
- Art. XVII and Art. VII Sec. 18 belong to the `amendment` and `martial-law` nodes. Art. XVIII spent provisions belong to `sunsets`. Skip them unless a finding involves another Article.
