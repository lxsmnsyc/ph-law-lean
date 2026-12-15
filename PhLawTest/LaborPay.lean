import PhLaw.Labor.Pay

/-
Worked examples for the pay model, with the figures worked out by hand from the text of
Arts. 86, 87, 93, 94, 95, 283, 284 and 287 as in force on 2019-10-01. Money is in centavos.
-/
namespace PhLawTest.LaborPay
open PhLaw.Labor.Pay

-- Years of service: six months make a year (Arts. 283, 284, 287).
example : yearsCounted 0 = 0 ∧ yearsCounted 5 = 0 ∧ yearsCounted 6 = 1 ∧ yearsCounted 12 = 1 := by decide
example : yearsCounted 17 = 1 ∧ yearsCounted 18 = 2 ∧ yearsCounted 91 = 8 := by decide

-- Art. 86: 10% of P100 an hour for 8 hours is P80; for 3 hours at P99.99 rounds up.
example : nightDiff 10_000 8 = 8_000 := by decide
example : nightDiff 9_999 3 = 3_000 := by decide
example : nightDiff 10_000 0 = 0 := by decide

-- Arts. 93 and 94 tables.
example : dayRate93 .ordinary = 100 ∧ dayRate93 .restDay = 130 ∧ dayRate93 .holiday = 130 ∧
    dayRate93 .holidayOnRestDay = 150 := by decide
example : dayRate94 .ordinary = some 100 ∧ dayRate94 .restDay = none ∧ dayRate94 .holiday = some 200 ∧
    dayRate94 .holidayOnRestDay = none := by decide
example : dayRate93 .holiday ≠ (dayRate94 .holiday).getD 0 := by decide

-- Art. 87: overtime at P100 an hour.
example : overtime .ordinary 10_000 2 = 25_000 := by decide
example : overtime .restDay 10_000 2 = 33_800 := by decide
example : overtime .holiday 10_000 2 = 33_800 := by decide
example : overtime .holidayOnRestDay 10_000 2 = 39_000 := by decide
-- Rounded up to the centavo: 125% of P0.01 for one hour is P0.02.
example : overtime .ordinary 1 1 = 2 := by decide
-- Art. 87 with Art. 94's rate: 200% plus 30%.
example : overtimeAt 200 10_000 1 = 26_000 := by decide

-- Art. 94(a): paid holiday, except in a retail or service establishment of fewer than ten.
example : holidayPaid true 9 = false ∧ holidayPaid true 10 = true ∧ holidayPaid false 3 = true := by decide

-- Art. 95: five days a year after a year, unless five-day leave exists or fewer than ten employees.
example : silDays 12 false 10 = 5 ∧ silDays 11 false 50 = 0 := by decide
example : silDays 24 true 50 = 0 ∧ silDays 24 false 9 = 0 := by decide

-- Art. 283: one month per year for labor-saving devices and redundancy, a half month for the rest.
example : separationPay .redundancy 2_000_000 (12 * 7 + 7) = 16_000_000 := by decide
example : separationPay .laborSaving 2_000_000 (12 * 3) = 6_000_000 := by decide
example : separationPay .retrenchment 2_000_000 (12 * 1) = 2_000_000 := by decide
example : separationPay .retrenchment 2_000_000 (12 * 10) = 10_000_000 := by decide
example : separationPay .closure 2_000_000 (12 * 10) = 10_000_000 := by decide
-- Under six months of service: the one-month floor.
example : separationPay .redundancy 2_000_000 5 = 2_000_000 := by decide
-- Closure due to serious losses pays nothing under Art. 283.
example : separationPay .closureLosses 2_000_000 (12 * 10) = 0 := by decide
-- Art. 284: disease, a half month per year, floor one month.
example : separationPay .disease 2_000_000 (12 * 6) = 6_000_000 := by decide
-- A half month rounds up to the centavo.
example : separationPay .retrenchment 2_000_001 (12 * 1 + 12) = 2_000_001 := by decide
example : separationPay .retrenchment 1_000_001 (12 * 5) = 2_500_003 := by decide

-- Art. 287: half a month is 22.5 days with a 13th month of 30 days and 5 leave days.
example : halfMonth 50_000 (30 * 50_000) 5 = 1_125_000 := by decide
example : halfMonth 50_000 (30 * 50_000) 9 = 1_125_000 := by decide
example : halfMonth 50_000 0 0 = 750_000 := by decide
example : retirementPay 50_000 (30 * 50_000) 5 (12 * 20) = 22_500_000 := by decide
example : retirementPay 50_000 (30 * 50_000) 5 (12 * 20 + 6) = 23_625_000 := by decide
example : retirementPay 50_000 (30 * 50_000) 5 (12 * 20 + 5) = 22_500_000 := by decide

-- Art. 287: who may retire.
example : mayRetire .general 60 60 false = true ∧ mayRetire .general 65 60 false = true := by decide
example : mayRetire .general 59 120 false = false ∧ mayRetire .general 66 120 false = false := by decide
example : mayRetire .general 62 59 false = false := by decide
example : mayRetire .general 62 120 true = false := by decide
example : mayRetire .mining 50 60 false = true ∧ mayRetire .mining 49 60 false = false := by decide
example : mayRetire .mining 61 60 false = false := by decide
-- Art. 287-A: a jockey is retired at 55.
example : mayRetire .jockey 55 0 false = true ∧ mayRetire .jockey 54 120 false = false := by decide

end PhLawTest.LaborPay
