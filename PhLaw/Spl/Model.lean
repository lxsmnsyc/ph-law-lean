import PhLaw.Penalty
import PhLaw.Isl

/-!
# Penalty clauses of the special penal laws: the model

A special penal law writes its penalty in one of two languages: the names of the Revised Penal
Code (`prision mayor`, `arresto mayor in its medium period`) or years and pesos. `Term` keeps both,
so that a theorem can set one against the other. Act No. 4103 Sec. 1 has one rule for offenses of
the Code and one for offenses of any other law; `islRange` gives the ranges that each rule leaves
for the minimum and the maximum term.

Day counting is the penalty model's: one month is 30 days and one year is 360 days.

The module holds no text of any law. The clauses are in `PhLaw.Spl.Ra9165` and the five modules like
it, each tied by `cite` to the words that fix it.
-/

namespace PhLaw.Spl
open PhLaw.Penalty PhLaw.Isl

/-- What a clause prescribes as imprisonment. -/
inductive Term where
  /-- A penalty by its name in the Revised Penal Code. -/
  | rpc (p : Penalty)
  /-- A range in years, months and days, ends included. -/
  | years (lo hi : Days)
  /-- Life imprisonment, which RA 9165 names and the Code does not. -/
  | life
  | death
  /-- "Life imprisonment to death" (RA 9165): one penalty of two. -/
  | lifeToDeath
  /-- "Twenty years and one day to life imprisonment" (RA 9165 Sec. 11): from `lo` up to life. -/
  | yearsToLife (lo : Days)
  /-- "One degree higher" (`1`) or "two degrees lower" (`-2`) than a penalty fixed elsewhere. -/
  | shift (n : Int)
  deriving DecidableEq, Repr

/-- A fine. A `lo` of 0 means the text prints no lower figure. -/
inductive Fine where
  | pesos (lo hi : Nat)
  /-- A multiple of the amount involved (BP 22: up to double the amount of the check). -/
  | multiple (lo hi : Nat)
  /-- A multiple with a cap in pesos (BP 22: "shall in no case exceed Two Hundred Thousand Pesos"). -/
  | multipleCap (lo hi cap : Nat)
  /-- "At least" `lo` pesos, with no figure for the top. -/
  | atLeast (lo : Nat)
  deriving DecidableEq, Repr

/-- How imprisonment and fine combine: both, either, or the court's choice of either or both. -/
inductive Joins where
  | and | or | andOr
  deriving DecidableEq, Repr

/-- One penalty a law prescribes. `value` is the bracket of the value of the property,
`(lo, some hi)` meaning "more than `lo`, not more than `hi`", and `none` for no upper limit. -/
structure Clause where
  law : String
  «section» : String
  offense : String
  prison : Option Term
  fine : Option Fine
  joins : Joins
  value : Option (Nat × Option Nat)
  deriving DecidableEq, Repr

/-- A clause, with no value bracket unless one is given. -/
def clause (law sec offense : String) (prison : Option Term) (fine : Option Fine) (joins : Joins)
    (value : Option (Nat × Option Nat) := none) : Clause :=
  { law := law, «section» := sec, offense := offense, prison := prison, fine := fine,
    joins := joins, value := value }

/-! ## One degree higher -/

/-- The penalties `higherDegree` looks through, whole penalties first: the penalties of both scales,
then every other block of rungs the degree ladder can name, then the pair "reclusion perpetua to
death". -/
def candidates : List Penalty :=
  scale1 ++ scale2
    ++ ((List.range 22).flatMap fun a => (List.range 22).filterMap fun b => ofRungs a b)
    ++ [.indivPair .reclusionPerpetua .death]

/-- One step up the scale of Art. 71: the first penalty in `candidates` that `lowerDegree` brings
down to `p`. A penalty at the top of its scale, or one that no penalty lowers to, has none.
Whole penalties come first, so the penalty above prision mayor is reclusion temporal and not one
of its periods, and reclusion perpetua, not "reclusion perpetua to death", is above reclusion
temporal. -/
def higherDegree (p : Penalty) : Option Penalty :=
  candidates.find? fun q => decide (lowerDegree q = some p)

/-- Going up one degree and then down returns the penalty. -/
theorem higherDegree_lower (p q : Penalty) (h : higherDegree p = some q) :
    lowerDegree q = some p := by
  unfold higherDegree at h
  have := List.find?_some h
  simpa using this

/-! ## Act No. 4103 Sec. 1: the two rules -/

/-- The two rules of Sec. 1: for an offense punished by the Revised Penal Code, and for one
punished by any other law. -/
inductive IslRule where
  | rpcLaw | specialLaw
  deriving DecidableEq, Repr

/-- The ranges of the minimum and of the maximum term that a rule leaves for a prescribed term, or
`none` when it leaves none.

- `rpcLaw`: the model of `PhLaw.Isl` with no circumstances, for a penalty named in the Code.
- `specialLaw`: "the maximum term shall not exceed the maximum fixed by said law and the minimum
  shall not be less than the minimum term prescribed by the same", so both terms lie within the
  range the law fixes. A range with its end below its start fixes nothing. -/
def islRange : IslRule → Term → Option (Span × Span)
  | .rpcLaw, .rpc p =>
    match minRange p, maxRange p 0 0 with
    | some a, some b => some (a, b)
    | _, _ => none
  | .specialLaw, .rpc p => if isBanishment p then none else (span p).map fun s => (s, s)
  | .specialLaw, .years lo hi => if lo.n ≤ hi.n then some ((lo, hi), (lo, hi)) else none
  | _, _ => none

/-- Under the special-law rule both terms stay inside the range the law fixes. -/
theorem islRange_special_within (lo hi : Days) (r : Span × Span)
    (h : islRange .specialLaw (.years lo hi) = some r) : lo.n ≤ r.1.1.n ∧ r.2.2.n ≤ hi.n := by
  by_cases hl : lo.n ≤ hi.n
  · simp only [islRange, hl, ite_true, Option.some.injEq] at h
    subst h
    simp
  · simp [islRange, hl] at h

/-- Sec. 2 applied to a term: death, life imprisonment, and a maximum of one year or less. -/
def islExcluded : Term → Bool
  | .rpc p => excluded p || (match span p with
      | some (_, hi) => decide (hi.n ≤ oneYear.n)
      | none => false)
  | .years _ hi => decide (hi.n ≤ oneYear.n)
  | .life => true
  | .death => true
  | .lifeToDeath => true
  | .yearsToLife _ => true
  | .shift _ => false

/-- A penalty of the Code that includes death. -/
def hasDeath : Penalty → Bool
  | .indiv .death => true
  | .indivPair _ .death => true
  | _ => false

/-- The term includes death, which RA 9346 Sec. 1 prohibits. -/
def barredByRa9346 : Term → Bool
  | .death => true
  | .lifeToDeath => true
  | .rpc p => hasDeath p
  | _ => false

end PhLaw.Spl
