import PhLaw.Penalty.Degree

/-!
# Penalty model: theorems

Each theorem names the article it checks. The counterexamples are theorems too.
-/

namespace PhLaw.Penalty

/-! ## Art. 27 and Art. 76: the three periods -/

def InRange (d : Divisible) (n : Nat) : Prop :=
  (range d).1.n ≤ n ∧ n ≤ (range d).2.n

def InPeriod (d : Divisible) (p : Period) (n : Nat) : Prop :=
  (period d p).1.n ≤ n ∧ n ≤ (period d p).2.n

/-- The three periods of `d` start where the range starts, follow one another
day after day and end where the range ends. -/
def tiles (d : Divisible) : Bool :=
  (period d .minimum).1.n == (range d).1.n
  && (period d .minimum).2.n + 1 == (period d .medium).1.n
  && (period d .medium).2.n + 1 == (period d .maximum).1.n
  && (period d .maximum).2.n == (range d).2.n

theorem tiles_of_ne_arrestoMayor (d : Divisible) (h : d ≠ .arrestoMayor) : tiles d = true := by
  cases d <;> first | decide | exact absurd rfl h

/-- Art. 76 for every divisible penalty except arresto mayor: each day of the
Art. 27 range lies in exactly one period, and each period lies in the range. -/
theorem periods_cover (d : Divisible) (h : d ≠ .arrestoMayor) (n : Nat) :
    InRange d n ↔ (InPeriod d .minimum n ∨ InPeriod d .medium n ∨ InPeriod d .maximum n) := by
  cases d <;> first | exact absurd rfl h | (simp only [InRange, InPeriod]; omega)

theorem periods_disjoint (d : Divisible) (n : Nat) :
    (InPeriod d .minimum n → ¬ InPeriod d .medium n)
    ∧ (InPeriod d .medium n → ¬ InPeriod d .maximum n)
    ∧ (InPeriod d .minimum n → ¬ InPeriod d .maximum n) := by
  cases d <;> simp only [InPeriod] <;> omega

/-- Counterexample. The Art. 76 table gives the minimum period of arresto mayor as
"From 1 to 2 months". Read in days it starts on day 30, one day before the range of
Art. 27 ("one month and one day"). Day 30 is in the minimum period and not in the range. -/
theorem arrestoMayor_period_outside_range :
    InPeriod .arrestoMayor .minimum 30 ∧ ¬ InRange .arrestoMayor 30 := by
  simp only [InPeriod, InRange]
  omega

/-- Day 30 is also the last day of arresto menor (Art. 27, "one day to thirty days"). -/
theorem arrestoMayor_day30_in_arrestoMenor : InRange .arrestoMenor 30 := by
  simp only [InRange]
  decide

theorem arrestoMayor_tiles_fails : tiles .arrestoMayor = false := by decide

/-- The only gap is that one day: the other three joints of arresto mayor tile. -/
theorem arrestoMayor_other_joints :
    (period .arrestoMayor .minimum).2.n + 1 = (period .arrestoMayor .medium).1.n
    ∧ (period .arrestoMayor .medium).2.n + 1 = (period .arrestoMayor .maximum).1.n
    ∧ (period .arrestoMayor .maximum).2.n = (range .arrestoMayor).2.n
    ∧ (period .arrestoMayor .minimum).1.n + 1 = (range .arrestoMayor).1.n := by
  decide

/-- Art. 27: the ranges of the five divisible penalties that are on the scale
of Art. 71 (destierro shares the range of prision correccional) join with no gap. -/
theorem ranges_adjacent :
    (range .reclusionTemporal).1.n = (range .prisionMayor).2.n + 1
    ∧ (range .prisionMayor).1.n = (range .prisionCorreccional).2.n + 1
    ∧ (range .prisionCorreccional).1.n = (range .arrestoMayor).2.n + 1
    ∧ (range .arrestoMayor).1.n = (range .arrestoMenor).2.n + 1 := by
  decide

theorem range_destierro_eq_prisionCorreccional :
    range .destierro = range .prisionCorreccional := by decide

/-! ## Art. 61 and Art. 71: degrees -/

theorem ofRungs_big (a b : Nat) (h : 22 ≤ b) : ofRungs a b = none := by
  unfold ofRungs
  repeat' (first | rfl | omega | split)

theorem ofRungs_toRungs_small :
    ∀ a, a < 22 → ∀ b, b < 22 →
      (match ofRungs a b with
        | some q => toRungs q == some (a, b)
        | none => true) = true := by
  decide

theorem ofRungs_toRungs {a b : Nat} {q : Penalty} (h : ofRungs a b = some q) :
    toRungs q = some (a, b) := by
  have hb : b < 22 := by
    rcases Nat.lt_or_ge b 22 with hb | hb
    · exact hb
    · rw [ofRungs_big a b hb] at h
      cases h
  have ha : a < 22 := by
    rcases Nat.lt_or_ge a 22 with ha | ha
    · exact ha
    · have : b < a := by omega
      simp [ofRungs, this] at h
  have := ofRungs_toRungs_small a ha b hb
  rw [h] at this
  simpa using this

theorem toRung2_ofRung2 {r : Nat} {q : Penalty} (h : ofRung2 r = some q) :
    toRung2 q = some r := by
  match r, h with
  | 0, h => cases h; rfl
  | 1, h => cases h; rfl
  | 2, h => cases h; rfl
  | 3, h => cases h; rfl
  | 4, h => cases h; rfl
  | r + 5, h => simp [ofRung2] at h

/-- Art. 61 and Art. 71: the penalty one degree lower is never heavier. It is
strictly lighter: its heaviest rung lies below the lightest rung of the given
penalty, on scale 1 or on scale 2. -/
theorem lowerDegree_lighter {p q : Penalty} (hq : lowerDegree p = some q) :
    (∃ l h, (toRungs p).map Prod.snd = some l ∧ (toRungs q).map Prod.fst = some h ∧ l < h)
    ∨ (∃ r s, toRung2 p = some r ∧ toRung2 q = some s ∧ r < s) := by
  unfold lowerDegree at hq
  split at hq
  · rename_i h0 l hl
    have hr := ofRungs_toRungs hq
    left
    refine ⟨l, l + 1, ?_, ?_, by omega⟩
    · simp [hl]
    · simp [hr]
  · split at hq
    · rename_i r hr
      right
      have := toRung2_ofRung2 hq
      exact ⟨r, r + 1, hr, this, by omega⟩
    · cases hq

/-- Art. 71 scale 1 and scale 2 are what `lowerDegree` follows. -/
theorem lowerDegree_follows_scale1 :
    (scale1.zip scale1.tail).all (fun x => lowerDegree x.1 == some x.2) = true := by decide

theorem lowerDegree_follows_scale2 :
    (scale2.zip scale2.tail).all (fun x => lowerDegree x.1 == some x.2) = true := by decide

theorem lowerDegree_fine : lowerDegree (.fine 5000) = none := by decide

/-- Art. 61, rules 4 and 5: a penalty of two periods lowers to the two periods right
below it on the scale, when both are periods of a divisible penalty. -/
theorem lowerDegree_two_periods {p : Penalty} {h : Nat} (hp : toRungs p = some (h, h + 1))
    (hh : 2 ≤ h) (hn : h + 3 ≤ 19) : lowerDegree p = ofRungs (h + 2) (h + 3) := by
  have h17 : h ≤ 17 := by omega
  simp [lowerDegree, hp, h17, hh]

/-- Art. 61, rule 4: estafa (Art. 315, first paragraph), prision correccional maximum to
prision mayor minimum, lowers to prision correccional minimum and medium. -/
theorem lowerDegree_rule4_estafa :
    lowerDegree (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .maximum))
      = some (.divPeriods .prisionCorreccional .minimum .medium) := by
  decide

/-- Art. 61, rule 5 (by analogy): theft (Art. 309), prision correccional minimum and
medium, lowers to arresto mayor medium and maximum. -/
theorem lowerDegree_rule5_theft :
    lowerDegree (.divPeriods .prisionCorreccional .minimum .medium)
      = some (.divPeriods .arrestoMayor .medium .maximum) := by
  decide

/-- Art. 61, rule 1: "reclusion perpetua to death" lowers to the whole of reclusion
temporal, not to two of its periods. -/
theorem lowerDegree_indivPair_rule1 :
    lowerDegree (.indivPair .reclusionPerpetua .death) = some (.div .reclusionTemporal) := by
  decide

/-- Art. 61, rule 5 (by analogy): prision mayor in its medium and maximum periods is two
periods of one penalty, which none of rules 1 to 4 names. The model lowers it by the
rule 4 pattern to the two periods below: the minimum period of prision mayor and the
maximum period of prision correccional. -/
theorem lowerDegree_rule5_analogy_example :
    lowerDegree (.divPeriods .prisionMayor .medium .maximum)
      = some (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .maximum)) := by
  decide

/-- Art. 61, rule 5 (by analogy): the maximum period of reclusion temporal alone is
lowered to the medium and minimum periods of reclusion temporal and the maximum
period of prision mayor, by the rule 3 pattern. -/
theorem lowerDegree_rule5_analogy_shape :
    lowerDegree (.divPeriods .reclusionTemporal .maximum .maximum)
      = some (.spanning (.reclusionTemporal, .medium) (.prisionMayor, .maximum)) := by
  decide

/-- Lower on the Art. 71 scale is not shorter. Scale 1 puts destierro right after
arresto mayor, so the degree below arresto mayor is destierro, whose Art. 27 range
(about 5.5 years) is far longer than that of arresto mayor (5 months). -/
theorem lowerDegree_arrestoMayor_longer :
    lowerDegree (.div .arrestoMayor) = some (.div .destierro)
    ∧ (range .arrestoMayor).2.n - (range .arrestoMayor).1.n
        < (range .destierro).2.n - (range .destierro).1.n := by
  decide

/-! ## Art. 63 and Art. 64: applying the penalty -/

/-- The cases Art. 63 spells out, for two indivisible penalties: one aggravating
circumstance only (rule 1), none (rule 2), mitigating without aggravating (rule 3),
both kinds (rule 4). -/
def art63Covered (aggravating mitigating : Nat) : Bool :=
  (aggravating == 1 && mitigating == 0) || aggravating == 0
  || (1 ≤ aggravating && 1 ≤ mitigating)

/-- Gap in the wording. Rule 1 reads "only one aggravating circumstance". The cases no
rule covers are exactly two or more aggravating circumstances with no mitigating one. -/
theorem art63_gap (a m : Nat) : art63Covered a m = false ↔ 2 ≤ a ∧ m = 0 := by
  simp only [art63Covered]
  simp
  omega

/-- The model fills that gap with the greater penalty. -/
theorem applyPair_two_aggravating (l g : Indivisible) :
    apply (.indivPair l g) 2 0 = .indiv g := by
  simp [apply, applyPair]

/-- Art. 63, rule 2: no circumstances, the lesser penalty. -/
theorem apply_pair_none (l g : Indivisible) : apply (.indivPair l g) 0 0 = .indiv l := by
  simp [apply, applyPair]

/-- Art. 63, first paragraph: a single indivisible penalty is applied whatever the circumstances. -/
theorem apply_indiv (p : Indivisible) (a m : Nat) : apply (.indiv p) a m = .indiv p := rfl

theorem pick_div (p : Divisible) :
    ofRungs (slot p .maximum) (slot p .maximum) = some (.divPeriods p .maximum .maximum)
    ∧ ofRungs (slot p .maximum + 1) (slot p .maximum + 1) = some (.divPeriods p .medium .medium)
    ∧ ofRungs (slot p .maximum + 2) (slot p .maximum + 2) = some (.divPeriods p .minimum .minimum) := by
  cases p <;> decide

/-- Art. 64, rule 1 and rule 4: as many mitigating as aggravating circumstances
gives the medium period. -/
theorem apply_div_equal (p : Divisible) (k : Nat) :
    apply (.div p) k k = .divPeriods p .medium .medium := by
  obtain ⟨_, h1, _⟩ := pick_div p
  simp [apply, applyBlock, h1]
  intro h h2
  omega

/-- Art. 64, rule 3 and rule 6: any aggravating circumstance beyond the mitigating ones
gives the maximum period, and no more. -/
theorem apply_div_aggravated (p : Divisible) (a m : Nat) (h : m < a) :
    apply (.div p) a m = .divPeriods p .maximum .maximum := by
  obtain ⟨h0, _, _⟩ := pick_div p
  have : 1 ≤ a - min a m := by omega
  simp [apply, applyBlock, this, h0]

/-- Art. 64, rule 2: one mitigating circumstance only gives the minimum period. -/
theorem apply_div_mitigated (p : Divisible) :
    apply (.div p) 0 1 = .divPeriods p .minimum .minimum := by
  obtain ⟨_, _, h2⟩ := pick_div p
  simp [apply, applyBlock, h2]

/-- Art. 64, rule 5: two or more mitigating circumstances and no aggravating one give
the penalty next lower, as far as there is one. -/
theorem apply_div_rule5 (p : Divisible) (m : Nat) (h : 2 ≤ m) :
    apply (.div p) 0 m
      = (lowerDegree (.div p)).getD (.divPeriods p .minimum .minimum) := by
  obtain ⟨_, _, h2⟩ := pick_div p
  simp [apply, applyBlock, h2, h]

/-- Rule 5 needs no aggravating circumstance. One aggravating and three mitigating
circumstances offset to two mitigating ones, which give the minimum period, not a lower degree. -/
theorem apply_div_offset_not_rule5 (p : Divisible) :
    apply (.div p) 1 3 = .divPeriods p .minimum .minimum := by
  obtain ⟨_, _, h2⟩ := pick_div p
  simp [apply, applyBlock, h2]

/-- Art. 64 on three periods taken from two penalties: the three rungs are minimum,
medium and maximum in turn. -/
theorem apply_spanning_example :
    apply (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .medium)) 0 0
      = .divPeriods .prisionCorreccional .maximum .maximum
    ∧ apply (.spanning (.prisionMayor, .minimum) (.prisionCorreccional, .medium)) 1 0
      = .divPeriods .prisionMayor .minimum .minimum := by
  decide

/-- Art. 64, rule 6: the result is never heavier than the prescribed penalty in its
maximum period. The heaviest rung of the result is not above the heaviest rung of `div p`
(a larger rung is a lighter penalty). -/
theorem apply_div_not_heavier (p : Divisible) (a m : Nat) :
    ∃ h1, (toRungs (apply (.div p) a m)).map Prod.fst = some h1 ∧ slot p .maximum ≤ h1 := by
  have hmm : slot p .maximum ≤ slot p .minimum := by
    simp only [slot, periodIdx]; omega
  obtain ⟨h0, h1, h2⟩ := pick_div p
  simp only [apply, applyBlock]
  split
  · exact ⟨slot p .maximum, by simp [toRungs, h0], Nat.le_refl _⟩
  split
  · rcases hl : lowerDegree (.div p) with _ | q
    · exact ⟨slot p .minimum, by simp [toRungs, h2], hmm⟩
    · rcases lowerDegree_lighter hl with ⟨l, h, hl1, hq, hlt⟩ | ⟨r, s, hr, _, _⟩
      · have : l = slot p .minimum := by simpa [toRungs] using hl1.symm
        refine ⟨h, by simpa using hq, ?_⟩
        omega
      · simp [toRung2] at hr
  split
  · exact ⟨slot p .minimum, by simp [toRungs, h2], hmm⟩
  · exact ⟨slot p .medium, by simp [toRungs, h1], by simp only [slot, periodIdx]; omega⟩

/-- The rules of Art. 64 as written, as predicates on the counts of aggravating and
mitigating circumstances. Rule 6 holds for any count of aggravating ones; rule 7 sets
the extent inside a period and is left out. -/
def art64Rule (r aggravating mitigating : Nat) : Bool :=
  match r with
  | 1 => aggravating == 0 && mitigating == 0
  | 2 => aggravating == 0 && mitigating == 1
  | 3 => 1 ≤ aggravating && mitigating == 0
  | 4 => 1 ≤ aggravating && 1 ≤ mitigating
  | 5 => aggravating == 0 && 2 ≤ mitigating
  | _ => false

/-- Every pair of counts falls under at least one of rules 1 to 5 of Art. 64. -/
theorem art64_total (a m : Nat) : ∃ r, 1 ≤ r ∧ r ≤ 5 ∧ art64Rule r a m = true := by
  by_cases ha : a = 0
  · by_cases hm : m = 0
    · exact ⟨1, by omega, by omega, by simp [art64Rule, ha, hm]⟩
    · by_cases hm1 : m = 1
      · exact ⟨2, by omega, by omega, by simp [art64Rule, ha, hm1]⟩
      · exact ⟨5, by omega, by omega, by simp [art64Rule, ha]; omega⟩
  · by_cases hm : m = 0
    · exact ⟨3, by omega, by omega, by simp [art64Rule, hm]; omega⟩
    · exact ⟨4, by omega, by omega, by simp [art64Rule]; omega⟩

/-! ## Art. 70: successive service -/

theorem threeFold_le_cap (ds : List Days) : (threeFold ds).n ≤ cap.n := by
  unfold threeFold threeFoldAround
  dsimp only
  omega

theorem threeFold_le_sum (ds : List Days) :
    (threeFold ds).n ≤ ds.foldl (fun s d => s + d.n) 0 := by
  unfold threeFold threeFoldAround
  dsimp only
  omega

theorem threeFold_le_three_longest (ds : List Days) :
    (threeFold ds).n ≤ 3 * ds.foldl (fun s d => max s d.n) 0 := by
  unfold threeFold threeFoldAround
  dsimp only
  omega

theorem threeFold_nil : threeFold [] = ⟨0⟩ := by decide

/-- Art. 70: one perpetual penalty is served as thirty years. -/
theorem threeFold_one_perpetual : threeFold [perpetualService] = days 30 0 0 := by decide

/-- Art. 70: two perpetual penalties give 40 years, not 60 or 90. The cap binds
before three times the longest does. -/
theorem threeFold_two_perpetual : threeFold [perpetualService, perpetualService] = cap := by decide

/-- "Most severe" has two readings. Arresto mayor is more severe than destierro on the
Art. 70 scale, but destierro (6 years) is longer. For one arresto mayor of 6 months and
one destierro of 6 years, the scale reading caps the total at 18 months. The length
reading gives the full sum, 6 years and 6 months. -/
theorem threeFold_most_severe_readings :
    threeFoldAround (days 0 6 0).n [days 0 6 0, days 6 0 0] = days 1 6 0
    ∧ threeFold [days 0 6 0, days 6 0 0] = days 6 6 0
    ∧ art70Scale.idxOf (.div .arrestoMayor) < art70Scale.idxOf (.div .destierro) := by
  decide

/-! ## Art. 70 and Art. 71: two scales that disagree -/

/-- Art. 71 scale 1 puts destierro above arresto menor. Art. 70 puts it below. -/
theorem destierro_order_differs :
    scale1.idxOf (.div .destierro) < scale1.idxOf (.div .arrestoMenor)
    ∧ art70Scale.idxOf (.div .arrestoMenor) < art70Scale.idxOf (.div .destierro) := by
  decide

end PhLaw.Penalty
