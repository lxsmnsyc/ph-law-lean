# numbering-proofs outcome

## Built

- `PhLaw/Kernel/Numbering.lean`: the rule. An id becomes a key (one code `32 * number + suffix` per numbered segment). A key follows another when, at the first level where they differ, the number is one higher with no suffix, or the number is the same and the suffix is the next letter; deeper levels restart at 1. `check` runs a series from a start key. `keysMatch` proves a generated key list equals the keys of the real ids (`keysMatch_split` joins slices). `keysAt` lists the keys of the units that exist on a date.
- `tools/gen_numbering.py` writes `PhLaw/Numbering/<Id>.lean` (8 modules) and `PhLaw/Numbering.lean`. It also holds `EXCEPTIONS`, `JUMPS`, `DEFECTS` and `check_ids`, a Python copy of the rule that stops the generator on a defect.
- Instruments with history (rpc, nirc, civil, family, act4103): one theorem `v<date>` per dated version, 79 + 34 + 9 + 7 + 4 theorems (these counts include `keys_ok` and its slices, `v...` alone are 78, 33, 8, 6, 3), each `check <start> [] (keysAt (date! d) PhLaw.<id>.articles keys)`. `keys_ok` ties `keys` to `PhLaw.<id>.articles`. A unit exists on a date when its first version is dated on or before it, so a repealed unit keeps its number and is not a gap.
- One-text instruments: const has three series (`preamble`, `articles`, `ordinance`), ra9346 and ra9344 one each (`all`). Each has `<name>_keys` (link to the provisions listed in the module) and `<name>_ok`.
- `tests/test_numbering.py`: 28 tests. Files current, one theorem per version and series, Python rule on every version, exceptions have reasons, and Lean mutants: on act4103 a dropped or doubled key fails all 4 theorems; on ra9346 a dropped or doubled key fails `all_keys` and `all_ok`, a dropped provision fails `all_keys`.
- Regenerated `PhLaw.lean` and `Audit.lean`.

## Numbering exceptions

| instrument | id or series | reason |
|---|---|---|
| rpc | `0` | The Preliminary Article is numbered 0, so the series starts at key 0, not 1. |
| rpc | `88-a` | The id has a lower-case suffix. It reads as 88-A, the article after 88. |
| const | `preamble` | No number. A series of its own. |
| const | `ordinance` | The Ordinance appended to the Constitution has its own sections 1 to 4. A series of its own. |
| const | `art9A.sec1` | Article IX has no unsuffixed unit: it is IX-A to IX-D, so IX-A follows Article VIII directly. A listed jump. |
| const | series ends | The order across series (preamble, Articles 1 to 18, Ordinance) is not a numbering. Not checked. |

nirc, civil, family, act4103, ra9346 and ra9344 have none.

## Data defects

None. No gap and no duplicate in any version of any instrument. No finding candidate.

## Cost

Measured with `/usr/bin/time -l lake env lean <file> -o /dev/null`, dependencies built.

| module | peak RSS | user CPU |
|---|---:|---:|
| `Kernel/Numbering` | 0.43 GB | 0.3 s |
| `Numbering/Rpc` | 0.83 GB | 6.4 s |
| `Numbering/Nirc` | 0.80 GB | 3.1 s |
| `Numbering/Civil` | 0.96 GB | 13.0 s |
| `Numbering/Family` | 0.75 GB | 1.3 s |
| `Numbering/Act4103` | 0.67 GB | 0.3 s |
| `Numbering/Const` | 1.00 GB | 3.5 s |
| `Numbering/Ra9344` | 0.76 GB | 0.6 s |
| `Numbering/Ra9346` | 0.67 GB | 0.2 s |

About 28 s of CPU added in all. Most of each module's RSS is the import of the instrument module.

## Gotchas and limits

- The kernel expands a string literal to `Char`s at about 6 ms per short id. Never parse ids per version.
- A list literal of 300 or more entries needs `set_option maxRecDepth 100000 in`.
- Labels (`art`, `sec`) are not part of a key, so the proof does not see a wrong label. The only check on labels is the id grammar.
- A missing last unit is not a gap: dropping the last suffix of a number (`2-B` before `3`) or the last unit of the list gives a valid series. The rule cannot see it, and the test says so.
- `tools/audit_axioms.py` is outside this node's paths, so `Audit.lean` does not list the numbering theorems. Checked by hand: `v19331205`, `keys_ok`, `all_ok` use only `propext`, `Classical.choice`, `Quot.sound`. A later node can add them to `audit_axioms.py`.
- The Python check of "each version is a subsequence of the latest list" (test) is what lets the Lean theorem filter the latest list by date.
