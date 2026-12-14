# heavy-modules outcome

## Result

All four modules now peak at 0.87 to 1.14 GB of RSS when built alone, from 2.4 to 3.5 GB. No theorem, `cite` or finding statement changed, and no contract bound changed (`total_le_one` still covers 20 per class, `cut_fills_free` 10).

Method: `/usr/bin/time -l lake env lean -DElab.async=false <file> -o /dev/null`, one module at a time, dependencies built. CPU is user seconds. The machine was loaded by other apps, so CPU varies by 20 to 30 per cent between runs.

## Before and after

| module | before RSS | after RSS | before CPU | after CPU |
|---|---:|---:|---:|---:|
| `Civil/Legitime` | 3.22 GB | 0.88 GB | 26.7 s | 16.4 s |
| `Const/Sunsets` | 2.37 GB | 1.06 GB | 13.9 s | 10.1 s |
| `Findings/NircRefs` | 3.52 GB | 1.14 GB | 60.4 s | 54.5 s |
| `Findings/CivilRefs` | 2.37 GB | 0.87 GB | 64.1 s | 87 s (loaded machine; the 14 group theorems took 2.7 s each when quiet and 4.5 s under load) |

## What worked

- One theorem per slice. The kernel keeps every intermediate term of a theorem until it ends, so a big exhaustive scan or a big sum is split into slices joined by a small lemma. Legitime: one theorem per legit count (`row`, `upTo_of_all`). Sunsets: 12 slices of the provisions (`provWords_slice`). CivilRefs: 8 slices of the id list (`drop_eq_of_slice`) and one `report` proof per group (`report_append`). NircRefs: one `reportOf` proof per group (`reportOf_append`).
- `Nat.rec` instead of structural recursion where one list or text is walked for thousands of steps, with the old code kept as the compiled code (`implemented_by`) and an equality lemma: `containsRec` in new `PhLaw/Kernel/Search.lean` (`containsRec_eq`), `wordsRec` in Sunsets (`wordsRec_eq`). `containsWindowed` in NircRefs now calls `containsRec`; `containsWindowed_eq` says it is the same search.
- Counting words without an accumulator and on 256-byte blocks (`cnt`, `blocks`, `cnt_mod`).

## Rejected

- Slicing alone in Sunsets, with the old `wordsAux`: 1.51 GB. Kept the `Nat.rec` counter for margin (1.06 GB).
- `Nat.rec` counter without blocks: kernel stack overflow ("deep recursion") on the 28216-byte `ordinance.sec1`. `maxRecDepth` does not help.
- `Nat.rec` counter with blocks but counting on the whole number: no gain (2.37 GB), because `v / 256` copies a 28 kB number per byte.

## Changes

- `PhLaw/Civil/Legitime.lean`: `row`, `upTo_of_all`, 21 + 11 row theorems; `everyUpTo` is now `upTo n (row n p)`.
- `PhLaw/Const/Sunsets.lean`: `isSp`, `cnt`, `blocks`, `wordsRec` and their lemmas, `wordCount` through `wordsRec`, slice theorems for `total_words`.
- `PhLaw/Findings/NircRefs.lean`: imports `Kernel.Search`, `containsWindowed` through `containsRec`, `reportFold`, `reportOf_append`, 18 `rep` theorems.
- `PhLaw/Findings/CivilRefs.lean`: `drop_eq_of_slice`, 8 id slices, `report_append`, 14 `rep` theorems.
- New `PhLaw/Kernel/Search.lean`; `PhLaw.lean` regenerated.

## Gotchas

- `set_option ... in` before a doc comment applies to the next declaration. Helpers inserted between the option and the theorem it was for dropped `synthInstance.maxSize` and made `decide` fail with "failed to synthesize Decidable".
- `interval_cases` does not exist without Mathlib. Split rows with `omega` for the disjunction and `rcases`.
- Scratch files must live inside the worktree for `lake env lean`.
- `lake env lean` can be moved to the background by the tool after 180 s; do not start a second copy.
- Not done: the CPU of the CivilRefs groups (about 2.7 s each) and NircRefs groups (2 s each) is unchanged; the scanners still use structural recursion on small fuel.
