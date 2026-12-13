---
id: civil-edits
title: Extract the edits of every Civil Code amending law
status: todo
priority: should
type: feature
milestone: civil
outline: true
size: L
added: 2026-12-13
depends_on:
  - on: civil-survey
    kind: hard
    why: extracts the laws the approved survey lists
  - on: civil-base
    kind: hard
    why: edits apply to the parsed base text and its article ids
---

# Extract the edits of every Civil Code amending law

## Goal

Write `data/civil/edits/<law>.json` for every law in `data/civil/amendments.json`, in `edit-format`, full text only (as-printed fragments go to `data/civil/printed/`). Most Family Code changes are repeals. Split into several nodes by date range if the survey lists many laws.
