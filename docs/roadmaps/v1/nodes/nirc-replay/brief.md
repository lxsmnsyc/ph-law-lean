---
id: nirc-replay
title: Replay the NIRC history and compare with a consolidated text
status: todo
priority: should
type: feature
milestone: tax
outline: true
size: M
gate: true
added: 2026-12-12
story: nirc-history
depends_on:
  - on: nirc-merge
    kind: hard
    why: replays the full-text edits it writes
---

# Replay the NIRC history and compare with a consolidated text

## Goal

Run `tools/replay.py nirc` and `tools/gen_lean.py nirc` over every edit, so `PhLaw.nirc.replay_ok`, `history_ok` and `listed_ok` hold. Compare today's text with an unofficial consolidated edition (the BIR's annotated NIRC) and list every difference with its cause, as rpc's `replay` node did. The user sees the remaining differences (gate).

## Notes for refinement

- CREATE (RA 11534) renumbers old Secs. 291 and 292. Proposal: they become Secs. 312 and 313. `instrument.json` group Title14 must widen to 291 to 311 (or to 313).
- RA 11256's effective date may be 2019-07-02 instead of 2019-03-29; check its effectivity clause.
- RA 11346 and RA 12253 rename chapters and titles. The data has no place for group titles by date; decide here or leave as a finding.
