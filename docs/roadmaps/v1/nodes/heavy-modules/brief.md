---
id: heavy-modules
title: Cut the peak memory of the four modules build-speed left heavy
status: done
spent: 263167
priority: should
type: refactor
milestone: integrity
size: M
risk: medium
added: 2026-12-14
owns:
  - PhLaw/Const/Sunsets.lean
  - PhLaw/Civil/Legitime.lean
  - PhLaw/Findings/NircRefs.lean
  - PhLaw/Findings/CivilRefs.lean
shared:
  - PhLaw/Kernel/**
  - PhLaw/Findings/FamilyRefs.lean
  - PhLawTest/**
  - tests/test_const_sunsets.py
depends_on:
  - on: family-legitime
    kind: hard
    why: Family/Legitime builds on Civil/Legitime; one node at a time
---

# Cut the peak memory of the four modules build-speed left heavy

## Goal

Each of `PhLaw/Const/Sunsets.lean`, `PhLaw/Civil/Legitime.lean`, `PhLaw/Findings/NircRefs.lean` and `PhLaw/Findings/CivilRefs.lean` peaks at or below about 1.5 GB of RSS when built alone, without weakening any theorem, `cite` or finding. Then a full `lake build` on this 8 GB machine no longer pages when these four run at once (Lake has no job limit).

## Context

- Read the build-speed outcome first: it is archived, so read it with `git show 787d4b0:docs/roadmaps/v1/nodes/build-speed/outcome.md`. It found two causes in the replay modules: the kernel reduces structural recursion through `brecOn` at KBs per list cell (`List.rec` directly is far cheaper), and parallel theorem checking (now off in `lakefile.toml`).
- Measurements from build-speed, one module at a time, dependencies built:

  | module | RSS | CPU |
  |---|---:|---:|
  | `Const/Sunsets` | 2.11 GB | 17.2 s |
  | `Civil/Legitime` | 2.70 GB | 43.6 s (paging) |
  | `Findings/NircRefs` | about 3 GB | 63.9 s before |
  | `Findings/CivilRefs` | 1.87 GB by hand | 53.7 s before |

- `Civil/Legitime` proves `total_le_one` and others by an exhaustive `everyUpTo 20` scan. The bound 20 is in the frozen `succession-model` contract (v2). Keep every theorem statement and bound; change only how it is proved (smaller theorems, `List.rec`-based helpers with an equality lemma, chunked scans). If a bound must change, write `contracts/succession-model.change-request.md` and stop: that contract is public and needs the user's approval. `PhLaw/Family/Legitime.lean` uses its public theorems; keep their names and statements.
- `NircRefs` and `CivilRefs` are cross-reference scanners over the instrument text. `FamilyRefs` imports `CivilRefs` helpers; keep their names and types, or update `FamilyRefs` with the same proofs.
- If a kernel helper is useful to more than one module, put it in a new `PhLaw/Kernel/` module, proved equal to the plain definition, as `Edit.apply_eq` does.

## Acceptance

- [ ] Before and after RSS and CPU for each of the four modules, measured with `/usr/bin/time -l lake env lean <file> -o /dev/null`, one at a time, in `outcome.md`.
- [ ] Each of the four peaks at or below about 1.5 GB, or `outcome.md` says why one cannot and what it would cost.
- [ ] No theorem statement, `cite` or finding changed; `git diff` of statements shows only proof changes and new lemmas.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` or `lean` process at a time, in the foreground. Other apps use 4 to 5 GB, so wall time is noise; report CPU and RSS.
- No `sorry`, `native_decide`, axioms or Mathlib. Never use `git stash`. Never bypass the commit hooks.
