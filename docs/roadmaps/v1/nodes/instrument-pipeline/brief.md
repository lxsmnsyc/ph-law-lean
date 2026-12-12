---
id: instrument-pipeline
title: One history pipeline for any instrument
status: done
priority: should
type: refactor
milestone: tax
size: L
risk: medium
spent: 290000
added: 2026-12-12
verify: uv run python tools/gen_lean.py rpc --check && uv run python tools/gen_lean.py act4103 --check && uv run pytest -q tests/test_instrument.py
owns:
  - tools/survey.py
  - tools/replay.py
  - tools/gen_lean.py
  - tools/statutes.py
  - PhLaw/Kernel/Replay.lean
  - PhLaw/Rpc/Replay.lean
  - PhLaw/Rpc.lean
  - PhLaw/Rpc/**
  - PhLaw/Statutes/Act4103.lean
  - PhLaw/Act4103/**
  - PhLaw/Act4103.lean
  - data/rpc/instrument.json
  - data/act4103/**
  - tests/test_instrument.py
  - tests/test_replay.py
  - tests/test_roundtrip.py
  - tests/test_statutes.py
shared:
  - PhLaw.lean
  - Audit.lean
  - tools/audit_axioms.py
  - PhLaw/Kernel.lean
provides: [instrument-layout]
depends_on:
  - on: gen-lean
    kind: hard
    why: generalizes the tools gen-lean finished
---

# One history pipeline for any instrument

## Goal

`tools/survey.py`, `tools/replay.py` and `tools/gen_lean.py` read `data/rpc/` by name. Make them take an instrument id and read the facts that differ between codes from `data/<id>/instrument.json`, as the `instrument-layout` contract says. Prove it two ways: the `rpc` files regenerate byte for byte, and `act4103` goes through the pipeline as a second instrument with its own history.

## Context

- Design: `contracts/instrument-layout.md`. It is a public contract; build exactly its Design and Interface.
- Read `nodes/gen-lean/outcome.md` for how the `rpc` generator works. `TITLES` in `tools/gen_lean.py` becomes `groups` in `data/rpc/instrument.json`.
- `PhLaw/Rpc/Replay.lean` holds the replay model (`Edit`, `replay`, `Step`, `stateAt`, `checkSteps`, `touchesAll`). Move it to `PhLaw/Kernel/Replay.lean` under `namespace PhLaw`, so every instrument uses it.
- `act4103` today is one version in `data/act4103/text.json`, written by `tools/statutes.py`, encoded in `PhLaw/Statutes/Act4103.lean`, and used by `PhLaw/Isl.lean` and `data/findings/isl.json`. Its saved pages already include Act No. 4225 and RA 4203 (`data/act4103/source.json`).
- Source: the `instrument-pipeline` outline and GOAL.md, Repo layout ("Adding an instrument adds a folder, a generator run and a Lean namespace").

## Acceptance

- [ ] `uv run python tools/replay.py rpc` and `uv run python tools/gen_lean.py rpc` leave `git status` clean on the `rpc` data and Lean files, apart from the move of the replay model.
- [ ] No path or name specific to `rpc` remains in `tools/survey.py`, `tools/replay.py` or `tools/gen_lean.py` (grep for `rpc` and `3815`).
- [ ] `act4103` has `instrument.json`, `amendments.json` (Act No. 4225, RA 4203), edits, and one version per date. `PhLaw.act4103.replay_ok`, `history_ok` and `listed_ok` hold.
- [ ] Every Lean name that `PhLaw/Isl.lean` and `data/findings/isl.json` use still compiles, and `act4103`'s latest version equals today's `data/act4103/text.json` content.
- [ ] The new theorems are in the audit.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

L: touches the generator, the replay tool, the Lean replay model and one existing instrument. Each part is mechanical, but they must land together to keep the byte-for-byte check.

## Notes for the worker

- Do the `rpc` refactor first and commit it with the byte-for-byte check passing, then add `act4103`.
- Check the effective dates of Act No. 4103, Act No. 4225 and RA 4203 against their effectivity clauses in the saved pages.
- If `text.json` and the pipeline's latest version cannot both stay, keep the Lean names stable and let `tools/statutes.py` read the pipeline's output. Record it under Deviations.
- `tests/test_roundtrip.py` takes about 110 s. Run long builds and the full `pytest` in the foreground.
- Do not touch `PhLawTest/Mutation*` or `tools/gen_mutation.py` (node `mutation`). If the replay model's move breaks them, fix their imports only and record it.
