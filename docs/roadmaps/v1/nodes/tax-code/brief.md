---
id: tax-code
title: National Internal Revenue Code
status: todo
priority: later
type: feature
milestone: tax
outline: true
size: XL
depends_on:
  - on: instrument-pipeline
    kind: hard
    why: adds the instrument through the shared pipeline
---

# National Internal Revenue Code

## Goal

Add the NIRC (RA 8424 of 1997 and its amendments, including TRAIN, RA 10963, and CREATE, RA 11534) as instrument `nirc`, with history. Tax rates and brackets are a natural fit for computable Lean functions with proved properties (for example, that a bracket table is continuous at its edges, or that a rate change lowers the tax for every income). Findings follow the RPC pattern: fossils, references, typos, and contradictions with the Constitution's rule on uniform and equitable taxation (Art. VI Sec. 28).
