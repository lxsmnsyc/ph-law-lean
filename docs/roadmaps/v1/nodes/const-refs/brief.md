---
id: const-refs
title: Internal cross-references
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

# Internal cross-references

## Goal

Extract every reference inside the text ("Section 5 of this Article", "Article VI") into `data/references.json`, resolve each to a provision id, and prove in Lean that each resolved target exists.

## Notes from the first draft

Written for a separate repo, before the plan merged into this one. Rename paths to `PhLaw/` and ids to `const.` when refining.

- [ ] `data/references.json` lists the source id, the quoted reference and the target id or `null`.
- [ ] Unresolved references are listed in `outcome.md` with a reason.
- [ ] `PhConst/Refs.lean` proves each source quote with `cite` and each target exists in `all`.
