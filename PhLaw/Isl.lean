import PhLaw.Rpc.Book2.Title08
import PhLaw.Rpc.Book2.Title10
import PhLaw.Penalty
import PhLaw.Statutes.Act4103

/-!
# Indeterminate Sentence Law (Act No. 4103) over the penalty model

Sec. 1 for offenses of the Revised Penal Code: the maximum term comes from the
penalty after circumstances (Arts. 63 and 64), the minimum from the range of the
penalty one degree lower than the prescribed one (Art. 61 and Art. 71).
Sec. 2 lists who is left out.

The model gives ranges, not one sentence. A sentence is a pair of terms, and a
pair is admitted when the minimum lies in the minimum range and the maximum in
the maximum range. Day counting is the penalty model's: 1 month = 30 days,
1 year = 360 days.

Reading choices:
- "Life imprisonment" in Sec. 2 is read as reclusion perpetua. The Code names no
  penalty "life imprisonment".
- Destierro is banishment, not a prison sentence, so Sec. 1 gives no maximum for it.
- Shapes that `apply` leaves unchanged (Arts. 65, 66 and 77 are not modelled) give the
  whole span of the prescribed penalty as the maximum range, an outer bound.
-/

namespace PhLaw.Isl
open PhLaw PhLaw.Penalty

/-! ## The text -/

cite sec1_prison_sentence : act4103.sec1 says "in imposing a prison sentence for an offense punished by the Revised Penal Code, or its amendments"
cite sec1_maximum : act4103.sec1 says "the maximum term of which shall be that which, in view of the attending circumstances, could be properly imposed under the rules of the said Code"
cite sec1_minimum : act4103.sec1 says "to a minimum which shall be within the range of the penalty next lower to that prescribed by the Code for the offense"
cite sec2_death_life : act4103.sec2 says "offenses punished with death penalty or life imprisonment"
cite sec2_treason : act4103.sec2 says "to those convicted of treason, conspiracy or proposal to commit treason"
cite sec2_misprision : act4103.sec2 says "to those convicted of misprision of treason, rebellion, sedition or espionage"
cite sec2_piracy : act4103.sec2 says "to those convicted of piracy"
cite sec2_habitual : act4103.sec2 says "to those who are habitual delinquents"
cite sec2_escaped : act4103.sec2 says "to those who shall have escaped from confinement or evaded sentence"
cite sec2_pardon : act4103.sec2 says "to those who having been granted conditional pardon by the Chief Executive shall have violated the terms thereof"
cite sec2_one_year : act4103.sec2 says "to those whose maximum term of imprisonment does not exceed one year"
cite sec2_final : act4103.sec2 says "nor to those already sentenced by final judgment at the time of approval of this Act"

/-! ## Sec. 1: the two ranges -/

/-- A closed interval of days. -/
abbrev Span := Days × Days

/-- The days a penalty covers, from its lightest day to its heaviest. Indivisible
penalties and the other shapes have no span in this model. -/
def span : Penalty → Option Span
  | .div d => some (range d)
  | .divPeriods d lo hi => some ((period d lo).1, (period d hi).2)
  | .spanning (d1, p1) (d2, p2) => some ((period d2 p2).1, (period d1 p1).2)
  | _ => none

/-- Destierro is banishment. A penalty that includes any of it is not a prison sentence. -/
def isBanishment : Penalty → Bool
  | .div .destierro => true
  | .divPeriods .destierro _ _ => true
  | .spanning (d1, _) (d2, _) => d1 == .destierro || d2 == .destierro
  | _ => false

/-- Sec. 1: the range of the maximum term. It is the span of the penalty that the Code's
rules give after the circumstances, when that penalty is a prison sentence. -/
def maxRange (prescribed : Penalty) (aggravating mitigating : Nat) : Option Span :=
  let q := apply prescribed aggravating mitigating
  if isBanishment q then none else span q

/-- Sec. 1: the range of the minimum term. It is the whole span of the penalty one
degree lower than the prescribed one, whatever the circumstances. When that penalty is
banishment (destierro) there is no minimum, because Sec. 1 speaks of a prison sentence.
For a prescribed penalty of two periods, `lowerDegree` gives the two periods below it
(Art. 61 rules 4 and 5). -/
def minRange (prescribed : Penalty) : Option Span :=
  (lowerDegree prescribed).bind fun q => if isBanishment q then none else span q

/-- An indeterminate sentence: the two terms the court names. -/
structure Sentence where
  minimum : Days
  maximum : Days

/-- `x` lies in the span `r`, and there is one. -/
def InSpan (r : Option Span) (x : Days) : Prop :=
  ∃ lo hi, r = some (lo, hi) ∧ lo.n ≤ x.n ∧ x.n ≤ hi.n

/-- Sec. 1: a sentence the section allows. The text does not say the minimum stays
at or below the maximum, but an indeterminate sentence needs it, so the model requires it. -/
def Admits (prescribed : Penalty) (aggravating mitigating : Nat) (s : Sentence) : Prop :=
  InSpan (minRange prescribed) s.minimum
  ∧ InSpan (maxRange prescribed aggravating mitigating) s.maximum
  ∧ s.minimum.n ≤ s.maximum.n

/-! ## Sec. 2: who is left out -/

/-- Sec. 2, first clause: offenses punished with death or life imprisonment.
Reclusion perpetua is read as life imprisonment. A penalty of two indivisible
penalties ("reclusion perpetua to death") is punished with death. -/
def excluded : Penalty → Bool
  | .indiv _ => true
  | .indivPair _ _ => true
  | _ => false

/-- The penalties Sec. 2 excludes, as a list. -/
def excludedPenalties : List Penalty :=
  [.indiv .death, .indiv .reclusionPerpetua, .indivPair .reclusionPerpetua .death]

/-- Sec. 2: facts about the offender. -/
structure Offender where
  treason : Bool := false
  misprision : Bool := false
  piracy : Bool := false
  habitual : Bool := false
  escaped : Bool := false
  pardonViolated : Bool := false
  finalBeforeAct : Bool := false

inductive Bar where
  | punishment | treason | misprision | piracy | habitual | escaped
  | pardon | oneYear | finalBeforeAct
  deriving DecidableEq, Repr

/-- One year, in the model's days. -/
@[reducible] def oneYear : Days := days 1 0 0

/-- Sec. 2: every clause that bars the Act, for an offender, a prescribed penalty
and a maximum term. -/
def bars (o : Offender) (prescribed : Penalty) (maximum : Days) : List Bar :=
  (if excluded prescribed then [Bar.punishment] else [])
  ++ (if o.treason then [Bar.treason] else [])
  ++ (if o.misprision then [Bar.misprision] else [])
  ++ (if o.piracy then [Bar.piracy] else [])
  ++ (if o.habitual then [Bar.habitual] else [])
  ++ (if o.escaped then [Bar.escaped] else [])
  ++ (if o.pardonViolated then [Bar.pardon] else [])
  ++ (if maximum.n ≤ oneYear.n then [Bar.oneYear] else [])
  ++ (if o.finalBeforeAct then [Bar.finalBeforeAct] else [])

/-- The Act applies when no clause of Sec. 2 bars it. -/
def Applies (o : Offender) (prescribed : Penalty) (maximum : Days) : Prop :=
  bars o prescribed maximum = []

/-! ## Theorems: Sec. 2 -/

/-- Sec. 2: the penalties it excludes are the indivisible ones and pairs of them, and
nothing else. -/
theorem excluded_iff (p : Penalty) :
    excluded p = true ↔ (∃ q, p = .indiv q) ∨ ∃ l g, p = .indivPair l g := by
  cases p <;> simp [excluded]

/-- The three penalties the Code has that Sec. 2 names: death, reclusion perpetua
(read as life imprisonment) and "reclusion perpetua to death". -/
theorem excludedPenalties_excluded : ∀ p ∈ excludedPenalties, excluded p = true := by
  decide

/-- Sec. 2 first clause: the model gives no indivisible penalty, or pair of them, a span, so
Sec. 1 gives it no maximum range. -/
theorem excluded_no_maxRange (p : Penalty) (a m : Nat) (h : excluded p = true) :
    maxRange p a m = none := by
  cases p with
  | indiv q => cases q <;> simp [maxRange, apply, isBanishment, span]
  | indivPair l g =>
    cases l <;> cases g <;>
      (simp only [maxRange, apply, applyPair]; by_cases hc : 1 ≤ a - min a m <;> simp [hc, isBanishment, span])
  | _ => simp [excluded] at h

/-- A clean offender is caught only by the penalty and the one-year clause. -/
theorem applies_clean (prescribed : Penalty) (maximum : Days) :
    Applies {} prescribed maximum ↔ excluded prescribed = false ∧ oneYear.n < maximum.n := by
  simp only [Applies, bars]
  cases h : excluded prescribed <;> simp <;> omega

/-- Each Sec. 2 clause about the offender bars the Act by itself. -/
theorem not_applies_treason (o : Offender) (p : Penalty) (t : Days) (h : o.treason = true) :
    ¬ Applies o p t := by
  simp [Applies, bars, h]

theorem not_applies_misprision (o : Offender) (p : Penalty) (t : Days) (h : o.misprision = true) :
    ¬ Applies o p t := by
  simp [Applies, bars, h]

theorem not_applies_piracy (o : Offender) (p : Penalty) (t : Days) (h : o.piracy = true) :
    ¬ Applies o p t := by
  simp [Applies, bars, h]

theorem not_applies_habitual (o : Offender) (p : Penalty) (t : Days) (h : o.habitual = true) :
    ¬ Applies o p t := by
  simp [Applies, bars, h]

theorem not_applies_escaped (o : Offender) (p : Penalty) (t : Days) (h : o.escaped = true) :
    ¬ Applies o p t := by
  simp [Applies, bars, h]

theorem not_applies_pardon (o : Offender) (p : Penalty) (t : Days) (h : o.pardonViolated = true) :
    ¬ Applies o p t := by
  simp [Applies, bars, h]

theorem not_applies_final (o : Offender) (p : Penalty) (t : Days) (h : o.finalBeforeAct = true) :
    ¬ Applies o p t := by
  simp [Applies, bars, h]

theorem not_applies_one_year (o : Offender) (p : Penalty) (t : Days) (h : t.n ≤ oneYear.n) :
    ¬ Applies o p t := by
  simp [Applies, bars, h]

/-! ## Theorems: Sec. 1 -/

/-- Unless two or more mitigating circumstances stand with no aggravating one (Art. 64,
rule 5), the penalty after circumstances is one period of the prescribed penalty. -/
theorem apply_div_period (d : Divisible) (a m : Nat) (h : ¬ (a = 0 ∧ 2 ≤ m)) :
    ∃ p, apply (.div d) a m = .divPeriods d p p := by
  obtain ⟨h0, h1, h2⟩ := pick_div d
  by_cases hlt : m < a
  · exact ⟨.maximum, apply_div_aggravated d a m hlt⟩
  by_cases heq : a = m
  · subst heq
    exact ⟨.medium, apply_div_equal d a⟩
  by_cases ha : a = 0
  · have hm : m = 1 := by omega
    subst ha hm
    exact ⟨.minimum, apply_div_mitigated d⟩
  · refine ⟨.minimum, ?_⟩
    have n1 : ¬ 1 ≤ a - min a m := by omega
    have n2 : ¬ (a = 0 ∧ 2 ≤ m) := h
    have y1 : 1 ≤ m - min a m := by omega
    simp [apply, applyBlock, n1, ha, y1, h2]

/-- Sec. 1 for reclusion temporal, prision mayor and prision correccional: when
circumstances leave the prescribed penalty in one of its periods, the minimum range lies
wholly below the maximum range. Every minimum is at most every maximum, so `Admits` never
rules a pair out on that ground. -/
theorem minimum_range_below_maximum_range (d : Divisible)
    (hd : d = .reclusionTemporal ∨ d = .prisionMayor ∨ d = .prisionCorreccional)
    (a m : Nat) (h : ¬ (a = 0 ∧ 2 ≤ m)) (x y : Days)
    (hx : InSpan (minRange (.div d)) x) (hy : InSpan (maxRange (.div d) a m) y) :
    x.n ≤ y.n := by
  obtain ⟨p, hp⟩ := apply_div_period d a m h
  obtain ⟨lo1, hi1, e1, l1, u1⟩ := hx
  obtain ⟨lo2, hi2, e2, l2, u2⟩ := hy
  simp only [maxRange, hp] at e2
  obtain ⟨lo1⟩ := lo1
  obtain ⟨hi1⟩ := hi1
  obtain ⟨lo2⟩ := lo2
  obtain ⟨hi2⟩ := hi2
  simp only at l1 u1 l2 u2
  rcases hd with rfl | rfl | rfl <;> cases p <;>
    simp [minRange, lowerDegree, toRungs, ofRungs, slot, slotOf, span, isBanishment,
      range, days, periodIdx, divIdx] at e1 e2 <;>
    omega

/-- Art. 64, rule 5, in the model: two mitigating circumstances and no aggravating one give
the whole penalty next lower, and the model takes the maximum range to be all of it. The text
puts the maximum "in the period that it may deem applicable", so the true maximum range is
one period of it. The minimum range covers the maximum range, whichever period is meant. -/
theorem rule5_minimum_range_covers_maximum_range (d : Divisible)
    (hd : d = .reclusionTemporal ∨ d = .prisionMayor ∨ d = .prisionCorreccional)
    (m : Nat) (h : 2 ≤ m) : minRange (.div d) = maxRange (.div d) 0 m := by
  rw [maxRange, apply_div_rule5 d m h]
  rcases hd with rfl | rfl | rfl <;> decide

/-- In the rule 5 case the minimum range reaches above some admitted maximums: for prision
mayor with two mitigating circumstances, 6 years is in the minimum range and 6 months and
1 day is in the maximum range. The pair is not admitted, since the minimum is higher. -/
theorem rule5_minimum_range_reaches_above_maximum :
    ∃ x y : Days, InSpan (minRange (.div .prisionMayor)) x
      ∧ InSpan (maxRange (.div .prisionMayor) 0 2) y ∧ y.n < x.n :=
  ⟨⟨2160⟩, ⟨181⟩,
    ⟨⟨181⟩, ⟨2160⟩, by decide, by decide, by decide⟩,
    ⟨⟨181⟩, ⟨2160⟩, by decide, by decide, by decide⟩,
    by decide⟩

/-- Arresto mayor: the penalty one degree lower on the Art. 71 scale is destierro,
which is not imprisonment. Sec. 1 gives arresto mayor no minimum range. -/
theorem arrestoMayor_no_minimum : minRange (.div .arrestoMayor) = none := by decide

/-- So no sentence for an offense punished with arresto mayor is admitted. -/
theorem arrestoMayor_not_admitted (a m : Nat) (s : Sentence) :
    ¬ Admits (.div .arrestoMayor) a m s := by
  rintro ⟨⟨lo, hi, e, _⟩, _⟩
  rw [arrestoMayor_no_minimum] at e
  cases e

/-- Whatever the circumstances, an admitted maximum for arresto mayor is at most one
year, so Sec. 2 would exclude it in any case. When rule 5 lowers the penalty to
destierro, which is banishment, there is no maximum range at all. -/
theorem arrestoMayor_maximum_within_one_year (a m : Nat) (y : Days)
    (hy : InSpan (maxRange (.div .arrestoMayor) a m) y) : y.n ≤ oneYear.n := by
  obtain ⟨lo2, hi2, e2, l2, u2⟩ := hy
  by_cases h : a = 0 ∧ 2 ≤ m
  · obtain ⟨rfl, hm⟩ := h
    simp [maxRange, apply_div_rule5 _ m hm, lowerDegree, toRungs, ofRungs, slot, slotOf,
      isBanishment, periodIdx, divIdx] at e2
  · obtain ⟨p, hp⟩ := apply_div_period .arrestoMayor a m h
    simp only [maxRange, hp] at e2
    obtain ⟨lo2⟩ := lo2
    obtain ⟨hi2⟩ := hi2
    simp only at l2 u2
    cases p <;>
      simp [span, isBanishment, days] at e2 ⊢ <;>
      omega

theorem arrestoMayor_never_applies (o : Offender) (a m : Nat) (s : Sentence)
    (hs : Admits (.div .arrestoMayor) a m s) : ¬ Applies o (.div .arrestoMayor) s.maximum :=
  not_applies_one_year o _ _
    (arrestoMayor_maximum_within_one_year a m s.maximum hs.2.1)

/-- Penalties of two periods. `apply` leaves them unchanged (Art. 65 is not modelled), so
for any circumstances the ranges are fixed. For the theft and estafa shapes below, the minimum
range lies wholly below the maximum range. -/
theorem two_period_minimum_range_below_maximum_range (a m : Nat) (x y : Days) :
    (InSpan (minRange (.divPeriods .prisionCorreccional .minimum .medium)) x →
      InSpan (maxRange (.divPeriods .prisionCorreccional .minimum .medium) a m) y → x.n ≤ y.n)
    ∧ (InSpan (minRange (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .maximum))) x →
      InSpan (maxRange (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .maximum)) a m) y
        → x.n ≤ y.n) := by
  have t1 : minRange (.divPeriods .prisionCorreccional .minimum .medium)
      = some (days 0 2 1, days 0 6 0) := by decide
  have t2 : maxRange (.divPeriods .prisionCorreccional .minimum .medium) a m
      = some (days 0 6 1, days 4 2 0) := by simp [maxRange, apply, isBanishment, span]
  have t3 : minRange (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .maximum))
      = some (days 0 6 1, days 4 2 0) := by decide
  have t4 : maxRange (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .maximum)) a m
      = some (days 4 2 1, days 8 0 0) := by
    simp [maxRange, apply, isBanishment, span, slot, periodIdx, divIdx, days]
  constructor
  · rintro ⟨lo, hi, e, l, u⟩ ⟨lo', hi', e', l', u'⟩
    rw [t1] at e
    rw [t2] at e'
    simp only [Option.some.injEq, Prod.mk.injEq] at e e'
    obtain ⟨rfl, rfl⟩ := e
    obtain ⟨rfl, rfl⟩ := e'
    simp at u l'
    omega
  · rintro ⟨lo, hi, e, l, u⟩ ⟨lo', hi', e', l', u'⟩
    rw [t3] at e
    rw [t4] at e'
    simp only [Option.some.injEq, Prod.mk.injEq] at e e'
    obtain ⟨rfl, rfl⟩ := e
    obtain ⟨rfl, rfl⟩ := e'
    simp at u l'
    omega

/-- The minimum range for two-period penalties is the one settled practice uses
(Corpuz v. People, 2014, en banc), since `lowerDegree` follows Art. 61 rules 4 and 5.
For estafa (prision correccional maximum to prision mayor minimum) it is prision
correccional minimum and medium, starting at 6 months and 1 day. For theft (prision
correccional minimum and medium) it is arresto mayor medium and maximum, starting at
2 months and 1 day. -/
theorem two_period_lowerDegree_matches_practice :
    minRange (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .maximum))
      = some ((period .prisionCorreccional .minimum).1, (period .prisionCorreccional .medium).2)
    ∧ minRange (.divPeriods .prisionCorreccional .minimum .medium)
      = some ((period .arrestoMayor .medium).1, (period .arrestoMayor .maximum).2) := by
  decide

/-! ## The penalties of the worked examples

Today's text of Arts. 309 and 315 (RA 10951 changed the peso amounts, not the penalty
words) and the same words the examples use. Art. 249 is read at the same date. The 1933 cites check
that the 1930 shapes of Arts. 309 and 315 have the same penalty words. -/

cite art249_reclusion_temporal : rpc.art249 at 2026-01-01 says "shall be deemed guilty of homicide and be punished by reclusion temporal"
cite art309_theft_correccional_min_med : rpc.art309 at 2026-01-01 says "The penalty of prisión correccional in its minimum and medium periods, if the value of the property stolen is more than Twenty thousand pesos"
cite art315_estafa_correccional_max_to_mayor_min : rpc.art315 at 2026-01-01 says "The penalty of prisión correccional in its maximum period to prisión mayor in its minimum period, if the amount of the fraud is over Two million four hundred thousand pesos"

cite art309_theft_1933 : rpc.art309 at 1933-01-01 says "The penalty of prision correccional in its minimum and medium periods, if the value of the property stolen is more than"
cite art315_estafa_1933 : rpc.art315 at 1933-01-01 says "The penalty of prision correccional in its maximum period to prision mayor in its minimum period, if the amount of the fraud is over"

/-! ## Worked examples

The three textbook cases, with no offender bar. Penalties are those the Code prescribes. -/

/-- Homicide (Art. 249): reclusion temporal, one mitigating circumstance, no aggravating one.
The maximum lies in the minimum period of reclusion temporal (12 years and 1 day to
14 years and 8 months). The minimum lies in the range of prision mayor
(6 years and 1 day to 12 years). -/
example : maxRange (.div .reclusionTemporal) 0 1 = some (days 12 0 1, days 14 8 0) := by decide
example : minRange (.div .reclusionTemporal) = some (days 6 0 1, days 12 0 0) := by decide
example : Admits (.div .reclusionTemporal) 0 1 ⟨days 8 0 0, days 12 1 0⟩ :=
  ⟨⟨days 6 0 1, days 12 0 0, by decide, by decide, by decide⟩,
   ⟨days 12 0 1, days 14 8 0, by decide, by decide, by decide⟩, by decide⟩
example : Applies {} (.div .reclusionTemporal) (days 12 1 0) := by
  simp [Applies, bars, excluded]

/-- Theft (Art. 309): prision correccional in its minimum and medium periods, no
circumstances. Art. 65 is not modelled, so the maximum range is the whole span of
the prescribed penalty (6 months and 1 day to 4 years and 2 months). The minimum
range is arresto mayor medium and maximum (2 months and 1 day to 6 months), see
`two_period_lowerDegree_matches_practice`. -/
example : maxRange (.divPeriods .prisionCorreccional .minimum .medium) 0 0
    = some (days 0 6 1, days 4 2 0) := by decide
example : minRange (.divPeriods .prisionCorreccional .minimum .medium)
    = some (days 0 2 1, days 0 6 0) := by decide
example : Admits (.divPeriods .prisionCorreccional .minimum .medium) 0 0
    ⟨days 0 3 0, days 2 4 0⟩ :=
  ⟨⟨days 0 2 1, days 0 6 0, by decide, by decide, by decide⟩,
   ⟨days 0 6 1, days 4 2 0, by decide, by decide, by decide⟩, by decide⟩

/-- Estafa (Art. 315, first paragraph): prision correccional in its maximum period to
prision mayor in its minimum period, no circumstances. The maximum range is the
whole span (4 years, 2 months and 1 day to 8 years). The minimum range is prision
correccional minimum and medium, 6 months and 1 day to 4 years and 2 months, see
`two_period_lowerDegree_matches_practice`. -/
example : maxRange (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .maximum)) 0 0
    = some (days 4 2 1, days 8 0 0) := by decide
example : minRange (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .maximum))
    = some (days 0 6 1, days 4 2 0) := by decide
example : Admits (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .maximum)) 0 0
    ⟨days 2 0 0, days 6 0 0⟩ :=
  ⟨⟨days 0 6 1, days 4 2 0, by decide, by decide, by decide⟩,
   ⟨days 4 2 1, days 8 0 0, by decide, by decide, by decide⟩, by decide⟩

end PhLaw.Isl
