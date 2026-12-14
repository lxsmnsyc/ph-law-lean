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

## Notes from labor-survey (decided 2026-12-14)

- EO 126 Sec. 19(c) changes the ECC's composition in Art. 176 without naming the article; the Lawphil page marks Art. 176 "as amended by Section 19 [c], Executive Order No. 126". Treat it as `176 amend` and add the entry to `data/labor/amendments.json` with that evidence.
- PD 1391 raises the NLRC from seven to ten members and names no article. It stays out of the edits as an implied change; `labor-refs` takes it as a lead.
- PD 570-A Sec. 18's repeal of old Art. 81 has no id in the pre-2015 numbering; settle it when the base is parsed.
