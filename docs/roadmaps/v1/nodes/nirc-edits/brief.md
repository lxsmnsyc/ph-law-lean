---
id: nirc-edits
title: Extract the edits of every NIRC amending law
status: dropped
priority: should
type: feature
milestone: tax
outline: true
size: L
added: 2026-12-12
depends_on:
  - on: nirc-survey
    kind: hard
    why: extracts the laws the survey lists, after the user has seen the list
  - on: nirc-base
    kind: hard
    why: edits name sections of the parsed base text
---

# Extract the edits of every NIRC amending law

## Goal

Write `data/nirc/edits/<law>.json` for every law in `data/nirc/amendments.json`. TRAIN (RA 10963) and CREATE (RA 11534) each rewrite dozens of sections, so split by era when refined (for example laws before TRAIN, and TRAIN onward).

## Dropped

2026-12-12: split into nirc-edits-a, nirc-edits-b and nirc-edits-c under story nirc-history.
