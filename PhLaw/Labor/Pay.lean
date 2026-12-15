import PhLaw.Labor

/-!
# Labor Code pay rules as Lean functions

Overtime (Art. 87), night shift differential (Art. 86), the rates of Arts. 93 and 94, holiday
pay (Art. 94), service incentive leave (Art. 95), separation pay (Arts. 283 and 284) and
retirement pay (Arts. 287 and 287-A), read as in force on 2019-10-01. Article numbers are the
ids of this repo, the numbers before the 2015 renumbering; the 2015 numbers are 298 and 299 for
Arts. 283 and 284, 302 for Art. 287 and 302-A for Art. 287-A (`PhLaw.renumbering.labor`).

Money is in centavos and service in whole months, so every function is on `Nat`. The Code sets
floors ("at least", "no less than"), so each function returns the statutory minimum, rounded up
to the centavo. Every number below is checked with `cite` against the text.

Left out: wage orders and minimum wages, the 13th month pay and service charges (the caller
passes the 13th month pay in), implementing rules (for example the 260% rate for a holiday that
is a rest day), special non-working days, and the coverage exclusions of Art. 82 (the functions
assume a covered employee). Art. 95(b)'s exemption by the Secretary of Labor is left to the
caller: `silDays` takes only the two exemptions that the text states as facts.

Reading choices:

- Art. 87 says "the rate for the first eight hours on a holiday or rest day". `overtime` takes
  that rate from `dayRate93`, the table that covers every kind of day. `overtimeAt` takes it as
  a parameter, so a theorem can show what Art. 94's rate gives.
- Art. 94(a) and Art. 95(b) say "less than ten"; Art. 287 says "not more than ten".
  `holidayPaid` and `silDays` follow the first, `mayRetire`'s `exemptSmall` flag is the
  caller's reading of the second.
- Art. 287-A has no service requirement and no small-establishment exemption in its text, so
  `mayRetire .jockey` looks at age only.
- "has served at least five (5) years" (Art. 287) is read as 60 months. The six-month rule is
  stated for the amount of the pay, not for this condition.
-/

namespace PhLaw.Labor.Pay
open PhLaw PhLaw.labor

/-- Money is in centavos. A rate in the Code is "at least" a floor,
so every function returns the statutory minimum, rounded up to the centavo. -/
abbrev Centavos := Nat

/-- Service in whole months. -/
abbrev Months := Nat

/-! ## Rounding up -/

/-- `⌈a / b⌉` for `b > 0`. -/
def ceilDiv (a b : Nat) : Nat := (a + b - 1) / b

theorem le_mul_ceilDiv (a : Nat) {b : Nat} (hb : 0 < b) : a ≤ b * ceilDiv a b := by
  unfold ceilDiv
  have h1 := Nat.div_add_mod (a + b - 1) b
  have h2 := Nat.mod_lt (a + b - 1) hb
  omega

theorem mul_ceilDiv_lt (a : Nat) {b : Nat} (hb : 0 < b) : b * ceilDiv a b < a + b := by
  unfold ceilDiv
  have h1 := Nat.div_add_mod (a + b - 1) b
  have h2 := Nat.mod_lt (a + b - 1) hb
  omega

theorem ceilDiv_two_le (x : Nat) : ceilDiv x 2 ≤ x := by
  unfold ceilDiv; omega

theorem max_mono_right {a b c : Nat} (h : b ≤ c) : max a b ≤ max a c := by
  simp only [Nat.max_def]; split <;> split <;> omega

theorem ceilDiv_mono {a a' : Nat} (b : Nat) (h : a ≤ a') : ceilDiv a b ≤ ceilDiv a' b :=
  Nat.div_le_div_right (by omega)

/-! ## Years of service -/

/-- Years of service as Arts. 283, 284 and 287 count them:
a fraction of at least six months is one whole year. -/
def yearsCounted (m : Months) : Nat := m / 12 + (if 6 ≤ m % 12 then 1 else 0)

cite years283 : art283 at 2019-10-01 says "A fraction of at least six (6) months shall be considered one (1) whole year."
cite years284 : art284 at 2019-10-01 says "a fraction of at least six (6) months being considered as one (1) whole year."
cite years287 : art287 at 2019-10-01 says "a fraction of at least six (6) months-being considered as one (1) whole year."

theorem yearsCounted_eq (m : Nat) : yearsCounted m = (m + 6) / 12 := by
  unfold yearsCounted
  by_cases h : 6 ≤ m % 12 <;> simp only [h, ite_true, ite_false] <;> omega

theorem yearsCounted_ge (m : Nat) : m / 12 ≤ yearsCounted m := by
  rw [yearsCounted_eq]; omega

theorem yearsCounted_le (m : Nat) : yearsCounted m ≤ m / 12 + 1 := by
  rw [yearsCounted_eq]; omega

/-- Counting never loses more than six months and never adds more than six. -/
theorem yearsCounted_bounds (m : Nat) : m ≤ 12 * yearsCounted m + 5 ∧ 12 * yearsCounted m ≤ m + 6 := by
  rw [yearsCounted_eq]; omega

theorem yearsCounted_mono {m m' : Nat} (h : m ≤ m') : yearsCounted m ≤ yearsCounted m' := by
  rw [yearsCounted_eq, yearsCounted_eq]; omega

/-- Under six months of a year are dropped; six months or more make a year. -/
theorem yearsCounted_five : yearsCounted 5 = 0 ∧ yearsCounted 6 = 1 ∧ yearsCounted 17 = 1 ∧ yearsCounted 18 = 2 := by
  decide

/-! ## Night shift differential (Art. 86) -/

cite night86_pct : art86 at 2019-10-01 says "a night shift differential of no less than ten percent of his regular wage for each hour of work performed"
cite night86_hours : art86 at 2019-10-01 says "between ten o'clock in the evening and six o'clock in the morning"

/-- Art. 86 (new 86): night shift differential for `hours` worked between
10 p.m. and 6 a.m., at least 10% of the hourly wage. -/
def nightDiff (hourly : Centavos) (hours : Nat) : Centavos := ceilDiv (hourly * hours * 10) 100

/-- The differential is at least 10% of the wage for those hours, and less than a centavo above. -/
theorem nightDiff_floor (hourly : Nat) (hours : Nat) :
    hourly * hours * 10 ≤ 100 * nightDiff hourly hours ∧
    100 * nightDiff hourly hours < hourly * hours * 10 + 100 :=
  ⟨le_mul_ceilDiv _ (by decide), mul_ceilDiv_lt _ (by decide)⟩

/-! ## Rates for the first eight hours (Arts. 93 and 94) -/

/-- The kind of day the work falls on. -/
inductive Day where
  | ordinary | restDay | holiday | holidayOnRestDay
  deriving DecidableEq, Repr

cite rest93a : art93 at 2019-10-01 says "he shall be paid an additional compensation of at least thirty percent of his regular wage"
cite holiday93c : art93 at 2019-10-01 says "Work performed on any legal holiday shall be paid an additional compensation of at least thirty percent of the regular wage of the employee."
cite holidayRest93c : art93 at 2019-10-01 says "Where such holiday work falls on the employee's scheduled rest day, he shall be entitled to an additional compensation of at least fifty percent of his regular wage."
cite twice94b : art94 at 2019-10-01 says "such employee shall be paid a compensation equivalent to twice his regular rate"

/-- Pay for the first eight hours on `d`, in percent of the regular wage, by Art. 93:
the regular wage plus 30% on a rest day or a legal holiday, plus 50% on a holiday that is also
the rest day. -/
def dayRate93 : Day → Nat
  | .ordinary => 100
  | .restDay => 130
  | .holiday => 130
  | .holidayOnRestDay => 150

/-- Pay for the first eight hours on `d`, in percent of the regular wage, by Art. 94(b): twice
the regular rate for work on a holiday. Art. 94 says nothing of a rest day. -/
def dayRate94 : Day → Option Nat
  | .ordinary => some 100
  | .restDay => none
  | .holiday => some 200
  | .holidayOnRestDay => none

/-- On a legal holiday the two articles give different rates. -/
theorem holiday_rates_differ : dayRate93 .holiday ≠ 200 ∧ dayRate94 .holiday = some 200 ∧
    dayRate93 .holiday ≠ (dayRate94 .holiday).getD 0 := by
  decide

/-- Art. 93 gives at least the regular wage on every day. -/
theorem dayRate93_ge (d : Day) : 100 ≤ dayRate93 d := by
  cases d <;> decide

/-! ## Overtime (Art. 87) -/

cite ot87_ordinary : art87 at 2019-10-01 says "an additional compensation equivalent to his regular wage plus at least twenty-five percent thereof"
cite ot87_special : art87 at 2019-10-01 says "Work performed beyond eight hours on a holiday or rest day shall be paid an additional compensation equivalent to the rate for the first eight hours on a holiday or rest day plus at least thirty percent thereof."

/-- Pay for `hours` beyond eight on a holiday or rest day whose first eight hours pay `rate`
percent: `rate` plus 30% of it. -/
def overtimeAt (rate : Nat) (hourly : Centavos) (hours : Nat) : Centavos :=
  ceilDiv (hourly * rate * hours * 130) 10000

/-- Art. 87 (new 87): pay for `hours` worked beyond eight on `d`.
Ordinary day: hourly × 125%. Rest day or holiday: the day's rate × 130%.
Uses `dayRate93`, the article that covers every kind of day. -/
def overtime (d : Day) (hourly : Centavos) (hours : Nat) : Centavos :=
  match d with
  | .ordinary => ceilDiv (hourly * hours * 125) 100
  | d => overtimeAt (dayRate93 d) hourly hours

/-- On an ordinary day overtime is at least 125% of the wage for those hours. -/
theorem overtime_ordinary_floor (hourly : Nat) (hours : Nat) :
    hourly * hours * 125 ≤ 100 * overtime .ordinary hourly hours :=
  le_mul_ceilDiv _ (by decide)

/-- On a rest day or holiday overtime is at least the day's rate plus 30% of it. -/
theorem overtime_special_floor (d : Day) (hd : d ≠ .ordinary) (hourly : Nat) (hours : Nat) :
    hourly * dayRate93 d * hours * 130 ≤ 10000 * overtime d hourly hours := by
  cases d with
  | ordinary => exact absurd rfl hd
  | restDay => exact le_mul_ceilDiv _ (by decide)
  | holiday => exact le_mul_ceilDiv _ (by decide)
  | holidayOnRestDay => exact le_mul_ceilDiv _ (by decide)

/-- Overtime never falls when the hours rise. -/
theorem overtime_mono (d : Day) (hourly : Nat) {h h' : Nat} (hh : h ≤ h') :
    overtime d hourly h ≤ overtime d hourly h' := by
  cases d <;> unfold overtime <;> first
    | exact ceilDiv_mono _ (Nat.mul_le_mul_left _ hh)
    | (unfold overtimeAt; exact ceilDiv_mono _ (Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ hh)))

/-- Art. 87 read with Art. 94(b)'s rate: a holiday overtime hour is 200% plus 30% of it, 260%,
where `overtime` (Art. 93) gives 130% plus 30% of it, 169%. -/
theorem overtime_holiday_readings : overtimeAt 200 100 1 = 260 ∧ overtime .holiday 100 1 = 169 := by
  decide

/-! ## Holiday pay (Art. 94) and service incentive leave (Art. 95) -/

cite holiday94a : art94 at 2019-10-01 says "Every worker shall be paid his regular daily wage during regular holidays, except in retail and service establishments regularly employing less than ten workers"
cite sil95a : art95 at 2019-10-01 says "Every employee who has rendered at least one year of service shall be entitled to a yearly service incentive leave of five days with pay."
cite sil95b : art95 at 2019-10-01 says "those enjoying vacation leave with pay of at least five days and those employed in establishments regularly employing less than ten employees"

/-- Art. 94(a) (new 94): paid holiday, false in retail and service
establishments regularly employing fewer than ten workers. -/
def holidayPaid (retailOrService : Bool) (workers : Nat) : Bool :=
  !(retailOrService && decide (workers < 10))

theorem holidayPaid_not_retail (workers : Nat) : holidayPaid false workers = true := by
  simp [holidayPaid]

theorem holidayPaid_iff (r : Bool) (n : Nat) : holidayPaid r n = true ↔ (r = false ∨ 10 ≤ n) := by
  cases r <;> simp [holidayPaid]

/-- Art. 95 (new 95): service incentive leave days a year: 5 or 0. -/
def silDays (months : Months) (hasFiveDayLeave : Bool) (employees : Nat) : Nat :=
  if 12 ≤ months && !hasFiveDayLeave && decide (10 ≤ employees) then 5 else 0

theorem silDays_cases (m : Nat) (h : Bool) (n : Nat) : silDays m h n = 5 ∨ silDays m h n = 0 := by
  unfold silDays; split <;> simp

theorem silDays_five_iff (m : Nat) (h : Bool) (n : Nat) :
    silDays m h n = 5 ↔ (12 ≤ m ∧ h = false ∧ 10 ≤ n) := by
  unfold silDays
  cases h <;> by_cases h1 : 12 ≤ m <;> by_cases h2 : 10 ≤ n <;> simp [h1, h2]

/-! ## Separation pay (Arts. 283 and 284) -/

cite sep283_ls : art283 at 2019-10-01 says "In case of termination due to the installation of labor-saving devices or redundancy, the worker affected thereby shall be entitled to a separation pay equivalent to at least his one (1) month pay or to at least one (1) month pay for every year of service, whichever is higher."
cite sep283_ret : art283 at 2019-10-01 says "In case of retrenchment to prevent losses and in cases of closures or cessation of operations of establishment or undertaking not due to serious business losses or financial reverses, the separation pay shall be equivalent to one (1) month pay or at least one-half (1/2) month pay for every year of service, whichever is higher."
cite sep284 : art284 at 2019-10-01 says "That he is paid separation pay equivalent at least to one (1) month salary or to one-half (1/2) month salary for every year of service, whichever is greater"

/-- Arts. 283 and 284 (new 298 and 299). -/
inductive Cause where
  | laborSaving | redundancy | retrenchment | closure | closureLosses | disease
  deriving DecidableEq, Repr

/-- Separation pay: one month or one month per counted year, whichever is higher, for a
labor-saving device or redundancy; one month or half a month per counted year for retrenchment,
closure not due to serious losses, and disease; none for closure due to serious losses (Art. 283
grants it for the other closures only). -/
def separationPay (c : Cause) (monthPay : Centavos) (m : Months) : Centavos :=
  match c with
  | .laborSaving => max monthPay (monthPay * yearsCounted m)
  | .redundancy => max monthPay (monthPay * yearsCounted m)
  | .retrenchment => max monthPay (ceilDiv (monthPay * yearsCounted m) 2)
  | .closure => max monthPay (ceilDiv (monthPay * yearsCounted m) 2)
  | .closureLosses => 0
  | .disease => max monthPay (ceilDiv (monthPay * yearsCounted m) 2)


/-- 7 years 7 months count as 8 years: 8 × P20,000. -/
theorem separation_redundancy_example : separationPay .redundancy 2_000_000 (12 * 7 + 7) = 16_000_000 := by
  decide

/-- One year: the one-month floor beats a half month. -/
theorem separation_retrenchment_example : separationPay .retrenchment 2_000_000 (12 * 1) = 2_000_000 := by
  decide

/-- Every cause but closure due to serious losses pays at least one month. -/
theorem separation_floor (c : Cause) (hc : c ≠ .closureLosses) (p : Nat) (m : Nat) :
    p ≤ separationPay c p m := by
  cases c <;> simp_all [separationPay, Nat.le_max_left]

theorem separation_closureLosses (p : Nat) (m : Nat) : separationPay .closureLosses p m = 0 := rfl

/-- More service never lowers the pay. -/
theorem separation_mono (c : Cause) (p : Nat) {m m' : Nat} (h : m ≤ m') :
    separationPay c p m ≤ separationPay c p m' := by
  have hy := yearsCounted_mono h
  have hp : p * yearsCounted m ≤ p * yearsCounted m' := Nat.mul_le_mul_left _ hy
  have hc := ceilDiv_mono 2 hp
  cases c <;> simp only [separationPay]
  all_goals first | exact Nat.le_refl _ | exact max_mono_right hp | exact max_mono_right hc

/-- Redundancy (and labor-saving devices) pay at least as much as retrenchment, closure and
disease, for the same pay and service. -/
theorem redundancy_ge_retrenchment (p : Nat) (m : Nat) :
    separationPay .retrenchment p m ≤ separationPay .redundancy p m := by
  simp only [separationPay]
  exact max_mono_right (ceilDiv_two_le _)

theorem laborSaving_eq_redundancy (p : Nat) (m : Nat) :
    separationPay .laborSaving p m = separationPay .redundancy p m := rfl

/-- Retrenchment, closure and disease give the same pay. -/
theorem retrenchment_eq_closure (p : Nat) (m : Nat) :
    separationPay .retrenchment p m = separationPay .closure p m ∧
    separationPay .retrenchment p m = separationPay .disease p m := ⟨rfl, rfl⟩

/-- With one counted year the one-month floor decides: a half month per year never beats it. -/
theorem retrenchment_one_year (p : Nat) : separationPay .retrenchment p 12 = p := by
  have hy : yearsCounted 12 = 1 := by decide
  simp only [separationPay, hy, Nat.mul_one]
  exact Nat.max_eq_left (ceilDiv_two_le p)

/-! ## Retirement pay (Arts. 287 and 287-A) -/

cite ret287_age : art287 at 2019-10-01 says "an employee upon reaching the age of sixty (60) years or more, but not beyond sixty-five (65) years which is hereby declared the compulsory retirement age, who has served at least five (5) years in the said establishment, may retire and shall be entitled to retirement pay equivalent to at least one-half (1/2) month salary for every year of service"
cite ret287_half : art287 at 2019-10-01 says "the term 'one-half (1/2) month salary shall mean fifteen (15) days plus one-twelfth (1/12) of the 13th month pay and the cash equivalent of not more than five (5) days of service incentive leaves."
cite ret287_mining : art287 at 2019-10-01 says "An underground or surface mining employee upon reaching the age of fifty (50) years or more, but not beyond sixty (60) years"
cite ret287_mining_years : art287 at 2019-10-01 says "who has served at least five (5) years as underground or surface mine worker may retire and shall be entitled to all the retirement benefits provided for in this Article."
cite ret287_small : art287 at 2019-10-01 says "Retail, service and agricultural establishments or operations employing not more than ten (10) employees or workers are exempted from the coverage of this provision."
cite ret287A_age : art287A at 2019-10-01 says "shall be compulsorily retired upon reaching the age of fifty-five (55) years"

/-- Art. 287 par. 4 (new 302): "one-half month salary" is 15 days, plus 1/12 of the
13th month pay, plus the cash value of at most 5 days of service incentive leave. -/
def halfMonth (daily thirteenth : Centavos) (sil : Nat) : Centavos :=
  15 * daily + ceilDiv thirteenth 12 + min sil 5 * daily

/-- With the usual inputs, a 13th month pay of 30 days and 5 leave days, a half month is 22.5
days. In whole centavos: twice the half month is at least 45 days, and at most one centavo more
(the 1/12 of the 13th month pay is rounded up). -/
theorem halfMonth_usual_bounds (d : Nat) :
    45 * d ≤ 2 * halfMonth d (30 * d) 5 ∧ 2 * halfMonth d (30 * d) 5 ≤ 45 * d + 1 := by
  have e : 30 * d + 12 - 1 = 30 * d + 11 := by omega
  unfold halfMonth ceilDiv
  simp only [Nat.min_self, e]
  clear e
  dsimp only [Centavos]
  constructor <;> omega

/-- ... and exactly 22.5 days when the daily wage is a whole number of centavos in pairs. -/
theorem halfMonth_usual (d : Nat) (hd : d % 2 = 0) : 2 * halfMonth d (30 * d) 5 = 45 * d := by
  have e : 30 * d + 12 - 1 = 30 * d + 11 := by omega
  unfold halfMonth ceilDiv
  simp only [Nat.min_self, e]
  clear e
  dsimp only [Centavos]
  omega

/-- At least 15 days of pay, whatever the other inputs. -/
theorem halfMonth_ge (daily thirteenth : Nat) (sil : Nat) : 15 * daily ≤ halfMonth daily thirteenth sil := by
  unfold halfMonth; omega

/-- Leave days past five add nothing. -/
theorem halfMonth_sil_cap (daily thirteenth sil : Nat) :
    halfMonth daily thirteenth (sil + 5) = halfMonth daily thirteenth 5 := by
  unfold halfMonth
  rw [Nat.min_eq_right (by omega), Nat.min_self]

inductive Worker where
  | general | mining | jockey
  deriving DecidableEq, Repr

/-- Art. 287 and 287-A (new 302 and 302-A): may this worker retire under the
Code's default rule, at this age and service, in this establishment? -/
def mayRetire (w : Worker) (age : Nat) (m : Months) (exemptSmall : Bool) : Bool :=
  match w with
  | .general => !exemptSmall && decide (60 ≤ age) && decide (age ≤ 65) && decide (60 ≤ m)
  | .mining => !exemptSmall && decide (50 ≤ age) && decide (age ≤ 60) && decide (60 ≤ m)
  | .jockey => decide (55 ≤ age)

def retirementPay (daily thirteenth : Centavos) (sil : Nat) (m : Months) : Centavos :=
  halfMonth daily thirteenth sil * yearsCounted m

theorem retirement_mono (daily thirteenth : Nat) (sil : Nat) {m m' : Nat} (h : m ≤ m') :
    retirementPay daily thirteenth sil m ≤ retirementPay daily thirteenth sil m' :=
  Nat.mul_le_mul_left _ (yearsCounted_mono h)

/-- Twenty years at P500 a day with the usual inputs: 22.5 days × P500 × 20. -/
theorem retirement_example : retirementPay 50_000 (30 * 50_000) 5 (12 * 20) = 22_500_000 := by
  decide

/-- Retirement pay for an employee counted at least one year is at least 15 days' wage per year. -/
theorem retirementPay_ge (daily thirteenth : Nat) (sil : Nat) (m : Nat) :
    15 * daily * yearsCounted m ≤ retirementPay daily thirteenth sil m :=
  Nat.mul_le_mul_right _ (halfMonth_ge _ _ _)

/-- A small retail, service or agricultural establishment (flag set) is outside Art. 287's
default rule for general and mining workers. -/
theorem exempt_no_retire (w : Worker) (hw : w ≠ .jockey) (age : Nat) (m : Nat) :
    mayRetire w age m true = false := by
  cases w <;> simp_all [mayRetire]

/-- Age bands and the five years of service. -/
theorem mayRetire_general (age : Nat) (m : Nat) :
    mayRetire .general age m false = true ↔ (60 ≤ age ∧ age ≤ 65 ∧ 60 ≤ m) := by
  simp [mayRetire, Bool.and_eq_true, and_assoc]

theorem mayRetire_mining (age : Nat) (m : Nat) :
    mayRetire .mining age m false = true ↔ (50 ≤ age ∧ age ≤ 60 ∧ 60 ≤ m) := by
  simp [mayRetire, Bool.and_eq_true, and_assoc]

theorem mayRetire_jockey (age : Nat) (m : Nat) (e : Bool) :
    mayRetire .jockey age m e = true ↔ 55 ≤ age := by
  simp [mayRetire]

end PhLaw.Labor.Pay
