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
  - on: nirc-edits-a
    kind: hard
    why: replays the extracted edits
  - on: nirc-edits-b
    kind: hard
    why: replays the extracted edits
  - on: nirc-edits-c
    kind: hard
    why: replays the extracted edits
---

# Replay the NIRC history and compare with a consolidated text

## Goal

Run `tools/replay.py nirc` and `tools/gen_lean.py nirc` over every edit, so `PhLaw.nirc.replay_ok`, `history_ok` and `listed_ok` hold. Compare today's text with an unofficial consolidated edition (the BIR's annotated NIRC) and list every difference with its cause, as rpc's `replay` node did. The user sees the remaining differences (gate).
