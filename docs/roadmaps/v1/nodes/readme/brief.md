---
id: readme
title: README with the findings
status: active
priority: must
type: docs
gate: true
milestone: v1
size: M
risk: low
owns: [README.md, tools/readme.py]
depends_on:
  - on: audit
    kind: hard
    why: the README lists its findings
  - on: penalty-model
    kind: hard
    why: the README lists its findings
  - on: isl
    kind: hard
    why: the README lists its findings
  - on: fossils
    kind: hard
    why: the README lists its findings
  - on: reading-book1
    kind: hard
    why: the README lists its findings
  - on: reading-book2a
    kind: hard
    why: the README lists its findings
  - on: reading-book2b
    kind: hard
    why: the README lists its findings
---

# README with the findings

## Goal

Write `README.md` with findings first (fossils, contradictions, penalty model results, history), then how it works, how to run it, limits and sources. Tables and numbers are generated from `data/` by `tools/readme.py`.

## Acceptance

- [ ] Every finding in `data/findings/*.json` appears once, with kind and a link to its Lean file.
- [ ] Limits section: no lawyer reviewed the readings, case law is not modeled, the English text is used and the Spanish text is not, the consolidated history is rebuilt from amending laws and is not official.
- [ ] `python3 ~/.claude/plugins/cache/lxsmnsyc-agent-skills/agent-skills/0.32.1/skills/plain-writing/scripts/check_prose.py README.md` reports no errors.

## Sizing

M: one generator, one long document.

## Notes for the worker

- `history` may finish after this node. `tools/readme.py` must pick up any new file in `data/findings/` when run again.
