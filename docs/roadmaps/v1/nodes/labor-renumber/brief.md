---
id: labor-renumber
title: Map the Labor Code's 2015 renumbering
status: todo
priority: should
type: feature
milestone: labor
outline: true
size: S
added: 2026-12-14
depends_on:
  - on: labor-edits-b
    kind: hard
    why: needs today's text and ids
---

# Map the Labor Code's 2015 renumbering

## Goal

Record DOLE Department Advisory No. 1, s. 2015 (made under RA 10151 Sec. 5) as an old-to-new article map in `data/labor/renumbering.json`, saved with its source. Prove in Lean that the map is one-to-one over today's articles and covers each of them. References in the code itself, and in other instruments here (RPC, NIRC, Civil Code, Family Code, RA 9344), that use old numbers are read by the new number, and the ones that now point at a different article are candidate findings.
