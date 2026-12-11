import PhLaw.Rpc
import PhLaw.Penalty
import PhLaw.Statutes.Ra9346
import PhLaw.Const.Part03Art3

/-!
# Findings on the code's amendment history

Timeline facts, each stated over two or more dates. A `cite` checks that a
quote is in the article on a date. A theorem compares two dates or counts
over every article.
-/
namespace PhLaw.Findings.History
open PhLaw

/-! ## Articles changed most often -/

/-- Art. 142 has 9 dated versions, no article has more, and Art. 136 has 8. -/
theorem art142_most_versions :
    rpc.art142.history.length = 9 ∧ rpc.art136.history.length = 8 ∧
    rpc.articles.all (fun a => decide (a.history.length ≤ 9)) = true := by
  decide +kernel

/-- Exactly one article has 9 dated versions (Art. 142, by the theorem above). -/
theorem art142_only_article_with_nine :
    (rpc.articles.filter (fun a => decide (a.history.length = 9))).length = 1 := by
  decide +kernel

/-! ## Death penalty: the text keeps it across the Constitution until RA 7659 -/

cite const_art3_sec19 : const.art3.sec19 says "Neither shall death penalty be imposed, unless, for compelling reasons involving heinous crimes, the Congress hereafter provides for it"
cite art211A_first_day : rpc.art211A at 1993-12-31 says "death"

-- The Constitution took effect on 1987-02-02. The wording is the same the day before
-- and on the last day before RA 7659.
cite treason_before_const : rpc.art114 at 1987-02-01 says "shall be punished by reclusion temporal to death"
cite treason_after_const : rpc.art114 at 1993-12-30 says "shall be punished by reclusion temporal to death"
cite treason_ra7659 : rpc.art114 at 1993-12-31 says "shall be punished by reclusion perpetua to death"
cite murder_before_ra7659 : rpc.art248 at 1993-12-30 says "reclusion temporal in its maximum period to death"
cite murder_ra7659 : rpc.art248 at 1993-12-31 says "reclusion perpetua, to death"
cite treason_today : rpc.art114 at 2026-01-01 says "reclusion perpetua to death"
cite art211A_absent_before : rpc.art211A at 1993-12-30 is repealed

/-- Art. 114 has the same text on 1987-02-01 and on 1993-12-30. -/
theorem art114_same_through_const :
    rpc.art114.at (date! 1987-02-01) = rpc.art114.at (date! 1993-12-30) := by
  decide +kernel

/-! ## Art. 81: lethal injection after RA 9346 -/

cite art81_ra8177 : rpc.art81 at 1996-03-20 says "by lethal injection"
cite art81_today : rpc.art81 at 2026-01-01 says "by lethal injection"
cite ra9346_repeals_ra8177 : ra9346.sec1 says "Act Designating Death by Lethal Injection is hereby repealed"

/-- Art. 81 has the same text on 1996-03-20 and on 2026-01-01. -/
theorem art81_unchanged_since_ra8177 :
    rpc.art81.at (date! 1996-03-20) = rpc.art81.at (date! 2026-01-01) := by
  decide +kernel

/-! ## Art. 125: PD 1404 text until EO 191 -/

cite art125_pd1404_1986 : rpc.art125 at 1986-11-09 says "and to be visited by his immediate relatives"
cite art125_pd1404_after_eo59 : rpc.art125 at 1986-11-24 says "and to be visited by his immediate relatives"
cite art125_pd1404_eve : rpc.art125 at 1987-06-09 says "and to be visited by his immediate relatives"

cite art125_ra1083_text : rpc.art125 at 1978-06-08 says "The penalties provided in the next preceding article shall be imposed upon the public officer"
cite art125_pd1404_first_day : rpc.art125 at 1978-06-09 says "and to be visited by his immediate relatives"

/-- Art. 125 has the same text on 1986-11-09 and on 1987-06-09. -/
theorem art125_same_across_eo59 :
    rpc.art125.at (date! 1986-11-09) = rpc.art125.at (date! 1987-06-09) := by
  decide +kernel

/-- The 1987-06-10 text lacks the PD 1404 clause and equals the 1978-06-08 text. -/
theorem art125_eo191_removes_pd1404 :
    rpc.art125 ⊨[1987-06-09] "and to be visited by his immediate relatives" ∧
    ¬ rpc.art125 ⊨[1987-06-10] "and to be visited by his immediate relatives" := by
  decide +kernel

theorem art125_eo191_restores_ra1083 :
    rpc.art125.at (date! 1987-06-10) = rpc.art125.at (date! 1978-06-08) := by
  decide +kernel

/-! ## Art. 202: vagrancy before and after RA 10158 -/

cite vagrants_before : rpc.art202 at 2012-05-28 says "The following are vagrants"
cite vagrants_ra10158_kept_prostitutes : rpc.art202 at 2012-05-29 says "women who, for money or profit, habitually indulge in sexual intercourse"
cite art202_repealed_ra11862 : rpc.art202 at 2022-07-15 is repealed
cite art202_before_ra11862 : rpc.art202 at 2022-07-14 says "habitually indulge in sexual intercourse"

/-- On 2012-05-28 the article has the list of vagrants, on 2012-05-29 it does not,
and the prostitute clause is in both. -/
theorem ra10158_drops_vagrants :
    rpc.art202 ⊨[2012-05-28] "The following are vagrants" ∧
    ¬ rpc.art202 ⊨[2012-05-29] "The following are vagrants" ∧
    ¬ rpc.art202 ⊨[2012-05-29] "no apparent means of subsistence" ∧
    rpc.art202 ⊨[2012-05-29] "habitually indulge in sexual intercourse" := by
  decide +kernel

/-! ## Rape: Art. 335 to Art. 266-A (RA 8353) -/

cite art335_last_day : rpc.art335 at 1997-10-21 says "Rape is committed by having carnal knowledge of a woman"
cite art335_gone : rpc.art335 at 1997-10-22 is repealed
cite art266A_not_yet : rpc.art266A at 1997-10-21 is repealed
cite art266A_first_day : rpc.art266A at 1997-10-22 says "Rape is committed"

/-! ## Age in rape and seduction: twelve until RA 11648 -/

cite age12_1932 : rpc.art335 at 1932-01-01 says "under twelve years of age"
cite age12_1993 : rpc.art335 at 1993-12-31 says "under twelve years of age or is demented"
cite age12_266A : rpc.art266A at 2022-03-22 says "under twelve (12) years of age or is demented"
cite age16_266A : rpc.art266A at 2022-03-23 says "under sixteen (16) years of age or is demented"
cite age12_266A_first_day : rpc.art266A at 1997-10-22 says "under twelve (12) years of age or is demented"
cite seduction12_1932 : rpc.art337 at 1932-01-01 says "over twelve years and under eighteen years of age"
cite simple_seduction12 : rpc.art338 at 2022-03-22 says "over twelve but under eighteen years of age"
cite simple_seduction16 : rpc.art338 at 2022-03-23 says "sixteen and over but under eighteen years of age"
cite seduction12 : rpc.art337 at 2022-03-22 says "over twelve years and under eighteen years of age"
cite seduction16 : rpc.art337 at 2022-03-23 says "sixteen and over but under eighteen years of age"

/-- Art. 266-A has "twelve" on 2022-03-22 and "sixteen" on 2022-03-23. Art. 337 has no "over twelve years" on 2022-03-23. -/
theorem ra11648_moves_age :
    rpc.art266A ⊨[2022-03-22] "under twelve (12) years of age" ∧
    ¬ rpc.art266A ⊨[2022-03-22] "under sixteen (16) years of age" ∧
    ¬ rpc.art266A ⊨[2022-03-23] "under twelve (12) years of age" ∧
    rpc.art266A ⊨[2022-03-23] "under sixteen (16) years of age" ∧
    ¬ rpc.art337 ⊨[2022-03-23] "over twelve years" := by
  decide +kernel

/-! ## PD 970: two penalties for the same acts, 1976-07-24 to 1981-01-15 -/

cite art138_pd942_penalty : rpc.art138 at 1976-07-24 says "The penalty of reclusion temporal in its minimum period shall be imposed upon any person who, without taking arms"
cite art138_pd970_penalty : rpc.art138 at 1976-07-24 says "The penalty of prision mayor or fine ranging from six thousand to twelve thousand pesos"
cite art138_before_pd970 : rpc.art138 at 1976-07-23 says "The penalty of reclusion temporal in its minimum period shall be imposed upon any person who, without taking arms"
cite art142_pd970_penalty : rpc.art142 at 1976-07-24 says "The penalty of prision mayor or fine ranging from six thousand to twelve thousand pesos"
cite art142_pd942_penalty : rpc.art142 at 1976-07-24 says "The penalty of prision mayor in its maximum period and a fine not exceeding 2,000 pesos"

/-- The PD 970 paragraph is absent on 1976-07-23, present on 1976-07-24 and 1981-01-15,
absent on 1981-01-16 (PD 1834), in Arts. 138 and 142. -/
theorem pd970_second_penalty_span :
    ¬ rpc.art138 ⊨[1976-07-23] "The penalty of prision mayor or fine ranging from six thousand" ∧
    rpc.art138 ⊨[1976-07-24] "The penalty of prision mayor or fine ranging from six thousand" ∧
    rpc.art138 ⊨[1981-01-15] "The penalty of prision mayor or fine ranging from six thousand" ∧
    ¬ rpc.art138 ⊨[1981-01-16] "The penalty of prision mayor or fine ranging from six thousand" ∧
    ¬ rpc.art142 ⊨[1976-07-23] "The penalty of prision mayor or fine ranging from six thousand" ∧
    rpc.art142 ⊨[1976-07-24] "The penalty of prision mayor or fine ranging from six thousand" ∧
    rpc.art142 ⊨[1981-01-15] "The penalty of prision mayor or fine ranging from six thousand" ∧
    ¬ rpc.art142 ⊨[1981-01-16] "The penalty of prision mayor or fine ranging from six thousand" := by
  decide +kernel

/-- On the model's ladder the maximum period of prision mayor has a larger rung (is lighter)
than the minimum period of reclusion temporal. -/
theorem pd970_not_an_increase :
    Penalty.slot .prisionMayor .maximum > Penalty.slot .reclusionTemporal .minimum := by
  decide

end PhLaw.Findings.History
