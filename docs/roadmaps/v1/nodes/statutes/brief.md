---
id: statutes
title: RA 9346, RA 9344 and Act No. 4103 as Lean texts
status: active
priority: must
type: feature
milestone: v1
size: M
risk: low
verify: lake build PhLaw.Statutes && uv run pytest -q tests/test_statutes.py
owns: [tools/statutes.py, data/ra9346/**, data/ra9344/**, data/act4103/**, PhLaw/Statutes/**, PhLaw/Statutes.lean, tests/test_statutes.py]
shared: [PhLaw.lean]
depends_on:
  - on: kernel
    kind: behavior
    via: lean-text-api
---

# RA 9346, RA 9344 and Act No. 4103 as Lean texts

## Goal

Fetch, hash and encode three outside laws, one constant per section, with prefixes `ra9346`, `ra9344` and `act4103`. Use the texts in force today: RA 9344 as amended by RA 10630, and Act No. 4103 as amended by Act No. 4225 and RA 4203.

## Acceptance

- [ ] `data/<id>/text.json` with source URL and SHA-256 per law. Sections in order.
- [ ] `tests/test_statutes.py` round-trips each law through `lake exe dump <id>`.
- [ ] `outcome.md` says how the amended versions of RA 9344 and Act No. 4103 were built.

## Sizing

M: three small laws, reuses the kernel.

## Notes for the worker

- These laws have one version each in this repo. No history.
