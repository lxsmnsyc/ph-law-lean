import PhLaw.Rpc
import PhLaw.Penalty
import PhLaw.Statutes.Ra9346

/-!
# Findings on the code's amendment history

Timeline facts, each stated over two or more dates. A `cite` checks that a
quote is in the article on a date. A theorem compares two dates or counts
over every article.
-/
namespace PhLaw.Findings.History
open PhLaw

/-! ## Articles changed most often -/

/-- Art. 142 has 9 dated versions, and no article has more. -/
theorem art142_most_versions :
    rpc.art142.history.length = 9 ∧
    rpc.articles.all (fun a => decide (a.history.length ≤ 9)) = true := by
  decide +kernel

/-- Art. 142 is the only article with 9 versions. -/
theorem art142_only_article_with_nine :
    (rpc.articles.filter (fun a => decide (a.history.length = 9))).length = 1 := by
  decide +kernel

/-! ## Death penalty: never removed from the text, widened by RA 7659 -/

-- The Constitution took effect on 1987-02-02. The wording is the same the day before
-- and on the last day before RA 7659.
cite treason_before_const : rpc.art114 at 1987-02-01 says "shall be punished by reclusion temporal to death"
cite treason_after_const : rpc.art114 at 1993-12-30 says "shall be punished by reclusion temporal to death"
cite treason_ra7659 : rpc.art114 at 1993-12-31 says "shall be punished by reclusion perpetua to death"
cite murder_before_ra7659 : rpc.art248 at 1993-12-30 says "reclusion temporal in its maximum period to death"
cite murder_ra7659 : rpc.art248 at 1993-12-31 says "reclusion perpetua, to death"
cite treason_today : rpc.art114 at 2026-01-01 says "reclusion perpetua to death"
cite art211A_absent_before : rpc.art211A at 1993-12-30 is repealed

/-- No edit between the Constitution and RA 7659 touches Art. 114. -/
theorem art114_same_through_const :
    rpc.art114.at (date! 1987-02-01) = rpc.art114.at (date! 1993-12-30) := by
  decide +kernel

/-! ## Art. 81: lethal injection after RA 9346 -/

cite art81_ra8177 : rpc.art81 at 1996-03-20 says "by lethal injection"
cite art81_today : rpc.art81 at 2026-01-01 says "by lethal injection"
cite ra9346_repeals_ra8177 : ra9346.sec1 says "Act Designating Death by Lethal Injection is hereby repealed"

/-- RA 8177's text of Art. 81 is the text today, 30 years later. -/
theorem art81_unchanged_since_ra8177 :
    rpc.art81.at (date! 1996-03-20) = rpc.art81.at (date! 2026-01-01) := by
  decide +kernel

/-! ## Art. 125: PD 1404 text until EO 191 -/

cite art125_pd1404_1986 : rpc.art125 at 1986-11-09 says "and to be visited by his immediate relatives"
cite art125_pd1404_after_eo59 : rpc.art125 at 1986-11-24 says "and to be visited by his immediate relatives"
cite art125_pd1404_eve : rpc.art125 at 1987-06-09 says "and to be visited by his immediate relatives"

/-- The text of 1986-11-09 and 1987-06-09 is the same: EO 59 (1986-11-10) left it. -/
theorem art125_same_across_eo59 :
    rpc.art125.at (date! 1986-11-09) = rpc.art125.at (date! 1987-06-09) := by
  decide +kernel

/-- EO 191 (1987-06-10) removes the PD 1404 wording. -/
theorem art125_eo191_removes_pd1404 :
    rpc.art125 ⊨[1987-06-09] "and to be visited by his immediate relatives" ∧
    ¬ rpc.art125 ⊨[1987-06-10] "and to be visited by his immediate relatives" := by
  decide +kernel

/-! ## Art. 202: vagrancy before and after RA 10158 -/

cite vagrants_before : rpc.art202 at 2012-05-28 says "The following are vagrants"
cite vagrants_ra10158_kept_prostitutes : rpc.art202 at 2012-05-29 says "women who, for money or profit, habitually indulge in sexual intercourse"
cite art202_repealed_ra11862 : rpc.art202 at 2022-07-15 is repealed
cite art202_before_ra11862 : rpc.art202 at 2022-07-14 says "habitually indulge in sexual intercourse"

/-- RA 10158 removes the list of vagrants and keeps the prostitute clause. -/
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
cite seduction12 : rpc.art337 at 2022-03-22 says "over twelve years and under eighteen years of age"
cite seduction16 : rpc.art337 at 2022-03-23 says "sixteen and over but under eighteen years of age"

/-- RA 11648 moves the age in Art. 266-A from twelve to sixteen and in Art. 337 likewise. -/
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

/-- PD 970 adds the second penalty and it ends when PD 1834 replaces the article. -/
theorem pd970_second_penalty_span :
    ¬ rpc.art138 ⊨[1976-07-23] "The penalty of prision mayor or fine ranging from six thousand" ∧
    rpc.art138 ⊨[1976-07-24] "The penalty of prision mayor or fine ranging from six thousand" ∧
    rpc.art138 ⊨[1981-01-15] "The penalty of prision mayor or fine ranging from six thousand" ∧
    ¬ rpc.art138 ⊨[1981-01-16] "The penalty of prision mayor or fine ranging from six thousand" := by
  decide +kernel

/-- PD 970 calls its penalty an increase, but every period of prision mayor is lighter
than the minimum period of reclusion temporal (a larger rung is lighter). -/
theorem pd970_not_an_increase :
    Penalty.slot .prisionMayor .maximum > Penalty.slot .reclusionTemporal .minimum := by
  decide

end PhLaw.Findings.History
