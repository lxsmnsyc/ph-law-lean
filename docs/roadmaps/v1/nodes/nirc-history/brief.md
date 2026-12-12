---
id: nirc-history
title: NIRC with its full amendment history
status: active
priority: should
type: story
milestone: tax
size: L
risk: medium
added: 2026-12-12
verify: uv run pytest -q tests/test_instrument.py tests/test_nirc_survey.py
depends_on:
  - on: nirc-base
    kind: hard
    why: the history replays from the parsed 1997 text
---

# NIRC with its full amendment history

## Goal

The NIRC goes through the instrument pipeline with every amending law, so `PhLaw.nirc.replay_ok`, `history_ok` and `listed_ok` hold and today's text is compared with a consolidated edition. The parts do not stand alone: a list of laws without edits, or edits without a replay, breaks `tests/test_instrument.py`. So they land together, on branch `feat/nirc-history`.

## Children

- `nirc-survey`: the list of laws (gate passed 2026-12-12).
- `nirc-edits-a`, `nirc-edits-b`, `nirc-edits-c`: the edits, by era, in parallel.
- `nirc-replay`: the replay, the Lean theorems, the comparison (gate).

## Acceptance

- [ ] Every child is done on `feat/nirc-history`.
- [ ] Full check passes on the story branch: `lake build && uv run pytest -q && bash tools/audit.sh`.
