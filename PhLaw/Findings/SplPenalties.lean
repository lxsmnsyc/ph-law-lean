import PhLaw.Spl
import PhLaw.Isl
import PhLaw.Rpc
import PhLaw.Penalty.Cites
import PhLaw.Statutes.Ra9346
import PhLaw.Ra10175

/-!
# Findings from the penalty clauses of the six special penal laws

`PhLaw.Spl.clauses` holds the penalty clauses of RA 9165, RA 10175, BP 22, RA 3019, PD 1612 and RA 9262,
each tied by `cite` to its words (`PhLaw/Spl/*.lean`). The findings here set them against the
Revised Penal Code's scale (`PhLaw.Penalty`), the Indeterminate Sentence Law (`PhLaw.Isl`) and
RA 9346. A `cite` fails to compile when its quote is absent on its date, and a theorem states what
the model gives.

Act No. 4103 Sec. 1 has two rules, one for an offense "punished by the Revised Penal Code" and one for
an offense "punished by any other law". Which one governs a special law that writes its penalty in
the Code's names is a question of reading, and these findings give both. None uses case law.
-/

namespace PhLaw.Findings.SplPenalties
open PhLaw PhLaw.Penalty PhLaw.Isl PhLaw.Spl

/-- The heading of the last version of an article. -/
def lastHeading (a : Article) : Option String := a.history.getLast?.map (·.heading)

/-- The clauses whose prison term the predicate holds for. -/
def having (cs : List Clause) (f : Term → Bool) : List Clause := cs.filter fun c => c.prison.any f

/-! ## 1. RA 9165 still prescribes death, which RA 9346 prohibits -/

cite ra9346_prohibits : ra9346.sec1 says "The imposition of the penalty of death is hereby prohibited."
cite ra9346_in_lieu : ra9346.sec2 says "(b) the penalty of life imprisonment, when the law violated does not make use of the nomenclature of the penalties of the Revised Penal Code."
cite ra9165_sec29_death : ra9165.sec29 at 2026-01-01 says "shall suffer the penalty of death"
cite ra9165_sec98_minor : ra9165.sec98 at 2026-01-01 says "Where the offender is a minor, the penalty for acts punishable by life imprisonment to death provided herein shall be reclusion perpetua to death."
cite ra9165_sec4_life_to_death : ra9165.sec4 at 2026-01-01 says "The penalty of life imprisonment to death and a fine ranging from Five hundred thousand pesos (P500,000.00) to Ten million pesos (P10,000,000.00)"

/-- Eleven clauses of RA 9165 include death, in Secs. 4, 5, 6 (twice), 8, 11, 16, 19, 27, 29 and 98; the
other five laws have none. Sec. 98 (a minor offender) is the only clause of RA 9165 in the Code's names,
the pair "reclusion perpetua to death". -/
theorem ra9165_death_clauses :
    ((having Ra9165.clauses barredByRa9346).map (·.«section»)
      = ["4", "5", "6", "6", "8", "11", "16", "19", "27", "29", "98"]) ∧
    (having (Ra10175.clauses ++ Bp22.clauses ++ Ra3019.clauses ++ Pd1612.clauses ++ Ra9262.clauses)
      barredByRa9346 = []) ∧
    ((having Ra9165.clauses fun t => match t with | .rpc _ => true | _ => false)
      = (Ra9165.clauses.filter fun c => c.«section» == "98")) ∧
    ((Ra9165.clauses.filter fun c => c.«section» == "98").map (·.prison)
      = [some (.rpc (.indivPair .reclusionPerpetua .death))]) := by
  decide +kernel

/-- Sec. 29 prescribes death and nothing else, and Sec. 6's proximate-cause clause death and a fine. The
other eight prescribe "life imprisonment to death", of which life imprisonment is already in the
range. -/
theorem ra9165_death_alone :
    (having Ra9165.clauses (· == .death)).map (·.«section») = ["6", "29"] ∧
    (having Ra9165.clauses (· == .lifeToDeath)).map (·.«section»)
      = ["4", "5", "6", "8", "11", "16", "19", "27"] := by
  decide +kernel

/-- RA 9346 Sec. 2: in lieu of death, life imprisonment for a law that does not use the Code's
names. A term that is death is barred; the same term with death left out is not. -/
theorem barred_terms :
    barredByRa9346 .death = true ∧ barredByRa9346 .lifeToDeath = true ∧
    barredByRa9346 .life = false ∧ barredByRa9346 (.yearsToLife (days 20 0 1)) = false ∧
    barredByRa9346 (.rpc (.indivPair .reclusionPerpetua .death)) = true ∧
    barredByRa9346 (.rpc (.indiv .reclusionPerpetua)) = false := by
  decide +kernel

/-! ## 2. BP 22's maximum is the limit of Sec. 2 of the Indeterminate Sentence Law -/

cite bp22_one_year : bp22.sec1 at 2026-01-01 says "imprisonment of not less than thirty days but not more than one (1) year"

/-- A maximum of exactly one year is excluded, one day more is not. Both BP 22 clauses are excluded. So
is none of RA 3019's: Sec. 9(b), up to one year and six months, is not. RA 9262 Secs. 12 (six months),
21 (thirty days) and 44 (one year) are, with the three clauses of Sec. 6 that prescribe arresto mayor. -/
theorem bp22_one_year_excluded :
    (Bp22.clauses.all fun c => c.prison.any islExcluded) ∧
    islExcluded (.years ⟨30⟩ ⟨360⟩) = true ∧ islExcluded (.years ⟨30⟩ ⟨361⟩) = false ∧
    (having Ra3019.clauses islExcluded).map (·.offense) = [] ∧
    (having Ra9262.clauses islExcluded).map (·.«section»)
      = ["6", "6", "6", "12", "21", "44"] ∧
    islRange .specialLaw (.years ⟨30⟩ ⟨360⟩) = some ((⟨30⟩, ⟨360⟩), (⟨30⟩, ⟨360⟩)) := by
  decide +kernel

/-! ## 3. The two rules of Sec. 1 give different ranges for the Code's names -/

cite isl_sec1_rpc : act4103.sec1 says "in imposing a prison sentence for an offense punished by the Revised Penal Code, or its amendments"
cite isl_sec1_other : act4103.sec1 says "and if the offense is punished by any other law, the court shall sentence the accused to an indeterminate sentence, the maximum term of which shall not exceed the maximum fixed by said law and the minimum shall not be less than the minimum term prescribed by the same"
cite ra9262_prision_mayor : ra9262.sec6 at 2026-01-01 says "(e) Acts falling under Section 5(g) shall be punished by prision mayor"
cite pd1612_prision_correccional : pd1612.sec3 at 2026-01-01 says "b) The penalty of prision correccional in its medium and maximum periods"

/-- The terms written in the Code's names. -/
def rpcTerms (cs : List Clause) : List Term :=
  cs.filterMap fun c => match c.prison with
    | some (.rpc p) => some (.rpc p)
    | _ => none

/-- Twenty-one clauses write their penalty in the Code's names: six of RA 10175, seven of PD 1612
and eight of RA 9262. Under the two rules the minimum range is not the same for any of them, and the
maximum range is not the same for seventeen. The twenty-second, RA 9165 Sec. 98 (reclusion perpetua to
death), is left out: it includes death, and neither rule gives it a range. -/
theorem rules_differ :
    (rpcTerms (Ra10175.clauses ++ Pd1612.clauses ++ Ra9262.clauses)).length = 21 ∧
    (rpcTerms (Ra10175.clauses ++ Pd1612.clauses ++ Ra9262.clauses)).all (fun t =>
      (islRange .rpcLaw t).map (·.1) != (islRange .specialLaw t).map (·.1)) ∧
    ((rpcTerms (Ra10175.clauses ++ Pd1612.clauses ++ Ra9262.clauses)).filter fun t =>
      (islRange .rpcLaw t).map (·.2) != (islRange .specialLaw t).map (·.2)).length = 17 ∧
    (rpcTerms Ra9165.clauses).length = 1 ∧
    islRange .rpcLaw (.rpc (.indivPair .reclusionPerpetua .death)) = none ∧
    islRange .specialLaw (.rpc (.indivPair .reclusionPerpetua .death)) = none := by
  decide +kernel

/-- Prision mayor (RA 9262 Sec. 6(e)): under the rule for the Code the minimum is from 6 months and
1 day to 6 years (prision correccional) and the maximum is the medium period, 8 years and 1 day to
10 years; under the rule for other laws both are within 6 years and 1 day to 12 years. -/
theorem prision_mayor_two_ranges :
    islRange .rpcLaw (.rpc (.div .prisionMayor))
      = some ((days 0 6 1, days 6 0 0), (days 8 0 1, days 10 0 0)) ∧
    islRange .specialLaw (.rpc (.div .prisionMayor))
      = some ((days 6 0 1, days 12 0 0), (days 6 0 1, days 12 0 0)) := by
  decide +kernel

/-- Prision correccional in its medium and maximum periods (PD 1612 Sec. 3(b)): the Code's rule lets
the minimum run from 4 months and 1 day to 2 years and 4 months (arresto mayor in its maximum period to
prision correccional in its minimum period); the other rule keeps it at 2 years, 4 months and 1 day or more. -/
theorem prision_correccional_periods :
    (islRange .rpcLaw (.rpc (.divPeriods .prisionCorreccional .medium .maximum))).map (·.1)
      = some (days 0 4 1, days 2 4 0) ∧
    (islRange .specialLaw (.rpc (.divPeriods .prisionCorreccional .medium .maximum))).map (·.1)
      = some (days 2 4 1, days 6 0 0) := by
  decide +kernel

/-- A term in years has no range under the rule for the Code. -/
theorem years_no_rpc_range (lo hi : Days) : islRange .rpcLaw (.years lo hi) = none := rfl

/-! ## 4. RA 9165 writes the span of reclusion temporal in years -/

cite ra9165_sec4_precursor : ra9165.sec4 at 2026-01-01 says "The penalty of imprisonment ranging from twelve (12) years and one (1) day to twenty (20) years and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person, who, unless authorized by law, shall import any controlled precursor"

/-- Sixteen clauses of RA 9165 prescribe imprisonment "from twelve years and one day to twenty years", the
span of reclusion temporal (Art. 27). Written in years, the span has the special-law ranges only: the
minimum is not lower than 12 years and 1 day. Written as reclusion temporal it would give, under the
Code's rule, a minimum from 6 years and 1 day to 12 years. -/
theorem ra9165_reclusion_temporal_span :
    (having Ra9165.clauses (· == .years (days 12 0 1) (days 20 0 0))).length = 16 ∧
    range .reclusionTemporal = (days 12 0 1, days 20 0 0) ∧
    islRange .specialLaw (.years (days 12 0 1) (days 20 0 0))
      = islRange .specialLaw (.rpc (.div .reclusionTemporal)) ∧
    (islRange .rpcLaw (.rpc (.div .reclusionTemporal))).map (·.1) = some (days 6 0 1, days 12 0 0) ∧
    (islRange .specialLaw (.years (days 12 0 1) (days 20 0 0))).map (·.1)
      = some (days 12 0 1, days 20 0 0) := by
  decide +kernel

/-! ## 5. PD 1612's value brackets are the Code's before RA 10951 -/

cite art309_old_1 : rpc.art309 at 2017-09-15 says "The penalty of prision mayor in its minimum and medium periods, if the value of the thing stolen is more than 12,000 pesos but does not exceed 22,000 pesos"
cite art309_old_2 : rpc.art309 at 2017-09-15 says "The penalty of prision correccional in its medium and maximum periods, if the value of the thing stolen is more than 6,000 pesos but does not exceed 12,000 pesos"
cite art309_old_3 : rpc.art309 at 2017-09-15 says "The penalty of prision correccional in its minimum and medium periods, if the value of the property stolen is more than 200 pesos but does not exceed 6,000 pesos"
cite art309_old_4 : rpc.art309 at 2017-09-15 says "Arresto mayor in its medium period to prision correccional in its minimum period, if the value of the property stolen is over 50 pesos but does not exceed 200 pesos"
cite art309_old_5 : rpc.art309 at 2017-09-15 says "Arresto mayor to its full extent, if such value is over 5 pesos but does not exceed 50 pesos"
cite art309_old_6 : rpc.art309 at 2017-09-15 says "Arresto mayor in its minimum and medium periods, if such value does not exceed 5 pesos"
cite art309_new_1 : rpc.art309 at 2026-01-01 says "The penalty of prisión mayor in its minimum and medium periods, if the value of the thing stolen is more than One million two hundred thousand pesos (₱1,200,000) but does not exceed Two million two hundred thousand pesos (₱2,200,000)"
cite art309_new_2 : rpc.art309 at 2026-01-01 says "The penalty of prisión correccional in its medium and maximum periods, if the value of the thing stolen is more than Six hundred thousand pesos (₱600,000) but does not exceed One million two hundred thousand pesos (₱1,200,000)"
cite art309_new_3 : rpc.art309 at 2026-01-01 says "The penalty of prisión correccional in its minimum and medium periods, if the value of the property stolen is more than Twenty thousand pesos (₱20,000) but does not exceed Six hundred thousand pesos (₱600,000)"
cite art309_new_4 : rpc.art309 at 2026-01-01 says "Arresto mayor in its medium period to prisión correccional in its minimum period, if the value of the property stolen is over Five thousand pesos (₱5,000) but does not exceed Twenty thousand pesos (₱20,000)"
cite art309_new_5 : rpc.art309 at 2026-01-01 says "Arresto mayor to its full extent, if such value is over Five hundred pesos (₱500) but does not exceed Five thousand pesos (₱5,000)"
cite art309_new_6 : rpc.art309 at 2026-01-01 says "Arresto mayor in its minimum and medium periods, if such value does not exceed Five hundred pesos (₱500)"
cite art309_new_step : rpc.art309 at 2026-01-01 says "and one (1) year for each additional One million pesos (₱1,000,000), but the total of the penalty which may be imposed shall not exceed twenty (20) years"
cite pd1612_step : pd1612.sec3 at 2026-01-01 says "adding one year for each additional 10,000 pesos; but the total penalty which may be imposed shall not exceed twenty years"
cite pd1612_termed : pd1612.sec3 at 2026-01-01 says "In such cases, the penalty shall be termed reclusion temporal"

/-- Art. 309 before RA 10951 (effective 2017-09-16): the brackets of value and their penalties. -/
def theftBefore : List ((Nat × Option Nat) × Penalty) :=
  [ ((12000, some 22000), .divPeriods .prisionMayor .minimum .medium),
    ((6000, some 12000), .divPeriods .prisionCorreccional .medium .maximum),
    ((200, some 6000), .divPeriods .prisionCorreccional .minimum .medium),
    ((50, some 200), .spanning (.prisionCorreccional, .minimum) (.arrestoMayor, .medium)),
    ((5, some 50), .div .arrestoMayor),
    ((0, some 5), .divPeriods .arrestoMayor .minimum .medium) ]

/-- Art. 309 as RA 10951 left it. -/
def theftAfter : List ((Nat × Option Nat) × Penalty) :=
  [ ((1200000, some 2200000), .divPeriods .prisionMayor .minimum .medium),
    ((600000, some 1200000), .divPeriods .prisionCorreccional .medium .maximum),
    ((20000, some 600000), .divPeriods .prisionCorreccional .minimum .medium),
    ((5000, some 20000), .spanning (.prisionCorreccional, .minimum) (.arrestoMayor, .medium)),
    ((500, some 5000), .div .arrestoMayor),
    ((0, some 500), .divPeriods .arrestoMayor .minimum .medium) ]

/-- A bracket of value holds for `v`: more than its lower bound, not more than its upper. -/
def holds (b : Nat × Option Nat) (v : Nat) : Bool := decide (b.1 < v) && b.2.all (v ≤ ·)

/-- The index of the first bracket of the list that holds for `v`. -/
def grade (bs : List (Nat × Option Nat)) (v : Nat) : Option Nat := bs.findIdx? (holds · v)

/-- The brackets of PD 1612 Sec. 3 are the Code's of before 2017, with the open top bracket added,
and RA 10951 multiplied each of the Code's by one hundred (including the 10,000 pesos of each added
year, which is 1,000,000). -/
theorem brackets_hundredfold :
    (Pd1612.clauses.filterMap (·.value))
      = (12000, some 22000) :: (22000, none) :: (theftBefore.tail.map (·.1)) ∧
    (theftBefore.map fun e => (e.1.1 * 100, e.1.2.map (· * 100))) = theftAfter.map (·.1) ∧
    theftBefore.map (·.2) = theftAfter.map (·.2) ∧
    10000 * 100 = 1000000 := by
  decide +kernel

/-- Three brackets name the same penalties in both laws (3(b), 3(c) and 3(d)). In the other three PD 1612
differs from the Code of before 2017: 3(a) is prision mayor in all its periods where the Code takes the
minimum and medium, and 3(e) and 3(f) are arresto mayor in the medium and in the minimum period where
the Code takes the full extent and the minimum and medium. -/
theorem penalties_compared :
    (List.zipWith (fun (c : Clause) (e : (Nat × Option Nat) × Penalty) =>
        decide (c.prison = some (.rpc e.2))) (Pd1612.clauses.eraseIdx 1) theftBefore)
      = [false, true, true, true, false, false] := by
  decide +kernel

/-- The same property, in the same pesos, is graded differently. Property worth 50,000 pesos is in
PD 1612's top bracket, whose penalty is the maximum period of prision mayor (10 years and 1 day to
12 years, with a year added for each further 10,000 pesos after 22,000), and in the Code's third bracket
since 2017, whose penalty is prision correccional in its minimum and medium periods (6 months and 1
day to 4 years and 2 months). -/
theorem fifty_thousand_pesos :
    grade (Pd1612.clauses.filterMap (·.value)) 50000 = some 1 ∧
    grade (theftAfter.map (·.1)) 50000 = some 2 ∧
    ((Pd1612.clauses.drop 1).head?.map (·.prison)
      = some (some (.rpc (.divPeriods .prisionMayor .maximum .maximum)))) ∧
    span (.divPeriods .prisionMayor .maximum .maximum) = some (days 10 0 1, days 12 0 0) ∧
    span (.divPeriods .prisionCorreccional .minimum .medium) = some (days 0 6 1, days 4 2 0) := by
  decide +kernel

/-- The total of PD 1612 Sec. 3(a) is capped at twenty years, the top of reclusion temporal, which is why
the section names the penalty reclusion temporal. Twelve years and eight more reach it. -/
theorem fence_cap_is_reclusion_temporal :
    (range .reclusionTemporal).2 = days 20 0 0 ∧
    (span (.divPeriods .prisionMayor .maximum .maximum)).map (·.2.n + 8 * 360) = some (days 20 0 0).n := by
  decide +kernel

/-! ## 6. RA 9262 Sec. 6: two degrees lower, and the floor -/

cite ra9262_two_lower : ra9262.sec6 at 2026-01-01 says "shall be punished by imprisonment of two degrees lower than the prescribed penalty for the consummated crime as specified in the preceding paragraph but shall in no case be lower than arresto mayor"
cite ra9262_prison_mayor : ra9262.sec6 at 2026-01-01 says "those constituting serious physical injuries shall have the penalty of prison mayor"

/-- Two steps down the scale of Art. 71. -/
def twoLower (p : Penalty) : Option Penalty := (lowerDegree p).bind lowerDegree

/-- Sec. 6 gives the consummated injuries prision mayor (serious), prision correccional (less serious)
and arresto mayor (slight), and an attempt two degrees lower, but not below arresto mayor. Two degrees
below prision mayor is arresto mayor. Two below prision correccional is destierro and two below arresto
mayor is arresto menor, both below arresto mayor on the scale (a higher rung is a lighter penalty), so
the floor decides the attempt of the other two kinds: arresto mayor for all three. -/
theorem attempt_floor :
    twoLower (.div .prisionMayor) = some (.div .arrestoMayor) ∧
    twoLower (.div .prisionCorreccional) = some (.div .destierro) ∧
    twoLower (.div .arrestoMayor) = some (.div .arrestoMenor) ∧
    slot .arrestoMayor .minimum < slot .destierro .maximum ∧
    slot .arrestoMayor .minimum < slot .arrestoMenor .maximum := by
  decide +kernel

/-- The text prints "prison mayor" for serious physical injuries. The model reads it as prision mayor,
the only name of Art. 25 it can be, and the clause has that penalty. -/
theorem ra9262_prison_mayor_read :
    (Ra9262.clauses.head?.map fun c => (c.prison, c.offense))
      = some (some (.rpc (.div .prisionMayor)), "Violence under Sec. 5(a) resulting in serious physical injuries") := by
  decide +kernel

/-! ## 7. RA 10175 Sec. 6: one degree higher, where the Code's names are -/

cite ra10175_sec6_higher : ra10175.sec6 at 2026-01-01 says "the penalty to be imposed shall be one (1) degree higher than that provided for by the Revised Penal Code, as amended, and special laws, as the case may be"
cite ra10175_sec8_critical : ra10175.sec8 at 2026-01-01 says "the penalty of reclusion temporal or a fine of at least Five hundred thousand pesos (PhP500,000.00) up to maximum amount commensurate to the damage incurred or both, shall be imposed"

/-- One degree above prision mayor, the penalty of Sec. 8 for offenses against computer data and systems,
is reclusion temporal, which is the penalty Sec. 8 gives when the offense is against critical
infrastructure. One above reclusion temporal is reclusion perpetua, and above that death. -/
theorem sec8_critical_is_one_higher :
    higherDegree (.div .prisionMayor) = some (.div .reclusionTemporal) ∧
    higherDegree (.div .reclusionTemporal) = some (.indiv .reclusionPerpetua) ∧
    higherDegree (.indiv .reclusionPerpetua) = some (.indiv .death) ∧
    higherDegree (.indiv .death) = none ∧
    ((Ra10175.clauses.drop 6).head?.map (·.prison) = some (some (.rpc (.div .reclusionTemporal)))) ∧
    ((Ra10175.clauses.drop 4).head?.map (·.prison) = some (some (.rpc (.div .prisionMayor)))) := by
  decide +kernel

/-- Sec. 6 reaches "special laws" too, but a degree is a step of the Code's scale. Of the six laws, BP 22
and RA 3019 write every penalty in years, and RA 9165 does so but for Sec. 98 (the minor's reclusion
perpetua to death, which has no degree above it), so the model has no degree above any of their
clauses. PD 1612, RA 9262 and RA 10175 write theirs in the Code's names, and
one degree up is computed for four of the seven clauses of PD 1612: those of a whole penalty or of two
or three of its periods, as in Art. 61. The others (a part of one period, or none) lower or raise to no
one penalty of the model. -/
theorem sec6_degrees_only_for_names :
    ((Ra9165.clauses.filter fun c => c.«section» != "98") ++ Bp22.clauses ++ Ra3019.clauses).all (fun c =>
        c.prison.all fun t => match t with | .rpc _ => false | _ => true) ∧
    higherDegree (.indivPair .reclusionPerpetua .death) = none ∧
    ((having Pd1612.clauses fun t => match t with | .rpc p => (higherDegree p).isSome | _ => false).length = 4)
    ∧ higherDegree (.div .arrestoMayor) = some (.div .prisionCorreccional) := by
  decide +kernel

/-! ## 8. RA 10175 names a repealed law for the penalty of child pornography -/

cite sec4_names_ra9775 : ra10175.sec4 at 2026-01-01 says "defined and punishable by Republic Act No. 9775 or the Anti-Child Pornography Act of 2009, committed through a computer system: Provided, That the penalty to be imposed shall be (1) one degree higher than that provided for in Republic Act No. 9775"
cite sec8_names_ra9775 : ra10175.sec8 at 2026-01-01 says "shall be punished with the penalties as enumerated in Republic Act No. 9775"
cite sec8_one_higher_9775 : ra10175.sec8 at 2026-01-01 says "Provided, That the penalty to be imposed shall be one (1) degree higher than that provided for in Republic Act No. 9775, if committed through a computer system"

/-- The two clauses of Secs. 4(c)(2) and 8 that name RA 9775 prescribe only "one degree higher" than
the penalty of that law, with no fine and no figure of their own. RA 11930 Sec. 44 repealed RA 9775
(`data/ra10175/amendments.json`), so the penalty they raise is no longer in any law of this repo's. -/
theorem child_pornography_only_relative :
    ((Ra10175.clauses.filter fun c => c.offense.startsWith "Child pornography").map
      fun c => (c.«section», c.prison, c.fine)) = [("4", some (.shift 1), none), ("8", some (.shift 1), none)] := by
  decide +kernel

/-! ## 9. RA 10175 Sec. 9 points at Sec. 7 for fines, which are in Sec. 8 -/

cite sec9_names_sec7 : ra10175.sec9 at 2026-01-01 says "the juridical person shall be held liable for a fine equivalent to at least double the fines imposable in Section 7 up to a maximum of Ten million pesos (PhP10,000,000.00)"
cite sec7_has_no_fine : ra10175.sec7 at 2026-01-01 says "A prosecution under this Act shall be without prejudice to any liability for violation of any provision of the Revised Penal Code, as amended, or special laws."

/-- Sec. 9 doubles "the fines imposable in Section 7", but Sec. 7 is one sentence about other laws and
imposes none; the fines are in Sec. 8, headed "Penalties.". No clause of RA 10175 is in Sec. 7. -/
theorem sec9_names_sec7_without_fines :
    lastHeading ra10175.sec7 = some "Liability under Other Laws." ∧
    lastHeading ra10175.sec8 = some "Penalties." ∧
    (Ra10175.clauses.filter fun c => c.«section» == "7") = [] ∧
    ((Ra10175.clauses.filter fun c => c.«section» == "9").map (·.fine))
      = [some (.pesos 0 10000000), some (.pesos 0 5000000)] := by
  decide +kernel

/-! ## 10. RA 3019 Sec. 9(a): "six years and one month" -/

cite ra3019_sec9a : ra3019.sec9 at 2026-01-01 says "shall be punished with imprisonment for not less than six years and one month nor more than fifteen years"

/-- The range of Sec. 9(a) starts at six years and one month, 29 days after prision mayor starts
(six years and one day) and ends at fifteen years, inside reclusion temporal. It is not a penalty of the
Code, so only the rule for other laws gives it ranges. -/
theorem ra3019_range :
    (Ra3019.clauses.head?.map (·.prison)) = some (some (.years (days 6 1 0) (days 15 0 0))) ∧
    (days 6 1 0).n = (range .prisionMayor).1.n + 29 ∧
    (days 15 0 0).n ≤ (range .reclusionTemporal).2.n ∧
    (range .reclusionTemporal).1.n ≤ (days 15 0 0).n ∧
    islRange .specialLaw (.years (days 6 1 0) (days 15 0 0))
      = some ((days 6 1 0, days 15 0 0), (days 6 1 0, days 15 0 0)) := by
  decide +kernel

/-! ## 11. BP 22's fine: no lower figure, a cap -/

cite bp22_blank_fine : bp22.sec1 at 2026-01-01 says "a fine of not less than but not more than double the amount of the check which fine shall in no case exceed Two Hundred Thousand Pesos"

/-- The text prints "not less than" with nothing after it. The model gives the fine a lower bound of 0
times the amount and not more than 2 times, with the 200,000-peso cap. -/
theorem bp22_fine :
    Bp22.clauses.map (·.fine) = [some (.multipleCap 0 2 200000), some (.multipleCap 0 2 200000)] ∧
    Bp22.clauses.map (·.joins) = [.andOr, .andOr] := by
  decide +kernel

/-! ## 12. The model's own theorems -/

/-- The theorems of the contract and its examples. -/
theorem model_examples :
    ((clauses.filter (·.law == "bp22")).map (·.prison)
      = [some (.years ⟨30⟩ ⟨360⟩), some (.years ⟨30⟩ ⟨360⟩)]) ∧
    islRange .specialLaw (.years (days 6 1 0) (days 15 0 0))
      = some ((days 6 1 0, days 15 0 0), (days 6 1 0, days 15 0 0)) ∧
    barredByRa9346 (.rpc (.indivPair .reclusionPerpetua .death)) = true := by
  decide +kernel

end PhLaw.Findings.SplPenalties
