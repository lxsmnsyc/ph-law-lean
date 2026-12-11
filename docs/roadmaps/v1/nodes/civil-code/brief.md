---
id: civil-code
title: Civil Code
status: todo
priority: later
type: feature
milestone: civil
outline: true
size: XL
added: 2026-12-12
depends_on:
  - on: instrument-pipeline
    kind: hard
    why: adds the instrument through the shared pipeline
---

# Civil Code

## Goal

Add the Civil Code (RA 386 of 1950) as instrument `civil`, with history. The Family Code repealed much of Book I, so findings include Civil Code articles that other laws still cite after their repeal. Succession shares (legitimes) are a candidate for computable Lean functions with proved properties, such as shares summing to the whole estate.
