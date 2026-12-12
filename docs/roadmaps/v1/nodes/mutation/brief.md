---
id: mutation
title: Mutation tests for the replay
status: done
priority: should
type: feature
milestone: v1
size: M
risk: low
spent: 275000
verify: lake build PhLawTest.Mutation && uv run pytest -q tests/test_mutation.py
owns:
  - PhLawTest/Mutation.lean
  - PhLawTest/Mutation/**
  - tools/gen_mutation.py
  - tests/test_mutation.py
shared:
  - PhLawTest.lean
  - Audit.lean
  - tools/audit_axioms.py
depends_on:
  - on: gen-lean
    kind: hard
    why: needs the full generated text and history, not the stub
---

# Mutation tests for the replay

## Goal

Show that the replay check in `PhLaw/Rpc.lean` is not vacuous: break the history in each of four ways and prove, in the Lean kernel, that the broken history fails the check. The four ways are: drop an edit, swap two edits, change one byte of an edit's text, and move a law to another date.

## Context

- Read `nodes/gen-lean/outcome.md` first. The model is in `PhLaw/Rpc/Replay.lean` (`Edit`, `replay`, `Step`, `stateAt`, `checkSteps`). The data is in `PhLaw/Rpc.lean` (`articles`, `steps`, `edits`) and `PhLaw/Rpc/Edits.lean` (`law.<id>`).
- `history_ok` proves `checkSteps articles (stateAt articles (date! 1932-01-01)) steps = true` in about 15 s. Each full `checkSteps` run costs about that much, so one full run per mutant (about 4 x 287) is too slow.
- A cheaper check that still counts: a mutant changes one step. `checkSteps` passes every step before it unchanged and fails at that step, so it is enough to prove that replaying the mutated step from `stateAt articles prev` does not give `some (stateAt articles date)`. Proving that the states differ at one known position is cheaper again. If you use a local check, prove once, as a lemma, that it implies the full `checkSteps` on the mutated `steps` is `false`, or state plainly in the outcome why the local check is enough.
- Source: GOAL.md, Priorities, should: "mutation tests".

## Acceptance

- [ ] Lean theorems, proved by `decide +kernel` (or by a lemma plus `decide +kernel`), show that the check rejects each mutant. The mutants are:
  - **drop**: every edit removed, one at a time.
  - **swap**: every pair of adjacent edits in the same step. A swap of two edits on different positions commutes and gives the same state. It is an equivalent mutant: count it and list it, and do not count it as a survivor.
  - **byte**: for every `replace` and `insert`, one byte of its text changed.
  - **date**: every law moved to the previous step's date and to the next step's date, where those exist.
- [ ] Every mutant the check accepts is listed in `outcome.md` with the reason it is equivalent, or it is reported as a gap in the replay check.
- [ ] `tests/test_mutation.py` checks that the generated mutation files are current and that the count of mutants per kind matches the edit data.
- [ ] Mutation theorems use only `propext`, `Classical.choice` and `Quot.sound`. `bash tools/audit.sh` passes.
- [ ] A cold `lake build` takes at most 30 s longer than before (measure both; record them in the outcome).
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: one generator, one or a few generated Lean modules, one test file. The risk is the kernel time, not the amount of code.

## Notes for the worker

- Prefer one `Bool` function over all mutants of a kind, proved `= true` by `decide +kernel`, over one theorem per mutant, if it is faster. Measure.
- Generate the mutant lists with `tools/gen_mutation.py` from the same data `tools/gen_lean.py` uses. Do not edit `PhLaw/Rpc/*` or `tools/gen_lean.py`; they belong to `gen-lean`. If you need a hook there, write it in `log.md` and ask.
- Put the Lean code under `PhLawTest/`, which `lake build` builds by default. Run `tools/gen_root.py` only if it also covers `PhLawTest.lean`; otherwise add the import by hand.
- If you add the mutation theorems to the audit, change `tools/audit_axioms.py` the way `history_ok` was added.
- Run long builds and the full `pytest` in the foreground. Background shells were killed with exit 144 in earlier nodes.
