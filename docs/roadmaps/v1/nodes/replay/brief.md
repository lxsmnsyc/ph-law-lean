---
id: replay
title: Rebuild every dated version
status: active
priority: must
type: feature
gate: true
milestone: v1
size: M
risk: medium
verify: uv run pytest -q tests/test_replay.py
owns: [tools/replay.py, tools/compare.py, data/rpc/versions/**, data/rpc/compare.json, tests/test_replay.py, data/rpc/edits/**, data/rpc/corrections.json]
depends_on:
  - on: corpus-base
    kind: hard
    why: replays from the parsed 1930 text
  - on: edits-pre1986
    kind: hard
    why: replays these edits
  - on: edits-post1986
    kind: hard
    why: replays these edits
---

# Rebuild every dated version

## Goal

Apply the edits in `effective` order to the 1930 text and write one `data/rpc/versions/<date>.json` per date. Compare the latest version with an unofficial consolidated edition and list every difference in `data/rpc/compare.json`.

## Acceptance

- [ ] `tests/test_replay.py`: every edit applies (a `replace` hits an existing article, an `insert` a new id, a `replace` on a repealed article restores it), and replay is deterministic.
- [ ] `data/rpc/compare.json` lists each article whose text differs from the consolidated edition, with both texts and a cause: missing law, extraction error, OCR, or the consolidated edition is wrong.
- [ ] Every difference caused by our data is fixed upstream in `data/rpc/edits/` or `data/rpc/corrections.json`, with the fix noted in `outcome.md`.
- [ ] The user has seen the remaining differences (gate).

## Sizing

M: replay is simple, the comparison needs judgment.
