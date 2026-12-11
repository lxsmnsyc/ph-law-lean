---
id: audit
title: Axiom audit over every theorem
status: active
priority: must
type: chore
milestone: v1
size: S
risk: low
verify: bash tools/audit.sh
owns: [Audit.lean, tools/audit_axioms.py]
depends_on:
  - on: scaffold
    kind: contract
    via: finding-format
---

# Axiom audit over every theorem

## Goal

`tools/audit_axioms.py` reads every name in `data/findings/*.json` (plus `PhLaw.rpc.replay_ok` when it exists), writes them into `Audit.lean` as `#print axioms` lines, runs it, and fails on any axiom other than `propext`, `Classical.choice` and `Quot.sound`. It runs at build time on whatever findings exist, so it does not wait for the finding nodes.

## Acceptance

- [ ] `bash tools/audit.sh` exits 0 on an empty `data/findings/`, and exits 1 when a listed scratch theorem uses `sorry`.

## Sizing

S: one Lean file, one script change.
