import PhLaw.Kernel.Article

/-
The numbering rule, for every instrument.

A unit id is one or more segments split by `.`. A segment is lower-case letters
(the label), then digits, then an optional suffix letter, with or without a
dash before it: `266-A`, `sec9-A`, `art9A.sec1`. A segment that is only a label
(`preamble`, `ordinance`) is fixed and has no number. The key of an id is the
list of its numbered segments, each as `32 * number + suffix`, where the suffix
is 0 for none, 1 for `A` or `a`, 2 for `B`, and so on. Labels are not part of
the key.

One key follows another when, at the first level where they differ, the number
is one higher with no suffix, or the number is the same and the suffix is one
further. Every deeper level of the new key is the first one, `1` with no
suffix. A repeated key, a skipped number and a skipped letter all fail. A
series is a list of keys that starts at a given key and follows the rule at
each step. A key in the `jumps` list of a series may also be the suffix `A` of
the next number, for a number that has no unsuffixed unit of its own (the
Constitution's Article IX is IX-A to IX-D).

Written for the kernel. The string work is slow there (about 6 ms for a short
id), so an id is parsed once per unit. `keysMatch` proves
that the generated keys are the keys of the real ids. Every per-date theorem then
runs on keys, which are plain `Nat` arithmetic.
-/
namespace PhLaw.numbering

/-- A key: one code per numbered segment. -/
abbrev Key := List Nat

def isLower (c : Nat) : Bool := decide (97 ≤ c) && decide (c ≤ 122)
def isUpper (c : Nat) : Bool := decide (65 ≤ c) && decide (c ≤ 90)
def isDigit (c : Nat) : Bool := decide (48 ≤ c) && decide (c ≤ 57)

/-- Splits the codes at `.` (46). `cur` holds the current segment reversed. -/
def splitDot : List Nat → List Nat → List (List Nat)
  | [], cur => [cur.reverse]
  | c :: cs, cur => if c == 46 then cur.reverse :: splitDot cs [] else splitDot cs (c :: cur)

/-- The leading run of codes that pass `p`, and the rest. -/
def span (p : Nat → Bool) : List Nat → List Nat × List Nat
  | [] => ([], [])
  | c :: cs =>
    if p c then
      match span p cs with
      | (a, b) => (c :: a, b)
    else ([], c :: cs)

def digitsVal (acc : Nat) : List Nat → Nat
  | [] => acc
  | c :: cs => digitsVal (acc * 10 + (c - 48)) cs

/-- The suffix of a segment: none, `A`, `-A`, `a`, `-a`. -/
def suffixOf : List Nat → Option Nat
  | [] => some 0
  | [c] => if isUpper c then some (c - 64) else if isLower c then some (c - 96) else none
  | [d, c] =>
    if d == 45 then (if isUpper c then some (c - 64) else if isLower c then some (c - 96) else none)
    else none
  | _ => none

/-- A segment: `none` when it does not fit, `some none` for a fixed segment,
`some (some code)` for a numbered one. -/
def parseSeg (cs : List Nat) : Option (Option Nat) :=
  match span isLower cs with
  | (lab, rest) =>
    match span isDigit rest with
    | ([], []) => if lab.isEmpty then none else some none
    | ([], _) => none
    | (ds, tail) =>
      match suffixOf tail with
      | some s => some (some (digitsVal 0 ds * 32 + s))
      | none => none

def parseSegs : List (List Nat) → Option Key
  | [] => some []
  | s :: ss =>
    match parseSeg s, parseSegs ss with
    | some (some k), some ks => some (k :: ks)
    | some none, some ks => some ks
    | _, _ => none

/-- The key of an id. `none` when the id does not fit the grammar. -/
def parse (id : String) : Option Key :=
  parseSegs (splitDot (id.toList.map Char.toNat) [])

/-- `c` is the next unit after `p` at one level. -/
def succCode (p c : Nat) : Bool :=
  (c / 32 == p / 32 + 1 && c % 32 == 0) || (c == p + 1 && c % 32 != 0)

/-- `c` is the suffix `A` of the integer after `p`'s. Allowed only for a jump. -/
def jumpCode (p c : Nat) : Bool := c / 32 == p / 32 + 1 && c % 32 == 1

/-- `c` follows `p`: see the header. `j` allows a jump at the differing level. -/
def follows (j : Bool) : Key → Key → Bool
  | p :: ps, c :: cs =>
    if p == c then follows j ps cs
    else (succCode p c || (j && jumpCode p c)) && cs.all (· == 32) && ps.length == cs.length
  | _, _ => false

def checkTail (jumps : List Key) : Key → List Key → Bool
  | _, [] => true
  | p, c :: cs => follows (jumps.contains c) p c && checkTail jumps c cs

/-- The series starts at the key `start`, and every key follows the one before. -/
def check (start : Key) (jumps : List Key) : List Key → Bool
  | [] => false
  | c :: cs => c == start && checkTail jumps c cs

/-- A unit with a first version dated on or before `d` exists on `d`, even
when its text is repealed. -/
def present (d : Date) (a : Article) : Bool :=
  match a.history with
  | [] => false
  | v :: _ => decide (v.date ≤ d)

/-- The keys of the articles that exist on `d`. `ks` has one key per article. -/
def keysAt (d : Date) : List Article → List Key → List Key
  | a :: as, k :: ks => if present d a then k :: keysAt d as ks else keysAt d as ks
  | _, _ => []

/-- The keys `ks` are the keys of the ids of the units `us`, one for one. `id`
reads the id of a unit. -/
def keysMatch {α : Type} (id : α → String) : List α → List Key → Bool
  | [], [] => true
  | u :: us, k :: ks => parse (id u) == some k && keysMatch id us ks
  | _, _ => false

theorem keysMatch_append {α : Type} (id : α → String) :
    ∀ (us vs : List α) (ks ls : List Key),
      keysMatch id us ks = true → keysMatch id vs ls = true →
      keysMatch id (us ++ vs) (ks ++ ls) = true := by
  intro us
  induction us with
  | nil =>
    intro vs ks ls h1 h2
    cases ks with
    | nil => simpa [keysMatch] using h2
    | cons k ks => simp [keysMatch] at h1
  | cons u us ih =>
    intro vs ks ls h1 h2
    cases ks with
    | nil => simp [keysMatch] at h1
    | cons k ks =>
      simp only [List.cons_append, keysMatch, Bool.and_eq_true] at h1 ⊢
      exact ⟨h1.1, ih vs ks ls h1.2 h2⟩

/-- A long list is checked in slices: the first `n` units, then the rest. -/
theorem keysMatch_split {α : Type} (id : α → String) (n : Nat) (us : List α) (ks : List Key)
    (h1 : keysMatch id (us.take n) (ks.take n) = true)
    (h2 : keysMatch id (us.drop n) (ks.drop n) = true) :
    keysMatch id us ks = true := by
  have h := keysMatch_append id _ _ _ _ h1 h2
  rwa [List.take_append_drop, List.take_append_drop] at h

end PhLaw.numbering
