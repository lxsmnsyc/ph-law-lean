---
id: build-speed
title: Cut the peak memory of the Lean build
status: done
spent: 282508
priority: should
type: refactor
milestone: integrity
size: M
risk: medium
added: 2026-12-14
owns:
  - tools/gen_lean.py
  - PhLaw/Kernel/**
  - lakefile.toml
shared:
  - PhLaw/Rpc.lean
  - PhLaw/Nirc.lean
  - PhLaw/Civil.lean
  - PhLaw/Family.lean
  - PhLaw/Rpc/**
  - PhLaw/Nirc/**
  - PhLaw/Civil/**
  - PhLaw/Family/**
  - PhLaw/Findings/**
  - PhLawTest/**
depends_on: []
---

# Cut the peak memory of the Lean build

## Goal

A cold `lake build` on an 8 GB Mac finishes without paging. The way there is to lower the peak RAM of the heaviest modules from about 3 GB to under about 1.5 GB, with no weaker proof. Every theorem and `cite` keeps its statement.

## Measurements (2026-12-14, Apple M2, 8 GB, warm dependencies, one module at a time)

| module | wall | CPU | peak RAM |
|---|---:|---:|---:|
| `PhLaw/Nirc.lean` | 19 s | 9 s | 2.8 GB |
| `PhLaw/Civil.lean` | 562 s | 27 s | 3.2 GB |
| `PhLaw/Rpc.lean` | 29 s | 15 s | 2.9 GB |
| `PhLaw/Findings/NircTax.lean` | 7 s | 0.5 s | 1.3 GB |
| `PhLaw/Findings/ConstReadingA.lean` | 0.9 s | 0.4 s | 1.3 GB |

- A cold `lake build` of 427 jobs was stopped after 31 minutes at job 384. Swap reached 10 GB, and four Lean processes had used about 1.5 min of CPU each.
- The compute is small. The time goes to paging: Lake runs one job per core (8), and each heavy module needs about 3 GB.
- Finding modules load at about 1.3 GB from imports alone.
- Measure with `/usr/bin/time -l lake env lean <file> -o /dev/null`, one module at a time. Report CPU and peak RSS, not wall time, which depends on what else is open.

## Leads

- What holds about 3 GB in the replay modules (`PhLaw/<Id>.lean`): the `checkSteps` kernel evaluation holding whole states, the imported version data, or the elaborator. Profile before changing anything (perf-pass method).
- Finding modules import the whole history to cite one date. Importing only what a finding cites may cut the 1.3 GB floor.
- Can Lake's job count be lowered (`lake --help` shows no `-j`)? Check the Lake version in use.

## Acceptance

- [ ] Peak RSS of each of the five modules above measured before and after, in `outcome.md`.
- [ ] No theorem, `cite` or finding statement weakened. The audit and the findings tests pass unchanged.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
