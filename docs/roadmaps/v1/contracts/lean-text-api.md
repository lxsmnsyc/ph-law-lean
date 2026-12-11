---
name: lean-text-api
version: 1
status: frozen
audience: public
approved: 2026-12-11
defined_by: kernel
---

# Contract: lean-text-api

## Purpose

How a reader of the Lean code names an article on a date and quotes it. Used by `gen-lean`, `statutes` and every finding node.

## Design

- **Usage**:

  ```lean
  import PhLaw
  open PhLaw

  -- Fails to compile if the quote is not in Art. 12 as in force on that date.
  cite age_nine : rpc.art12 at 2026-01-01 says "under nine years of age"

  -- Absent before RA 8353 took effect.
  cite rape_not_yet : rpc.art266A at 1997-01-01 is repealed

  -- Outside laws use the same commands with their own prefix.
  cite no_death : ra9346.sec1 says "The imposition of the penalty of death is hereby prohibited"
  cite bill_of_rights : const.art3.sec19 says "Neither shall death penalty be imposed"

  theorem t : rpc.art114 ⊨[2026-01-01] "reclusion perpetua" := by decide +kernel

  #quote rpc.art266A at 2026-01-01
  #history rpc.art266   -- lists the laws that changed it, with dates
  ```

- **Follows**: chiLEAN's `cite ... at <date> says`, with ISO dates instead of `20260416`.
- **Why each part**:
  - `rpc.art<id>`: one Lean constant per article. Suffixes join the number: `art266A`, `art171bis`.
  - `<instrument>.`: the instrument id from `GOAL.md` (`rpc`, `const`, `ra9346`). Sections are `sec<N>`, and Constitution sections are `const.art<N>.sec<M>`. Art. IX has parts A to D, so its sections are `const.art9A.sec<M>` to `const.art9D.sec<M>`. Art. I has no numbered section and is `const.art1.sec1`.
  - `at <date>`: the RPC has many versions. Outside laws have one version and take no date.
  - `is repealed`: proves an article had no text on a date, used for timeline findings.
  - `⊨[date]`: the decidable proposition behind `cite`, for theorems that combine quotes.
  - `#history`: lets a reader see an article's amendments without opening data files.
- **Left out**:
  - Quotes across several articles. A finding lists each article.
  - Book and Title names as Lean namespaces. Article numbers are unique in the code.

## Interface

```lean
namespace PhLaw
structure Version where
  date    : Date
  law     : String              -- amendment-list id, `act3815` for the 1930 text
  heading : String
  text    : Option Text         -- none when repealed or not yet inserted
structure Text where
  len : Nat                     -- byte length, stored because Nat.log2 is slow in the kernel
  val : Nat                     -- UTF-8 bytes as one base-256 number, little endian
structure Article where
  id      : String              -- edit-format id, e.g. "266-A"
  history : List Version        -- dates strictly increasing, checked by register_instrument
structure Provision where
  id      : String
  heading : String
  text    : Text
def Article.at (a : Article) (d : Date) : Option Text
def ContainsAt (a : Article) (d : Date) (s : Text) : Prop   -- ∃ i, the bytes of s occur at offset i
def ContainsIn (p : Provision) (s : Text) : Prop             -- same, for one-version instruments
instance : Decidable (ContainsAt a d s)    -- full search, with a proved lemma that a hit gives an offset
-- commands: cite <ident> : <term> [at <date>] says <str>
--           cite <ident> : <term> at <date> is repealed
--           #quote <term> [at <date>], #history <term>
end PhLaw
```

## Generated form

Generators (`gen-lean`, `statutes`, `constitution-text`) emit only this shape, so they do not depend on the encoding `kernel-spike` picks. `text!` and `date!` are macros from `kernel` that hide the encoding.

```lean
-- PhLaw/Rpc/BookOne.lean (generated)
import PhLaw.Kernel
namespace PhLaw.rpc
def art12 : Article := article "12" [
  version (date! 1932-01-01) "act3815" "Circumstances which exempt from criminal liability."
    (some (text! "The following are exempt from criminal liability: ...")),
  version (date! 2006-05-20) "ra9344" "Circumstances which exempt from criminal liability."
    (some (text! "..."))]
end PhLaw.rpc

-- PhLaw/Const/Art3.lean (generated), one version, no history
namespace PhLaw.const.art3
def sec19 : Provision := provision "art3.sec19" "" (text! "(1) Excessive fines shall not be imposed, ...")
end PhLaw.const.art3

-- every generated module ends with
register_instrument "rpc" [art1, art2, ...]
```

- String literals use Lean's escapes (`\"`, `\\`, `\n`). The generator writes UTF-8 and no other escapes.
- `version <date> <law id> <heading> <text>`: the law id is the `amendment-list` id (`act3815` for the 1930 text). The heading is a plain `String`, not kernel-checked. `#history` prints date and law id per version, and `dump` prints the heading.
- `register_instrument` adds the list to an environment extension that `dump` reads.

## Dump

`lake exe dump <instrument> [--at <date>]` prints the instrument as JSON in the `edit-format` version shape (`{date, articles: [{id, heading, text}]}`) to stdout, keys sorted, UTF-8, trailing newline. `--at` is required for instruments with history and rejected for one-version instruments. A one-version instrument prints `{"articles": [...]}` with no `date`. Each entry is `{heading, id, text}`, with `heading` an empty string when the provision has none. JSON is indented 2 spaces, keys sorted, `ensure_ascii` off. Source URLs and hashes live in `data/<id>/source.json`, never in the file `dump` must match. Owned by `kernel`. Round-trip tests in every generator node compare this output with the data file byte for byte.

## Behavior

- `cite` fails at elaboration with the article id, the date and the quote when the quote is absent.
- Proofs use `decide +kernel` or another kernel-checked method. Never `native_decide`.
- One `cite` on an article up to 10 kB finishes in under 1 s (measured 0.03 s in `kernel-spike`). Nodes do not edit this file.
- `date!` elaborates to the number YYYYMMDD. Users write ISO dates (`at 2026-01-01`).
- `text!` elaborates to `Text.mk <len> <val>` with both numbers computed at elaboration time. It never builds a `List` or `String` term.
- `cite` finds the offset in the elaborator and emits `⟨i, by decide +kernel⟩`. The kernel checks only that offset, so a wrong hint fails.
- Generated replay code keys edits by article position (`Nat`), not by `String` id. Kernel `String` comparison costs about 4 ms each.

## Stub

`PhLawTest/Stub.lean` in the `PhLawTest` library, namespace `PhLawTest.stub`: Art. 12 with two dated versions and Art. 266-A with one. It is never imported by `PhLaw`, so it cannot collide with generated names.

## Contract tests

`PhLawTest/Cite.lean`: true quotes compile, mutated quotes and wrong dates fail (`#guard_msgs`).

## Changes

- v1: initial.
- v1.1: `version` carries the law id and heading, `provision` carries a heading. Needed so `#history` lists laws (approved Design) and `dump` round-trips headings.
- v1 frozen 2026-12-11 with the encoding and limits from `kernel-spike`. The Design section did not change.
- v1 (draft edit, before freeze): added Generated form and Dump, moved the stub to `PhLawTest` after the plan review. The Design section did not change.
