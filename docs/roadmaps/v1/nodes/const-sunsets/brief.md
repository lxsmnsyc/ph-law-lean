---
id: const-sunsets
title: Spent and transitory provisions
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

# Spent and transitory provisions

## Goal

Classify every section of Art. XVIII, and any other section with a dated or one-time rule, as spent, live or partly spent. Count the words and the share of the full text that is spent.

## Notes from the first draft

Written for a separate repo, before the plan merged into this one. Rename paths to `PhLaw/` and ids to `const.` when refining.

- [ ] `data/sunsets.json` lists each classified section with its status, the event that spent it, and the quoted words that show it.
- [ ] Each quote is a `cite` in `PhConst/Cases/Sunsets.lean`.
- [ ] A theorem computes the spent word count and share from the Lean text, not from Python.
- [ ] `data/findings/sunsets.json` lists each claim with its kind.
- Candidates outside Art. XVIII: Art. VI Sec. 5(2) (sectoral seats "for three consecutive terms after the ratification"), Art. X Sec. 18 (organic acts for the autonomous regions within 18 months).
- A section that names a past date is not spent by that fact alone. Say what rule it still sets.
