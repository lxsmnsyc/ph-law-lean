---
name: spl-penalty-model
version: 2
status: frozen
audience: public
approved: 2026-12-15
defined_by: spl-penalties
---

# Contract: spl-penalty-model

## Purpose

The penalty clauses of the six special penal laws (`ra9165`, `ra10175`, `bp22`, `ra3019`, `pd1612`, `ra9262`) as Lean data, as the text stands today, tied by `cite` to the sections that print them. They connect to the RPC penalty model (`PhLaw.Penalty`) and the Indeterminate Sentence Law (`PhLaw.Isl`), so findings can prove where the special laws meet the Code. Read by people who want to know what a special law prescribes, and by findings.

## Design

- **Usage**:

  ```lean
  open PhLaw.Spl
  #eval (clauses.filter (·.law == "bp22")).map (·.prison)
  -- [some (.years ⟨30⟩ ⟨360⟩), some (.years ⟨30⟩ ⟨360⟩)]   (two clauses: Sec. 1, first and second paragraphs)
  #eval islRange .specialLaw (.years (days 6 1 0) (days 15 0 0))
  -- some ((days 6 1 0, days 15 0 0), (days 6 1 0, days 15 0 0))
  example : barredByRa9346 (.indivPair .reclusionPerpetua .death |> .rpc) = true := by decide
  ```

- **Items**:
  - `Term`: what a clause prescribes as imprisonment. Either an RPC penalty by name (`rpc p`, for PD 1612, RA 9262, RA 10175), a range in years, months and days (`years lo hi`, for RA 9165, BP 22, RA 3019), `life` (life imprisonment, which RA 9165 names and the RPC does not), or `death`.
  - `Fine`: a peso range `lo hi`, or a multiple of an amount (BP 22's "not less than but not more than double the amount of the check").
  - `Joins`: how imprisonment and fine combine: `and`, `or`, `andOr` (court's choice of either or both).
  - `Clause`: `law`, `section`, `offense` (a short label), `prison : Option Term`, `fine : Option Fine`, `joins`, and `value : Option (Nat × Option Nat)` for a clause that applies to a peso bracket of property value (PD 1612). One clause per penalty the text prescribes, as the text stands today.
  - `clauses : List Clause`: every penalty clause of the six laws. Each entry has a `cite` of the words that fix it.
  - `higherDegree : Penalty → Option Penalty`: one step up the Art. 71 scale, the inverse of `lowerDegree` where both exist. RA 10175 Sec. 6 ("one (1) degree higher than that provided for by the Revised Penal Code") uses it.
  - `IslRule`: `rpcLaw` or `specialLaw`, the two rules of Act No. 4103 Sec. 1. `islRange rule t` gives the ranges of the minimum and maximum terms for a prescribed `Term` under that rule, or `none` when the rule gives none. Under `specialLaw`, both terms lie within the range the law fixes. Under `rpcLaw`, the existing `PhLaw.Isl.minRange` and `maxRange` apply (with no circumstances).
  - `islExcluded : Term → Bool`: Sec. 2's exclusions (death, life imprisonment, a maximum of one year or less) applied to a `Term`.
  - `barredByRa9346 : Term → Bool`: the term includes death, which RA 9346 bars.
  - Theorems: `higherDegree_lower` (going up then down returns the penalty on the scale), `islRange_special_within` (under `specialLaw` both terms stay inside the fixed range), and the findings' theorems.

- **Follows**: `PhLaw.Penalty` and `PhLaw.Isl` as built (`penalty-model` v3). Day counting is the same: one month is 30 days, one year 360.
- **Why each part exists**: the laws write penalties in two languages, RPC names and years, and Act No. 4103 Sec. 1 has one rule for each. `Term` keeps both, so a finding can show where the choice of rule changes the sentence. `value` is there because PD 1612 grades its penalty by the value of the property, and RA 10951 changed the RPC's value brackets but not PD 1612's.
- **Left out**:
  - Accessory penalties, disqualifications and confiscation, as in `penalty-model`.
  - Which ISL rule a court must use for a special law that names RPC penalties: that is case law. The model gives both and a finding states the difference.
  - Penalties in implementing rules.
  - Repealed text: only today's version. The history stays in the instruments.

## Interface

```lean
namespace PhLaw.Spl
open PhLaw.Penalty

inductive Term where
  | rpc (p : Penalty)
  | years (lo hi : Days)
  | life
  | death
  | lifeToDeath                   -- "life imprisonment to death", one penalty of two (RA 9165)
  | yearsToLife (lo : Days)       -- "twenty years and one day to life imprisonment" (RA 9165 Sec. 11)
  | shift (n : Int)               -- "one degree higher" / "two degrees lower" than a penalty fixed elsewhere
  deriving DecidableEq, Repr

inductive Fine where
  | pesos (lo hi : Nat)
  | multiple (lo hi : Nat)        -- times the amount involved
  | atLeast (lo : Nat)            -- no top printed (RA 10175 Sec. 8, RA 9165 Sec. 91)
  | multipleCap (lo hi cap : Nat) -- a multiple with a peso cap (BP 22: 0 to 2, at most 200,000)
  deriving DecidableEq, Repr

inductive Joins where
  | and | or | andOr
  deriving DecidableEq, Repr

structure Clause where
  law : String
  «section» : String                  -- `section` is a Lean keyword
  offense : String
  prison : Option Term
  fine : Option Fine
  joins : Joins
  value : Option (Nat × Option Nat)   -- peso bracket of property value, upper bound none = no limit
  deriving DecidableEq, Repr

def clauses : List Clause
def higherDegree : Penalty → Option Penalty
inductive IslRule where
  | rpcLaw | specialLaw
def islRange : IslRule → Term → Option (Span × Span)   -- (minimum range, maximum range)
def islExcluded : Term → Bool
def barredByRa9346 : Term → Bool

theorem higherDegree_lower (p q : Penalty) : higherDegree p = some q → lowerDegree q = some p
theorem islRange_special_within (lo hi : Days) (r : Span × Span) :
  islRange .specialLaw (.years lo hi) = some r → lo.n ≤ r.1.1.n ∧ r.2.2.n ≤ hi.n
end PhLaw.Spl
```

## Behavior

- Every `Clause` in `clauses` has a `cite` on the law's section at today's date with the words that fix its term, fine and joins.
- `higherDegree` of a penalty at the top of its scale is `none`; so is any penalty `lowerDegree` cannot reach. `lowerDegree` is not injective, so `higherDegree` takes the first whole penalty (scale 1, then scale 2) that `lowerDegree` brings down to the argument, then blocks of rungs, then the pair "reclusion perpetua to death".
- `islRange` is `none` for `lifeToDeath`, `yearsToLife` and `shift`; `islExcluded` is true for `lifeToDeath` and `yearsToLife`; `barredByRa9346` is true for `death` and `lifeToDeath`. `islRange .specialLaw (.rpc p)` is the span of `p` for both ranges; `islRange .rpcLaw (.years _ _)` is `none`.
- `Fine.pesos 0 hi` is "not more than hi" with no lower figure printed. BP 22's fine is `multipleCap 0 2 200000`: no figure follows "not less than" in either saved copy.
- Expected findings (the worker proves or drops each): RA 9165 clauses with death, barred by RA 9346; BP 22's one-year maximum excluded by Act No. 4103 Sec. 2; the two ISL rules giving different minimum ranges for a clause written in RPC names (PD 1612, RA 9262); PD 1612's value brackets against the RPC's after RA 10951.

## Changes

- v1: initial.
- v2: from the `spl-penalties` change request: `Term.lifeToDeath`, `Term.yearsToLife`, `Term.shift`, `Fine.atLeast`, `Fine.multipleCap`, the `«section»` field name, and the `higherDegree` choice rule. The law text needs each. `approved:` cleared until the user agrees.
