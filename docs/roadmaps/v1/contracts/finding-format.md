---
name: finding-format
version: 1
status: frozen
audience: internal
defined_by: scaffold
---

# Contract: finding-format

## Purpose

One shape for `data/findings/*.json`. Written by `penalty-model`, `isl`, `fossils`, `history` and the reading nodes. Read by `tools/audit.sh` and `tools/readme.py`.

## Interface

```json
{ "findings": [
  { "id": "death-text-vs-ra9346",
    "instrument": ["rpc", "ra9346"],
    "category": "fossil",
    "proof": "lean",
    "statement": "One plain sentence.",
    "articles": ["rpc.art114", "ra9346.sec1"],
    "names": ["PhLaw.Findings.Fossils.death_in_force_count"],
    "file": "PhLaw/Findings/Fossils.lean",
    "quotes": [ { "article": "rpc.art114", "at": "2026-01-01", "text": "..." } ] }
] }
```

## Behavior

- `category` is one of `contradiction`, `reference`, `typo`, `fossil`, `model`, `history`.
- `proof` is `lean` when a theorem proves more than the presence of the quotes, otherwise `read`.
- `names` are fully qualified Lean names of the theorems and `cite`s. `tools/audit.sh` prints their axioms.
- `at` is omitted for one-version instruments.
- `id` is unique across all files.

## Contract tests

`tests/test_findings.py` (written by `scaffold`): schema, unique ids, `file` exists.

## Changes

- v1: initial.
