import PhLaw.Labor.Pay

/-!
# Findings from the pay model: `PhLaw.Labor.Pay`

Three places where the Labor Code, read as in force on 2019-10-01, gives two answers or leaves
a gap that the model has to choose over. Each finding quotes the text with a dated `cite`. The
theorems state what the two readings give. None says how a court or the Department of Labor
and Employment reads the text; implementing rules (for example the 260% rate for a holiday that
is a rest day) are not Code text and are not used.
-/

namespace PhLaw.Findings.LaborPay
open PhLaw PhLaw.labor PhLaw.Labor.Pay

/-! ## 1. Arts. 93 and 94 pay work on a legal holiday differently -/

cite holiday93c : art93 at 2019-10-01 says "Work performed on any legal holiday shall be paid an additional compensation of at least thirty percent of the regular wage of the employee."
cite holidayRest93c : art93 at 2019-10-01 says "Where such holiday work falls on the employee's scheduled rest day, he shall be entitled to an additional compensation of at least fifty percent of his regular wage."
cite twice94b : art94 at 2019-10-01 says "such employee shall be paid a compensation equivalent to twice his regular rate"
cite ot87_special : art87 at 2019-10-01 says "Work performed beyond eight hours on a holiday or rest day shall be paid an additional compensation equivalent to the rate for the first eight hours on a holiday or rest day plus at least thirty percent thereof."

/-- For any positive wage, Art. 93 pays less for a holiday's first eight hours than Art. 94. -/
theorem holiday_93_below_94 (w : Nat) (hw : 0 < w) :
    w * dayRate93 .holiday < w * (dayRate94 .holiday).getD 0 := by
  show w * 130 < w * 200
  omega

/-- Art. 94 says nothing of a rest day (or of a holiday on a rest day), where Art. 93 does. -/
theorem rest_days_gap : dayRate94 .restDay = none ∧ dayRate94 .holidayOnRestDay = none ∧
    dayRate93 .restDay = 130 ∧ dayRate93 .holidayOnRestDay = 150 := by
  decide

/-- Art. 87's holiday overtime follows whichever rate it is given: 169% of the hourly wage under
Art. 93, 260% under Art. 94. -/
theorem holiday_overtime_readings :
    overtime .holiday 100 1 = 169 ∧ overtimeAt 200 100 1 = 260 := by
  decide

/-! ## 2. "Less than ten" against "not more than ten" -/

cite holiday94a : art94 at 2019-10-01 says "except in retail and service establishments regularly employing less than ten workers"
cite sil95b : art95 at 2019-10-01 says "those employed in establishments regularly employing less than ten employees"
cite small287 : art287 at 2019-10-01 says "Retail, service and agricultural establishments or operations employing not more than ten (10) employees or workers are exempted from the coverage of this provision."

/-- Art. 287's exemption for small establishments: "not more than ten". -/
def exempt287 (workers : Nat) : Bool := decide (workers ≤ 10)

/-- A retail or service establishment with exactly ten workers owes holiday pay (Art. 94(a)) and
service incentive leave (Art. 95) but is outside Art. 287, so its workers have no default
right to retire. -/
theorem ten_workers :
    holidayPaid true 10 = true ∧ silDays 12 false 10 = 5 ∧ exempt287 10 = true ∧
    mayRetire .general 60 60 (exempt287 10) = false ∧ mayRetire .general 60 60 false = true := by
  decide

/-- The two thresholds differ at exactly ten workers: an establishment is out of Art. 287's reach
exactly when it is not out of Art. 94(a)'s, except at ten. -/
theorem thresholds_differ_at_ten (n : Nat) :
    (holidayPaid true n = !exempt287 n) ↔ n ≠ 10 := by
  unfold holidayPaid exempt287
  by_cases h1 : n < 10 <;> by_cases h2 : n ≤ 10 <;> by_cases h3 : n = 10 <;> simp_all <;> omega

/-! ## 3. "Served at least five years": the six-month rule counts a year that the age rule does not -/

cite served287 : art287 at 2019-10-01 says "who has served at least five (5) years in the said establishment, may retire"
cite fraction287 : art287 at 2019-10-01 says "a fraction of at least six (6) months-being considered as one (1) whole year."

/-- An employee with four years and six months of service is counted as five years for the
amount of retirement pay, but has not "served at least five years" for the right to retire if
years are read as 60 months. -/
theorem fraction_counts_not_serves :
    yearsCounted 54 = 5 ∧ mayRetire .general 60 54 false = false ∧
    retirementPay 50_000 1_500_000 5 54 = 5 * halfMonth 50_000 1_500_000 5 := by
  decide

end PhLaw.Findings.LaborPay
