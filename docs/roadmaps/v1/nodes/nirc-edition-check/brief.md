---
id: nirc-edition-check
title: Check post-2021 NIRC sections against a newer consolidated edition
status: todo
priority: could
type: feature
milestone: tax
outline: true
size: M
added: 2026-12-12
depends_on:
  - on: nirc-history
    kind: hard
    why: compares the replayed text that the story lands
---

# Check post-2021 NIRC sections against a newer consolidated edition

## Goal

`nirc-replay` compared the replayed NIRC with the 2022 FAOLEX copy of the BIR edition, so it checks the text only up to 2021-12-10. The 89 sections changed later (RA 11976, 12023, 12066, 12214, 12253 and others) are not checked against any edition. Find a consolidated copy newer than 2025 (the BIR site loads its text through an API; an E-Library or other consolidated copy may do), save it with `SHA256SUMS`, and extend `tools/compare_nirc.py` to compare today's text with it, with the same causes.
