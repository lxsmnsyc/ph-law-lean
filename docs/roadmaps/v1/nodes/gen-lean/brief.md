---
id: gen-lean
title: Generate the history as Lean and prove the replay
status: active
priority: must
type: feature
milestone: v1
size: M
risk: medium
verify: lake build && uv run pytest -q tests/test_roundtrip.py
owns: [tools/gen_lean.py, PhLaw/Rpc/**, PhLaw/Rpc.lean, tests/test_roundtrip.py]
shared: [PhLaw.lean]
depends_on:
  - on: replay
    kind: hard
    why: generates from the final versions and edits
  - on: kernel
    kind: behavior
    via: lean-text-api
---

# Generate the history as Lean and prove the replay

## Goal

`tools/gen_lean.py` writes the 1930 text, every edit and every law as Lean, one module per Book and Title. A kernel theorem proves that replaying all edits from the 1930 text gives the latest version. Generated modules follow the contract's Generated form, so `lake exe dump rpc --at <date>` prints the text in force on a date.

## Acceptance

- [ ] Theorem `replay_ok` in `PhLaw/Rpc.lean`, proved without `native_decide`.
- [ ] `tests/test_roundtrip.py` compares `lake exe dump rpc --at <date>` with `data/rpc/versions/<date>.json` for every date.
- [ ] Every article in `data/rpc/amendments.json` is touched by an edit of the law that lists it (theorem or test).
- [ ] Re-running the generator gives the same bytes. `lake build` time is in `outcome.md`.

## Sizing

M: generator plus one proof, pattern set by the spike.
