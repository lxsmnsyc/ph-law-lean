# build-speed outcome

## Result

The three replay roots fall from about 2.5 to 3 GB to 0.8 to 1.2 GB of peak RSS, and the finding-module floor falls from 1.3 GB to 0.66 GB. No theorem, `cite` or finding statement changed. Four other modules found on the way (`Const/Sunsets`, `Civil/Legitime`, `Findings/NircRefs`, `Findings/CivilRefs`) still peak at 2 to 3 GB. They are model-checking or scanning by kernel computation and need their own node.

Method: `/usr/bin/time -l lake env lean -DElab.async=false <file> -o /dev/null`, one module at a time, dependencies built. Before numbers use the same command without the option, on a checkout of main. CPU is user seconds.

## Before and after

| module | before RSS | after RSS | before CPU | after CPU |
|---|---:|---:|---:|---:|
| `PhLaw/Nirc.lean` | 1.76 GB (brief: 2.8) | 0.78 GB | 10.4 s | 5.5 s |
| `PhLaw/Civil.lean` | 2.45 GB (brief: 3.2) | 1.20 GB | 26.5 s | 13.1 s |
| `PhLaw/Rpc.lean` | 2.94 GB | 0.88 GB | 13.4 s | 12.5 s |
| `PhLaw/Findings/NircTax.lean` | 1.35 GB | 0.67 GB | 0.55 s | 0.31 s |
| `PhLaw/Findings/ConstReadingA.lean` | 1.34 GB | 0.66 GB | 0.38 s | 0.22 s |
| `PhLaw/Family.lean` (changed) | not measured | 0.70 GB | not measured | 0.65 s |
| `PhLaw/Const/Sunsets.lean` (outlier) | 3.24 GB | 2.11 GB | 14.2 s | 17.2 s |
| `PhLaw/Civil/Legitime.lean` (outlier) | 3.27 GB | 2.70 GB | 27.9 s | 43.6 s (paging) |
| `PhLaw/Findings/NircRefs.lean` (outlier) | 2.56 GB | about 3 GB under Lake | 63.9 s | not re-measured |
| `PhLaw/Findings/CivilRefs.lean` (outlier) | 2.84 GB | not re-measured | 53.7 s | not re-measured |

Full check on the final tree: `lake build` (427 jobs), `uv run pytest -q`, `bash tools/audit.sh`, `uv run python tools/readme.py --check`. Results: `lake build` 427 jobs ok, pytest 1813 passed, 0 failed, 7 skipped, audit ok (837 names), readme check ok.

## Where the memory went

Measured by removing pieces from a copy of `Rpc.lean` and `Civil.lean` and by `trace.profiler`.

1. Import floor, 1.33 GB. `PhLaw/Kernel/Cite.lean` had `import Lean`. A file that only imports `Init` peaks at 0.40 GB, and `import Lean` alone at 1.28 GB. `import Lean.Elab.Command` plus `Lean.Meta.Eval` (for `evalExpr`) gives 0.65 GB and is all `Cite.lean` needs. Every finding module and every replay root imports it.
2. Kernel evaluation of the replay, 1.5 to 2 GB. `Rpc.lean` with its three theorems removed peaks at 0.68 GB. `history_ok` alone raised it to 2.4 GB and `replay_ok` alone to 1.9 GB. Elaboration of the big literals and C code generation are small: defs only, 0.38 s CPU.
3. Within the replay, two causes:
   - The kernel evaluates structural recursion through `brecOn`, which builds a large term for each list cell. 40 `replace` edits at position 2100 of a 2270-entry state held 2.0 GB. The same edits with `List.rec` used directly held 0.76 GB, 0.03 GB above the floor.
   - Lean checks the theorems of a file on parallel threads (`Elab.async`), so the kernel runs of one file hold their memory together.

## Options tried

| option | result |
|---|---|
| Narrow the `Cite.lean` imports | Floor 1.33 to 0.65 GB. Kept. |
| One theorem per replay step, joined by `checkSteps_cons` and `replay_of_checkSteps` | Rpc 2.94 to 0.94 GB, Nirc 1.76 to 0.93 GB, CPU unchanged or lower. Kept. |
| Drop the `p < s.length` guard of `replace` for `s[p]?` | No change on Civil (1.85 to 1.97 GB). Reverted. |
| `Edit.apply` through `List.rec` (`peek`, `put`), with the old definition kept as `Edit.applySpec` and `Edit.apply_eq` | Civil 1.97 to 1.44 GB, CPU 15 to 8.6 s. Kept. |
| A fused `modAt` that returns `Option State` through `Option.map` | Same memory as `peek` and `put`, more layers. Replaced. |
| Split a big step into chunks, the state between chunks named by `patch` | Civil 1.44 to 1.14 GB. Kept, with two chunks at most. |
| Three or more chunks | A chunk that starts and ends on a `patch` state took about 12 s of kernel time, so CPU rose to 47 to 58 s. Capped at two chunks. |
| `Elab.async = false` for both libraries in `lakefile.toml` | Sunsets 3.24 to 2.36 GB, CivilRefs 2.84 to 1.87 GB when tried by hand. Kept. No gain on Legitime and NircRefs. |

## Rejected

- Hashing or dropping text: breaks the rules.
- Lowering Lake's job count: Lake 5.0.0 (Lean 4.36.0) has no `-j`. `lake build --help` lists no job option. Not available.
- Changing what `Edit.apply` checks: not done. `Edit.apply_eq` proves the faster `apply` equal to the old definition, so nothing is weaker.
- `native_decide` or `decide` with `Lean.ofReduceBool`: forbidden.

## Changes

- `PhLaw/Kernel/Cite.lean`: imports.
- `PhLaw/Kernel/Replay.lean`: `peek`, `put` (with `implemented_by`, the compiler cannot compile `List.rec`), `modAt`, `Edit.applySpec`, `Edit.apply_eq`, `checkSteps_nil`, `checkSteps_cons`, `replay_append`, `replay_chunks`, `lastState`, `replay_of_checkSteps`, `patch`.
- `tools/gen_lean.py`: per-step theorems, chunk plan (`CHUNK_COST = 35000`, two chunks), the chain for `history_ok` and `replay_ok`. Regenerated `rpc`, `nirc`, `civil`, `family`, `act4103`.
- `PhLaw/Civil/Edits.lean`: `eo209` and `ra11057` are now the concatenation of two parts.
- `lakefile.toml`: `leanOptions = { Elab.async = false }` for both libraries.
- `PhLawTest/Mutation/Core.lean`: three `simp only [Edit.apply]` became `rw [Edit.apply_eq]` then `simp only [Edit.applySpec]`.

The statements of `replay_ok`, `history_ok` and `listed_ok` are unchanged. `replay_ok` is now a corollary of `history_ok`.

## Gotchas

- The brief calls the compute small. For `Const/Sunsets`, `Civil/Legitime`, `Findings/NircRefs` and `Findings/CivilRefs` it is not: 14 to 64 s of CPU, and they page badly when several run together. They were the stuck jobs in every full build. Neither the step split nor the import change helps them. Candidates: serial theorem checking is already on; the exhaustive search in `Legitime` (`everyUpTo 20`) and the scanners (structural recursion, `brecOn`) need the `List.rec` treatment or a split into smaller theorems.
- Changing `lakefile.toml` options or `Kernel/Replay.lean` rebuilds all 427 jobs. Run the heavy modules one at a time with `lake build <Module>`.
- A cold full build was not timed. On this machine other apps hold most of the 8 GB, so wall time is noise.
- The step theorem for a multi-law step lists `law.a ++ law.b`. Only single-law steps are chunked.
- A `RSS` figure from `time -l` is the peak of the process, including memory Lean has freed but not returned.
