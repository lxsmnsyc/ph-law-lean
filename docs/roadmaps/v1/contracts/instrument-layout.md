---
name: instrument-layout
version: 3
status: frozen
audience: public
approved: 2026-12-12
defined_by: instrument-pipeline
---

# Contract: instrument-layout

## Purpose

How an instrument with amendment history is stored and run through the pipeline, so a new code (the NIRC first) is a data folder plus commands, with no change to `PhLaw/Kernel/` or the tools. Defined by `instrument-pipeline`. Used by `tax-code` and every later code milestone.

## Design

- **Usage**:

  ```bash
  # A new instrument: write its config and base text, list its amending laws, add edits.
  uv run python tools/survey.py nirc fetch ra10963 https://lawphil.net/...
  uv run python tools/replay.py nirc          # data/nirc/versions/<date>.json, one per date
  uv run python tools/gen_lean.py nirc        # PhLaw/Nirc/..., namespace PhLaw.nirc
  uv run python tools/gen_lean.py nirc --check
  uv run python tools/gen_root.py
  ```

  ```lean
  cite tax_rate : nirc.sec24 at 2026-01-01 says "..."
  #history nirc.sec24
  theorem PhLaw.nirc.replay_ok : ...     -- same three theorems as rpc
  ```

- **Items**:
  - `data/<id>/instrument.json`: `id`, `title`, `unit` (`"Article"` or `"Section"`, the word the law uses), `base` (`law`, `effective`, `source`), and `groups`: the Book, Title or Chapter ranges that become one Lean module each, each `{module, from, to, title?}`; `title` is the module's header comment. This holds what `tools/gen_lean.py` now hard-codes in `TITLES` for `rpc`.
  - `data/<id>/amendments.json`: the `amendment-list` contract, unchanged.
  - `data/<id>/edits/**/<law>.json`: the `edit-format` contract, unchanged. The key stays `"article"` for every unit. Subfolders are allowed (`rpc` keeps `pre/` and `post/`). Every edit here carries full text: none is `partial`.
  - `data/<id>/printed/**/<law>.json`: optional. An amending law's sections as the law prints them, in `edit-format`, including `partial` edits with `x x x` lines. Kept as evidence for the full-text edits in `edits/`. `tools/replay.py` and `tools/gen_lean.py` never read it.
  - `data/<id>/versions/<date>.json`: written by `tools/replay.py <id>`.
  - `data/<id>/sources/` (or `data/<id>/sources/laws/` when that folder exists, as in `rpc`): saved pages with `SHA256SUMS`, written by `tools/survey.py <id> fetch`.
  - `tools/survey.py`, `tools/replay.py` and `tools/gen_lean.py` take the instrument id as their first argument. They read every path from it, and nothing about `rpc` is in their code.
  - Lean names: `PhLaw.<id>.<unit prefix><n>` (`rpc.art266A`, `nirc.sec24`), module folder `PhLaw/<Id>/`, and the three theorems `replay_ok`, `history_ok` and `listed_ok` in `PhLaw.<id>`. The replay model (`Edit`, `replay`, `checkSteps`) moves to `PhLaw/Kernel/Replay.lean` (namespace `PhLaw`), so every instrument shares it.
  - When the instrument also keeps a one-version `data/<id>/text.json` (`act4103`), its `Provision`s keep `PhLaw.<id>.<prefix><n>`; the history goes to `PhLaw.<id>.history.<prefix><n>` and registers as `<id>.history`. A new instrument has no `text.json`.
- **Follows**: the `rpc` pipeline as built in `gen-lean`. Only the hard-coded paths and the `TITLES` table become data.
- **Why each part exists**: `instrument.json` holds the facts that differ between codes (the unit word, the base law, the module split). The other files keep their current contracts, so `rpc` data does not change.
- **Left out**:
  - Extractors. Each code's amending laws are worded differently, so `tools/extract_pre1986.py` and `tools/extract_post1986.py` stay specific to `rpc`. A new instrument writes its edits with its own extractor or by hand, as long as they meet `edit-format`.
  - Instruments with no history (`const`, `ra9346`, `ra9344`) keep `data/<id>/text.json` and their current tools.

## Interface

`data/<id>/instrument.json` (example; the worker checks the dates against the laws' effectivity clauses):

```json
{ "id": "act4103", "title": "Indeterminate Sentence Law", "unit": "Section",
  "base": { "law": "act4103", "effective": "1933-12-05", "source": "sources/act4103.html" },
  "groups": [ { "module": "Main", "from": "1", "to": "12" } ] }
```

## Behavior

- Rerunning `replay.py rpc` and `gen_lean.py rpc` writes every committed `rpc` file byte for byte.
- `act4103` goes through the pipeline as the second instrument: base text of 1933, amended by Act No. 4225 (1935) and RA 4203 (1965). Its existing Lean names (`PhLaw.act4103.sec1` and so on) keep compiling, and its history is `PhLaw.act4103.history.*`, so `isl` and its findings do not change.
- A dated version of `act4103` before its latest date may differ from today's text only where the amending laws changed it.

## Contract tests

`tests/test_instrument.py`: every `data/*/instrument.json` validates, and `gen_lean.py <id> --check` passes for each instrument that has one.

## Changes

- v1: initial.
- v2: optional `groups[].title`, the `<id>.history` namespace for instruments that also keep `text.json`, and the `sources/laws/` fallback. From the `instrument-pipeline` change request, accepted by the user on 2026-12-12.
- v3: optional `data/<id>/printed/` for as-printed fragments; `edits/` holds full text only. Added for the NIRC, whose amending laws often print part of a section with "x x x". Approved by the user on 2026-12-12.
