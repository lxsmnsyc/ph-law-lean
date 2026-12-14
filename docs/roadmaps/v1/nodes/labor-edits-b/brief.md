---
id: labor-edits-b
title: Labor Code edits, 1986 to today, and the replayed history
status: todo
priority: should
type: feature
milestone: labor
outline: true
size: M
added: 2026-12-15
depends_on:
  - on: labor-edits-a
    kind: hard
    why: continues the replay from the last version of 1986
---

# Labor Code edits, 1986 to today, and the replayed history

## Goal

Write the edits for EO 47 to RA 11360 (23 laws, about 120 changes), replay to today's text, prove it in Lean, and compare today's text with Lawphil's consolidated copy, explaining every difference. Add the README `labor-history` block and remove the `labor` skip from `tests/test_instrument.py`.

## Notes from labor-survey (decided 2026-12-14)

- EO 126 Sec. 19(c) changes the ECC's composition in Art. 176 without naming the article; the Lawphil page marks Art. 176 "as amended by Section 19 [c], Executive Order No. 126". Treat it as `176 amend` and add the entry to `data/labor/amendments.json` with that evidence.
- PD 1391 raises the NLRC from seven to ten members and names no article. It stays out of the edits as an implied change; `labor-refs` takes it as a lead.
- PD 570-A Sec. 18's repeal of old Art. 81 has no id in the pre-2015 numbering; settle it when the base is parsed.
