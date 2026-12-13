---
id: civil-refs
title: Civil Code references, fossils and reading findings
status: todo
priority: should
type: feature
milestone: civil
outline: true
size: M
added: 2026-12-13
depends_on:
  - on: civil-edits
    kind: hard
    why: findings read the replayed text and its history
---

# Civil Code references, fossils and reading findings

## Goal

Findings in `data/findings/civil-refs.json` with a Lean module: a computed check for "Article N" references whose target the Family Code or another law repealed, articles the survey found impliedly repealed, fossils left by the repeals, and the effectivity date question from `civil-base`. Wording only, no case law.

## Leads from the review of civil-edits

- Typo leads, both copies agree but the accepted text differs: Art. 717 "some article or fraud" (accepted: "artifice"), Art. 1460 "physical segregated" (accepted: "physically"). A third copy is needed before a correction.
- Art. 831: "later wills" (Lawphil) against "latter wills" (Corpus Juris). Unclear; either reading fits.
- The other leads are in `nodes/civil-edits/outcome.md` and in the archived outcomes of `civil-survey` and `civil-base`: `git show 8ee5b81^:docs/roadmaps/v1/nodes/civil-survey/outcome.md` (same path for `civil-base`).
