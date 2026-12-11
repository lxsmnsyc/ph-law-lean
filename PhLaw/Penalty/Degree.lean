import PhLaw.Penalty.Basic

/-!
# Penalty model: degrees, application and the three-fold rule

Every penalty of scale 1 sits on a numbered ladder of 22 rungs: death 0,
reclusion perpetua 1, then the three periods of each divisible penalty
(heaviest period first, 3 rungs each, rungs 2 to 19), public censure 20, fine 21.
A divisible penalty with periods is a block of consecutive rungs. The penalty
next lower in degree (Art. 61, rules 1 to 4; rule 5 by analogy for other blocks)
is the block that starts at the rung after the lightest rung of the given penalty.
It is one rung wide when that rung is not a period, two rungs wide when the given
penalty is two periods (rule 4, and rule 5 for two periods of one penalty), and
three rungs wide otherwise.
-/

namespace PhLaw.Penalty

def periodIdx : Period → Nat
  | .maximum => 0
  | .medium => 1
  | .minimum => 2

def divIdx : Divisible → Nat
  | .reclusionTemporal => 0
  | .prisionMayor => 1
  | .prisionCorreccional => 2
  | .arrestoMayor => 3
  | .destierro => 4
  | .arrestoMenor => 5

/-- Rung of one period of a divisible penalty (2 to 19). -/
def slot (d : Divisible) (p : Period) : Nat := 2 + 3 * divIdx d + periodIdx p

/-- The period at a rung from 2 to 19. -/
def slotOf (r : Nat) : Divisible × Period :=
  ( match (r - 2) / 3 with
    | 0 => .reclusionTemporal
    | 1 => .prisionMayor
    | 2 => .prisionCorreccional
    | 3 => .arrestoMayor
    | 4 => .destierro
    | _ => .arrestoMenor,
    match (r - 2) % 3 with
    | 0 => .maximum
    | 1 => .medium
    | _ => .minimum )

def indivRung : Indivisible → Nat
  | .death => 0
  | .reclusionPerpetua => 1

/-- Heaviest and lightest rung of a penalty of scale 1. -/
def toRungs : Penalty → Option (Nat × Nat)
  | .indiv p => some (indivRung p, indivRung p)
  | .indivPair l g => some (indivRung g, indivRung l)
  | .div d => some (slot d .maximum, slot d .minimum)
  | .divPeriods d lo hi => some (slot d hi, slot d lo)
  | .spanning (d1, p1) (d2, p2) => some (slot d1 p1, slot d2 p2)
  | .censure => some (20, 20)
  | .fine _ => some (21, 21)
  | _ => none

/-- The penalty that occupies rungs `a` to `b` (heaviest to lightest), if there is one. -/
def ofRungs (a b : Nat) : Option Penalty :=
  if b < a then none
  else if a = 0 ∧ b = 0 then some (.indiv .death)
  else if a = 1 ∧ b = 1 then some (.indiv .reclusionPerpetua)
  else if 2 ≤ a ∧ b ≤ 19 then
    let (d1, p1) := slotOf a
    let (d2, p2) := slotOf b
    if d1 = d2 then
      if p1 = .maximum ∧ p2 = .minimum then some (.div d1)
      else some (.divPeriods d1 p2 p1)
    else some (.spanning (d1, p1) (d2, p2))
  else if a = 20 ∧ b = 20 then some .censure
  else if a = 21 ∧ b = 21 then some (.fine 0)
  else none

/-- Rung of a penalty of scale 2. -/
def toRung2 : Penalty → Option Nat
  | .perpetualAbsoluteDisqualification => some 0
  | .temporaryAbsoluteDisqualification => some 1
  | .suspension => some 2
  | .censure => some 3
  | .fine _ => some 4
  | _ => none

def ofRung2 : Nat → Option Penalty
  | 0 => some .perpetualAbsoluteDisqualification
  | 1 => some .temporaryAbsoluteDisqualification
  | 2 => some .suspension
  | 3 => some .censure
  | 4 => some (.fine 0)
  | _ => none

/-- Art. 61 and Art. 71: the penalty one degree lower, or `none` when the
scale ends or the result is not one penalty of this model. A penalty of two
periods lowers to the two periods below it (Art. 61 rule 4, and rule 5 by analogy
for two periods of one penalty). A pair of indivisible penalties is not two periods:
it lowers to the whole next divisible penalty (rule 1). Other blocks of periods lower
to three periods. At the bottom of the scale, arresto menor medium and maximum lowers
to `none` on purpose: rungs 19 and 20 are arresto menor minimum and public censure,
which form no one penalty of this model. Fines are lowered by Art. 75, which this
model leaves out. -/
def lowerDegree (p : Penalty) : Option Penalty :=
  match toRungs p with
  | some (h, l) =>
    let n := l + 1
    ofRungs n (if 2 ≤ n ∧ n ≤ 19 then (if 2 ≤ h ∧ l = h + 1 then n + 1 else n + 2) else n)
  | none =>
    match toRung2 p with
    | some r => ofRung2 (r + 1)
    | none => none

/-- Art. 64 for a block of three periods that starts at rung `h` and has the
penalty `self`. Circumstances offset one another by number: this is a model choice,
since the text says "according to their relative weight". Rule 5 (the next lower
penalty) needs two or more mitigating and no aggravating circumstance, so it is not
applied after an offset. -/
def applyBlock (self : Penalty) (h aggravating mitigating : Nat) : Penalty :=
  let c := min aggravating mitigating
  let a := aggravating - c
  let m := mitigating - c
  let pick := fun k : Nat => (ofRungs (h + k) (h + k)).getD self
  if 1 ≤ a then pick 0
  else if aggravating = 0 ∧ 2 ≤ mitigating then (lowerDegree self).getD (pick 2)
  else if 1 ≤ m then pick 2
  else pick 1

/-- Art. 63 for a penalty of two indivisible penalties. -/
def applyPair (lesser greater : Indivisible) (aggravating mitigating : Nat) : Penalty :=
  if 1 ≤ aggravating - min aggravating mitigating then .indiv greater else .indiv lesser

/-- Art. 63 (indivisible) and Art. 64 (three periods, of one penalty or of two).
Other shapes are returned unchanged: Arts. 65, 66, 75 and 77 are not modelled. -/
def apply : Penalty → (aggravating mitigating : Nat) → Penalty
  | .indiv p, _, _ => .indiv p
  | .indivPair l g, a, m => applyPair l g a m
  | .div p, a, m => applyBlock (.div p) (slot p .maximum) a m
  | .spanning (d1, p1) (d2, p2), a, m =>
    if slot d2 p2 = slot d1 p1 + 2 then applyBlock (.spanning (d1, p1) (d2, p2)) (slot d1 p1) a m
    else .spanning (d1, p1) (d2, p2)
  | q, _, _ => q

/-- Art. 70: the 40-year cap. -/
@[reducible] def cap : Days := days 40 0 0

/-- Art. 70: perpetual penalties count as thirty years. -/
@[reducible] def perpetualService : Days := days 30 0 0

/-- Art. 70 with the length of the most severe penalty given: the sum, three times
that length and 40 years all bound the total time served. -/
def threeFoldAround (severest : Nat) (ds : List Days) : Days :=
  let total := ds.foldl (fun s d => s + d.n) 0
  ⟨min total (min (3 * severest) cap.n)⟩

/-- Art. 70 reading "most severe" as the longest penalty. -/
def threeFold (ds : List Days) : Days :=
  threeFoldAround (ds.foldl (fun s d => max s d.n) 0) ds

end PhLaw.Penalty
