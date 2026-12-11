---
id: history
title: Timeline findings across versions
status: active
priority: should
type: feature
milestone: v1
size: M
risk: low
verify: lake build PhLaw.Findings.History
owns: [PhLaw/Findings/History.lean, data/findings/history.json]
depends_on:
  - on: gen-lean
    kind: hard
    why: needs the full generated text and history, not the stub
---

# Timeline findings across versions

## Goal

Prove timeline facts with dated `cite`s: articles changed most often, the death penalty's removal from text and restoration (RA 7659), Art. 202 (vagrancy) before and after RA 10158, rape moving from Art. 335 to Art. 266-A (RA 8353), and the age of consent before and after RA 11648.

- Repeal without revival: Art. 81 still carries RA 8177's lethal injection wording although RA 9346 repealed RA 8177, and Art. 125 carried PD 1404's text from 1986-11-10 until EO 191 revived it on 1987-06-10. See the amendments-survey outcome.

## Acceptance

- [ ] Each fact is a theorem over two or more dates.
- [ ] `data/findings/history.json` lists each claim.

## Sizing

M: one module.
