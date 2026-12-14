---
id: labor-edits
title: Labor Code edits and replayed history
status: todo
priority: should
type: feature
milestone: labor
outline: true
size: L
added: 2026-12-14
depends_on:
  - on: labor-base
    kind: hard
    why: edits apply to the base text
  - on: labor-renumber
    kind: hard
    why: one node at a time
---

# Labor Code edits and replayed history

## Goal

Extract the edits of every law in `data/labor/amendments.json` into `data/labor/edits/`, replay them in Lean from the base to today, and compare today's text with a consolidated copy, as the civil and family edits nodes did. Split into two nodes by date when refined if the survey lists more than about 30 laws.
