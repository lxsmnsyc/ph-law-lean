import PhLaw.Nirc.IncomeTax

/-!
# Comparisons between the income tax schedules of Sec. 24(A)(2)

Each finding is a theorem about `PhLaw.Nirc.IncomeTax.tax`, for all incomes, with `cite`s for
the printed rows it rests on. The model leaves out personal exemptions (Sec. 35 before TRAIN),
the 8% option, passive income and withholding, so a crossover income here is a crossover of
the printed tables on taxable income, not of what a person pays.
-/

namespace PhLaw.Findings.NircTax
open PhLaw PhLaw.Nirc.IncomeTax

/-! ## TRAIN from 2023 against TRAIN 2018 to 2022 -/

cite train2018_first : nirc.sec24 at 2026-04-09 says "Over ₱250,000 but not over ₱400,000 | 20% of the excess over ₱250,000"
cite train2018_top : nirc.sec24 at 2026-04-09 says "Over ₱8,000,000 | ₱2,410,000 + 35% of the excess over ₱8,000,000"
cite train2023_first : nirc.sec24 at 2026-04-09 says "Over ₱250,000 but not over ₱400,000 | 15% of the excess over ₱250,000"
cite train2023_top : nirc.sec24 at 2026-04-09 says "Over ₱8,000,000 | ₱2,202,500 + 35% of the excess over ₱8,000,000"

/-- The 2023 schedule taxes no income more than the 2018 one, and every income above
P250,000 less. -/
theorem schedule_2023_below_2018 (i a b : Nat)
    (ha : tax s2018 i = some a) (hb : tax s2023 i = some b) :
    b ≤ a ∧ (250_000 < i → b < a) :=
  s2023_vs_s2018 i a b ha hb

/-- P1,000,000 pays P190,000.00 in 2018 to 2022 and P152,500.00 from 2023. -/
theorem million_2018_and_2023 :
    tax s2018 1_000_000 = some 19_000_000 ∧ tax s2023 1_000_000 = some 15_250_000 := by
  decide +kernel

/-! ## TRAIN 2018 against the 1997 schedule at its last rate of 32% -/

cite s2000_top : nirc.sec24 at 1998-01-01 says "Over P500,000 | P125,000+34% of the excess over P500,000 in 1998."
cite s2000_proviso : nirc.sec24 at 1998-01-01 says "effective January 1, 1999, the top marginal rate shall be thirty-three percent (33%) and effective January 1, 2000, the said rate shall be thirty-two percent (32%)"
cite train2018_top_again : nirc.sec24 at 2018-01-01 says "Over ₱8,000,000 | ₱2,410,000 + 35% of the excess over ₱8,000,000"

/-- The 2018 schedule never taxes more than the 2000 one up to P11,833,333, and always taxes
more from P11,833,334. -/
theorem schedule_2018_against_2000 (i a b : Nat)
    (ha : tax s2018 i = some a) (hb : tax s2000 i = some b) :
    (i ≤ 11_833_333 → a ≤ b) ∧ (11_833_334 ≤ i → b < a) :=
  s2018_vs_s2000 i a b ha hb

/-- The crossover, in centavos: at P11,833,333 the 2018 tax is P3,751,666.55 and the 2000 tax
P3,751,666.56. At P11,833,334 they are P3,751,666.90 and P3,751,666.88. -/
theorem crossover_values :
    tax s2018 11_833_333 = some 375_166_655 ∧ tax s2000 11_833_333 = some 375_166_656 ∧
    tax s2018 11_833_334 = some 375_166_690 ∧ tax s2000 11_833_334 = some 375_166_688 := by
  decide +kernel

/-! ## The RA 9504 table has a gap -/

cite s2008_gap_row : nirc.sec24 at 2008-07-06 says "Over P5000,000 | P125,000+32% of the excess over P500,000"
cite s2008_gap_row_before : nirc.sec24 at 2008-07-06 says "Over P250,000 but not over P500,000 | P50,000+30% of the excess over P250,000"

/-- Read as printed, the 2008 table has no row for incomes from P500,001 to P5,000,000. -/
theorem schedule_2008_gap (i : Nat) : tax s2008 i = none ↔ 500_000 < i ∧ i ≤ 5_000_000 :=
  covers_s2008 i

/-- The edges of the gap: P500,000 pays P125,000.00, P500,001 and P5,000,000 pay nothing
that the table states, and P5,000,001 pays P1,565,000.32. -/
theorem schedule_2008_gap_edges :
    tax s2008 500_000 = some 12_500_000 ∧ tax s2008 500_001 = none ∧
    tax s2008 5_000_000 = none ∧ tax s2008 5_000_001 = some 156_500_032 := by
  decide +kernel

end PhLaw.Findings.NircTax
