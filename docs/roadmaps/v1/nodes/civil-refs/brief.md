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
  - on: civil-replay
    kind: hard
    why: findings read the replayed text and its history
---

# Civil Code references, fossils and reading findings

## Goal

Findings in `data/findings/civil-refs.json` with a Lean module: a computed check for "Article N" references whose target the Family Code or another law repealed, articles the survey found impliedly repealed, fossils left by the repeals, and the effectivity date question from `civil-base`. Wording only, no case law.
