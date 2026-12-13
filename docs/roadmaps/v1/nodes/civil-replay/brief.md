---
id: civil-replay
title: Replay the Civil Code history and compare with a consolidated text
status: todo
priority: should
type: feature
milestone: civil
outline: true
size: M
gate: true
added: 2026-12-13
depends_on:
  - on: civil-edits
    kind: hard
    why: replays the extracted edits
---

# Replay the Civil Code history and compare with a consolidated text

## Goal

Run `tools/replay.py civil` and `tools/gen_lean.py civil` over every edit, so `PhLaw.civil.replay_ok`, `history_ok` and `listed_ok` hold. Compare today's text with an unofficial consolidated edition and list every difference with its cause. The user sees the remaining differences (gate).
