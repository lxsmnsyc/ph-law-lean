# Outcome: kernel-spike

## Built

- Choice: base-256 `Nat` with the byte length stored next to it.

  ```lean
  structure Text where
    len : Nat   -- UTF-8 byte count
    val : Nat   -- byte i of the text is base-256 digit i (little endian)
    deriving DecidableEq
  ```

- `spike/CiteNat.lean`: working prototype of `text!`, `date!`, `article`, `Article.at`, `ContainsAt` and `cite` on this encoding. Run it with `lake env lean spike/CiteNat.lean`. It also shows that a wrong quote, a date with no text and a wrong offset each fail.
- `spike/gen.py`: writes every timed case to `spike/gen/` (not committed, run the script to rebuild it).
- `spike/run.py`: times each generated file with `/usr/bin/time -p lake env lean <file>` and prints the best real and user+sys seconds.

## Result

- result: met. One `replay_ok` theorem over 300 edits of 400 articles of 600 bytes checks in 2.1 s (whole-article replacements) or 6.9 s (in-place splices).
- reproduce: commit of this node, `python3 spike/gen.py`, then `python3 spike/run.py "nat_*" --runs 3`. Lean 4.36.0, this machine, other agents running at the same time.

### Timing table

Seconds of wall time, best of 3 runs (lists best of 2). Each file pays about 0.71 s to start Lean and load `Lean`. The "over base" column subtracts the same file without the theorem, so it is the cost of the measured step alone. Text and quotes are ASCII prose. Each quote sits 7 bytes before the end of the text, which is the worst case for a left-to-right search.

| encoding | case | file total | over base |
| --- | --- | --- | --- |
| `Nat` + `len` (chosen) | elaborate 10,000-byte literal | 0.73 | 0.02 |
| `Nat` + `len` | hint, 20-byte quote in 10 kB | 0.75 | 0.02 |
| `Nat` + `len` | hint, 200-byte quote | 0.73 | 0.00 |
| `Nat` + `len` | hint, 2,000-byte quote | 0.74 | 0.01 |
| `Nat` + `len` | full search, 20-byte quote | 0.96 | 0.23 |
| `Nat` + `len` | full search, 200-byte quote | 0.96 | 0.22 |
| `Nat` + `len` | full search, 2,000-byte quote | 0.93 | 0.20 |
| `Nat` + `len` | whole `cite` command, 10 kB article, 20 / 200 / 2,000-byte quote | 0.89 / 0.89 / 0.88 | 0.03 / 0.03 / 0.02 |
| `Nat` + `len` | replay 300 whole-article edits, 400 x 600 bytes, `decide +kernel` | 3.50 | 2.12 |
| `Nat` + `len` | same replay, `rfl` with `maxRecDepth 200000` | 5.20 | 3.82 |
| `Nat` + `len` | same replay with one wrong byte in the final state | 1.55 | fails as it should |
| `Nat` + `len` | replay 300 splices (delete 40, insert 50 bytes), one theorem | 8.60 | 6.91 |
| `Nat` + `len` | same splices, folded per article, one theorem | 6.62 | 4.93 |
| bare `Nat`, length by `Nat.log2` | elaborate 10 kB literal | 0.73 | 0.02 |
| bare `Nat` | hint, 20 / 200 / 2,000-byte quote | 0.72 / 0.73 / 0.82 | 0.00 / 0.00 / 0.10 |
| bare `Nat` | full search, 20 / 200 / 2,000-byte quote | 1.94 / 1.99 / 2.35 | 1.22 / 1.26 / 1.63 |
| bare `Nat` | replay 300 whole-article edits, `decide +kernel` | 3.33 | 1.98 |
| `List Nat` | elaborate 10 kB literal (needs `maxRecDepth 200000`) | 1.35 | 0.63 |
| `List Nat` | hint, 20 / 200 / 2,000-byte quote | 1.53 / 1.53 / 1.61 | 0.21 / 0.21 / 0.19 |
| `List Nat` | full search, 20 / 200 / 2,000-byte quote | 1.75 / 1.76 / 1.81 | 0.43 / 0.44 / 0.39 |
| `List Nat` | replay data alone (400 x 600 list literals) | 13.54 | fails: "maximum recursion depth" at `def init` |
| `List UInt8` | elaborate 10 kB literal (needs `maxRecDepth 200000`) | 1.39 | 0.67 |
| `List UInt8` | hint, 20 / 200 / 2,000-byte quote | 1.56 / 1.58 / 1.68 | 0.19 / 0.15 / 0.22 |
| `List UInt8` | full search, 20 / 200 / 2,000-byte quote | 1.80 / 1.83 / 1.88 | 0.43 / 0.40 / 0.42 |
| `String` via `toList` | elaborate 10 kB literal | 0.70 | 0.00 |
| `String` | hint, 2,000-byte quote in 10 kB | over 120 | timeout |
| `String` | hint, 20-byte quote in a 1,000-byte text | over 180 | killed |
| `String` | replay 300 whole-article edits, `decide +kernel` and `rfl` | over 100 each | timeout |

Single kernel operations, 50 theorems per file, compared with 50 additions (0.27 s):

| operation | 50 checks | per check |
| --- | --- | --- |
| `Nat.log2 (1 <<< 4800)` | 1.39 s | about 22 ms |
| `(1 <<< 4800) >>> 4800`, `2 ^ 4800`, `if n = 0` | 0.29 to 0.30 s | under 1 ms |
| `"266-A" == "266-B"` on `String` | 0.46 s | about 4 ms |

### Why base-256 `Nat` with `len`

- The kernel computes `+`, `%`, `<<<`, `>>>`, `^`, `==` and `≤` on `Nat` literals with GMP. A slice check on a 10 kB text is three such operations.
- A literal is one GMP number in the `.olean`, not a 10,000-node term. The kernel never recurses over it.
- `len` is stored because the kernel computes `Nat.log2` by unfolding, at 22 ms per call on 600 bytes. Storing it cut the full search on 10 kB from 1.2 s to 0.2 s.
- `len` also keeps texts that end in a zero byte distinct, and gives `containsAt` a bounds check.
- Lists elaborate 30 times slower, need `maxRecDepth 200000`, and fail on the replay data.
- `String` is a byte array with a validity proof in Lean 4.36. The kernel goes through `String.toList` and does not finish on 1 kB.

## How `text!` should elaborate

- `text! "..."` is a term elaborator. It UTF-8 encodes the string at elaboration time and returns `Text.mk (lit len) (lit val)` with raw `Nat` literals (`mkRawNatLit`). It never builds a list or a `String` term. See `spike/CiteNat.lean`.
- An `app_unexpander` on `Text.mk` prints the value back as `text!"..."`, so kernel errors show the quote instead of a 50-digit number.
- `date! 2026-01-01` is a macro to the `Nat` `20260101`. The prototype parses it as `num "-" num "-" num`.
- `#quote` and `dump` decode at run time: take `val % 256` and shift right by 8, `len` times (`decodeText` in the prototype).

## How `cite` should find the offset

- The elaborator evaluates `Article.at a d` with `evalExpr`, then searches the bytes at run time with GMP. That search is free next to the kernel check.
- No text on the date: `cite` fails with the id and the date. Quote not found: `cite` fails with the id, the date and the quote. The kernel is not called in either case.
- Found at offset `i`: `cite` elaborates `theorem n : ContainsAt a d (text! s) := Exists.intro i (by decide +kernel)`. The kernel checks only `containsAt s t i`. A wrong hint is rejected by the kernel, so the hint is not trusted.
- `ContainsAt a d s` is `∃ i, ((a.at d).map fun t => containsAt s t i) = some true`.
- `⊨[d]` needs a `Decidable` instance. The full search `contains` checks 10 kB in 0.2 s. To use it as that instance, `kernel` must prove that `contains s t = true` gives an offset (a lemma about `natSearch`). This is the one piece of new proof work the encoding adds.

## Recommended per-`cite` limit

- 1 s per `cite` on articles up to 10 kB. The measured cost is at most 0.03 s, so the limit leaves a 30 times margin for a loaded machine.
- A `⊨` theorem that runs the full search costs about 0.2 s per 10 kB of article text. 1 s also covers that.

## Is one `replay_ok` theorem feasible

- Yes. 300 whole-article replacements over 400 articles of 600 bytes (240,000 bytes in the final state) check in 2.1 s with `decide +kernel`.
- 300 in-place splices by byte offset check in 6.9 s in one theorem. Folding each article's own edits takes 4.9 s.
- The one-theorem-per-article fallback was not needed, so it was not measured.

## Deviations

- Added two cases the brief did not ask for: in-place splice replay, and the cost of single kernel operations.
- The table is in wall seconds with a 0.71 s start-up cost included in "file total". "Over base" is the comparable number.
- `String` and list cases that time out were run once, not three times.

## Stubs left

- None. `spike/` is not part of any Lake library and is not built by `lake build`.

## Gotchas

- Do not compare `String` values in code the kernel evaluates. A 5-byte id compare costs about 4 ms. A replay that looks up 300 edits among 400 articles by `String` id would take minutes. Key edits by article position (`Nat`) or by `Text`.
- Do not call `Nat.log2` in kernel-evaluated code. It is not GMP-accelerated.
- `rfl` on the replay needs `maxRecDepth` raised and is slower than `decide +kernel`. Use `decide +kernel`.
- Do not use `List` literals of text in generated files. A 10,000-element list hits the kernel recursion limit.
- `spike/gen/` is rebuilt by `python3 spike/gen.py`. Its replay files are about 700 kB each.
- Background shells in this session were killed with exit 144 by something outside the node. Run long timings in the foreground.
- Wall time is not reliable when other sessions load the machine. One check of `spike/CiteNat.lean` took 232 s real for 2 s of user time. Compare real with user+sys, which `run.py` prints, before trusting a number.

## Proposed learnings

- Keep `String`, `List` literals and `Nat.log2` out of anything `decide +kernel` evaluates | the kernel unfolds them step by step, measured 4 ms, recursion failure and 22 ms per call | `PhLaw/Kernel/` | no
- Prove a `cite` with an elaborator-found offset and a kernel check of that offset only | 0.02 s instead of 0.2 s per 10 kB | `PhLaw/Kernel/` | yes (timing test on `PhLawTest/Cite.lean`)

## Verification

- `lake env lean spike/CiteNat.lean`: passes. `#guard_msgs` checks the three failure cases. `#print axioms age_nine` prints that it depends on no axioms.
- `python3 spike/gen.py` then `python3 spike/run.py "nat_*" --runs 3`: all `nat_*` cases pass, `nat_replay_wrong` fails with "Tactic `decide` proved that the proposition ... is false".
- `python3 spike/run.py "cmd_*" --runs 3`, `"lnat_q*"`, `"lu8_[lpq]*"` (2 runs), `"str_*"` and `"l*_replay_*"` (1 run, timeouts): numbers in the table.
- No `native_decide`, no `sorry`, no Mathlib.

## Size

- Estimated S, actual S.
- Risk estimated low, measured low.

## Landed

- Commit `feefe27` on `main`, 2026-12-11.
