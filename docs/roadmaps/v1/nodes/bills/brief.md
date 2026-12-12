---
id: bills
title: Proposed amendments checked against the text
status: done
priority: could
type: feature
milestone: v1
size: M
risk: low
spent: 350000
verify: uv run pytest -q tests/test_bill.py
owns:
  - tools/bill.py
  - data/rpc/bills/**
  - PhLaw/Bills/**
  - tests/test_bill.py
shared:
  - PhLaw.lean
  - README.md
provides: [bill-format]
depends_on:
  - on: gen-lean
    kind: hard
    why: needs the full generated text and history, not the stub
  - on: instrument-pipeline
    kind: hard
    why: reuses tools/replay.py and the replay model, which instrument-pipeline changes and moves
---

# Proposed amendments checked against the text

## Goal

`tools/bill.py` applies a proposed amendment (a bill file) to today's text of the Revised Penal Code and reports whether it applies, which references it breaks, and which penalties it changes, as the `bill-format` contract says. `--lean` writes a kernel-checked theorem that the bill applies.

## Context

- Design: `contracts/bill-format.md`. It is a public contract; build exactly its Design and Interface.
- Reuse the apply logic of `tools/replay.py` instead of writing a second one. Import it; do not copy it.
- Penalty names come from `PhLaw/Penalty/Basic.lean` (contract `penalty-model`).
- The Lean replay model is in `PhLaw/Kernel/Replay.lean` after `instrument-pipeline`. Read its outcome for the new `tools/replay.py` interface (it takes an instrument id).

## Acceptance

- [ ] At least two example bills in `data/rpc/bills/`: one that applies cleanly and changes a penalty, one that repeals an article another article cites.
- [ ] `tools/bill.py` prints the three report parts and exits as the contract says.
- [ ] `--lean` writes `PhLaw/Bills/<Id>.lean`, and its theorem builds by `decide +kernel` with only the standard axioms.
- [ ] `README.md` has a short section on how to check a bill.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: one tool, two example bills, one test file. The outline said L; the design leaves out effects through other articles, which was the large part.

## Notes for the worker

- Reference matching: articles are cited as "Article 248", "Art. 248", "Articles 248 and 249", "Article 266-A". Test the regex against the whole latest version and list the misses in `log.md`.
- Example bills must be clearly marked as examples, not real bills, in their `title`.
