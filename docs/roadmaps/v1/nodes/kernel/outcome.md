# Outcome: kernel

## Built

Contract `lean-text-api`, Design, Interface, Generated form and Dump. Import `PhLaw.Kernel` in generated modules and `import PhLaw` elsewhere.

- `PhLaw/Kernel/Text.lean`: `Date` (`abbrev` for `Nat`, `YYYYMMDD`), `Text` (`len`, `val`), `encodeText`, `decodeText`, `containsAt`, `natSearch`, `contains`, theorems `natSearch_iff` and `contains_iff` (a full-search hit gives an offset, and the converse).
- `PhLaw/Kernel/Article.lean`: `Version` (date, law, heading, text), `Article` (history is `List Version`), `Provision` (id, heading, text), `version`, `article`, `provision`, `Article.at`, `ContainsAt`, `ContainsIn`, `containsAt_iff`, and `Decidable` instances for `ContainsAt` and `ContainsIn`.
- `PhLaw/Kernel/Cite.lean`: `text!`, `date!`, `a ⊨[date] "q"`, `cite`, `#quote`, `#history`, `register_instrument`, the extension `instrumentExt`, `instrumentEntries`, `instrumentNames`, `formatDate`.
- `PhLaw/Kernel.lean` imports all three. `PhLaw/Dump.lean` is the `dump` exe (not in `PhLaw.lean`).
- `PhLawTest/Stub.lean` (namespace `PhLawTest.stub`: `art12` two versions, `art266A`, `art335` repealed, registered as `stub`; `sec19` provision registered as `stubone`) and `PhLawTest/Cite.lean`.
- `spike/` deleted.

### One generated module that compiles

This is `PhLawTest/Stub.lean` in outline. Put `register_instrument` inside the namespace, after the defs. Names resolve in the current namespace.

```lean
import PhLaw.Kernel

namespace PhLaw.rpc
open PhLaw

def art12 : Article := article "12" [
  version (date! 1932-01-01) "act3815" "Circumstances which exempt from criminal liability."
    (some (text! "The following are exempt from criminal liability: ... under nine years of age.")),
  version (date! 2006-05-20) "ra9344" "Circumstances which exempt from criminal liability."
    (some (text! "... fifteen years of age or under."))]

def art335 : Article := article "335" [
  version (date! 1932-01-01) "act3815" "Rape." (some (text! "When and how rape is committed.")),
  version (date! 1950-01-01) "ra1" "Rape." none]

register_instrument "rpc" [art12, art335]
end PhLaw.rpc

namespace PhLaw.const.art3
open PhLaw
def sec19 : Provision := provision "art3.sec19" "" (text! "Excessive fines shall not be imposed, ...")
register_instrument "const" [sec19]
end PhLaw.const.art3
```

Reader side:

```lean
import PhLaw
open PhLaw
cite age_nine : rpc.art12 at 1990-01-01 says "under nine years of age"
cite gone : rpc.art335 at 1960-01-01 is repealed
cite no_fines : const.art3.sec19 says "Excessive fines"      -- provision: no date
theorem t : rpc.art12 ⊨[2026-01-01] "fifteen" := by decide +kernel
#quote rpc.art12 at 2026-01-01
#history rpc.art335
```

### Behavior

- `register_instrument "<id>" [a, b, ...]`: each ident must be an `Article` or a `Provision` (else an error). Trailing comma allowed. Entries are stored in a persistent extension in call order. A second call for the same id adds to it. Dump order is module import order, then list order. `PhLaw.lean` imports modules in sorted order, so the generator must order modules so articles come out in file order, or register all articles of an instrument from one module.
- `cite n : x at D says "q"`: finds the offset in the elaborator, emits `theorem n : ContainsAt x D (text! "q") := Exists.intro i (by decide +kernel)`. Provision form (no `at`): `ContainsIn x (text! "q")`. `cite n : x at D is repealed` emits `theorem n : Article.at x D = none`.
- Errors, all containing the id and the date: `cite: Art. 12 on 2026-01-01 does not contain "..."`, `cite: Art. 12 on 1931-12-31 has no text`, `cite: Art. 12 on 2026-01-01 has text, so it is not repealed`. An article with no `at` fails with `Art. 12 has history, so it needs at <date>`. A provision with `at` fails too.
- `⊨[date]` expands to `ContainsAt`. `decide +kernel` runs the full search. The instance proof is `containsAt_iff`.
- `#quote x [at D]` logs the decoded text. `#history x` logs each version as date, law id and `text, N bytes` or `repealed`.
- `lake exe dump <id> [--at YYYY-MM-DD]`: imports `PhLaw` and `PhLawTest.Stub` (if built) at run time with `loadExts := true`, evaluates the registered constants with the interpreter, prints JSON as in the contract: 2-space indent, sorted keys, UTF-8, trailing newline. An article before its first version is left out. A repealed article prints `"text": null`. `heading` is the stored heading of the version in force (`""` for a provision without one). A provision-only instrument prints no `date`. Exit 1 with a message on unknown instrument, missing `--at`, `--at` on a one-version instrument, bad date. Build it first with `lake build dump` (not a default target).

### Measured `cite` time

- 10,000-byte article, 20-byte quote 7 bytes from the end: file with one `cite` runs in 0.75 s real, base file (same article, no `cite`) 0.72 s. A `cite` costs about 0.03 s (`lake env lean`, best of 3, loaded machine, user+sys 0.74 s against 0.72 s).
- `theorem ... ⊨[...] ... := by decide +kernel` on the same article: about 0.28 s over base.

## Deviations

- Built to lean-text-api v1.1 (a4f3fc1): `version`, law id and heading in `Version`, heading in `Provision`.
- Added `ContainsIn` (provision form of `ContainsAt`), because `cite` on a provision needs a proposition.
- `cite ... is repealed` proves `Article.at x D = none` and adds no new definition.
- `dump` imports `PhLawTest.Stub` so the stub is dumpable. It falls back to `PhLaw` alone when that olean is missing.
- Added `tests/test_dump.py` (not an owned path, approved by the coordinator): builds `dump` and compares `lake exe dump stub --at 2026-01-01` with expected JSON.

- `register_instrument` rejects an Article whose history dates are not strictly increasing. `cite ... says ""` fails with `cite: empty quote`. Dates need 4-digit year, 2-digit month and day, and must exist (leap years). `findOffset` and `parseDate` are private. `InstrumentEntry`, `instrumentEntries`, `instrumentNames`, `instrumentExt`, `formatDate` and `isValidDate` live in `PhLaw.Internal`.

## Stubs left

- None.

## Gotchas

- `importModules` needs `(loadExts := true)` in Lean 4.36, or extension state is empty.
- `says` is a reserved word now. `is` and `repealed` are not.
- Do not put `String` ids in code the kernel evaluates. `Article.id` is only read by the elaborator and `dump`.
- `Article.at` assumes history is sorted oldest first.
- Date literals are `YYYY-MM-DD` with a numeric month and day: `2026-1-1` parses and equals `2026-01-01`.

## Proposed learnings

- Keep `loadExts := true` in any run-time `importModules` that reads an extension | without it the state is empty | `PhLaw/Dump.lean` | no

## Verification

- `lake build`: passes (includes `PhLawTest.Cite` with `#guard_msgs` cases: mutated quote, wrong date, `is repealed` on a live article, wrong kernel offset, provision cases).
- `lake exe dump stub --at 2026-01-01` and `lake exe dump stubone`: print the contract shape. Error cases checked by hand.
- `uv run pytest -q`: 16 passed, 2 skipped. `bash tools/audit.sh`: ok.
- No `sorry`, `native_decide`, custom axiom or Mathlib.

## Size

- Estimated M, actual M.
- Risk estimated medium, measured low.

## Landed

- Commit `a8a9fa5` (rebased) on `main`, 2026-12-11.
