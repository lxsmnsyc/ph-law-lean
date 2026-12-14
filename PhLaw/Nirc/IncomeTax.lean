import PhLaw.Nirc.Title02.Chapter03

/-!
# Income tax on individuals: the Sec. 24(A)(2) schedules

The six graduated schedules that the National Internal Revenue Code has printed since 1998,
as plain data, with `tax` to compute from them. Each table is checked against the text of its
version with `cite`. `covers`, `continuous` and `monotone` are proved for every schedule, for
all incomes.

Input is taxable income in whole pesos, after exemptions. The 8% option, passive income,
corporations, withholding and centavo incomes are left out.

Reading a row. "Over P250,000 but not over P400,000 | 15% of the excess over P250,000" is
`Row 250000 (some 400000) 0 15 250000`. The first row of a table has no printed lower bound, so
its `over` is `0`, and an income of `0` falls in it. A row with no printed base has `base = 0`.
-/

namespace PhLaw.Nirc.IncomeTax
open PhLaw

/-- One row of a schedule, as printed: income over `over` pesos
(and not over `upTo`, when printed) pays `base` pesos
plus `rate` percent of the excess over `excess` pesos. -/
structure Row where
  over   : Nat
  upTo   : Option Nat
  base   : Nat
  rate   : Nat
  excess : Nat
  deriving Repr, DecidableEq

/-- One schedule and the taxable years it applies to. -/
structure Schedule where
  /-- `"s1998"`, `"s1999"`, `"s2000"`, `"s2008"`, `"s2018"` or `"s2023"`. -/
  id    : String
  /-- The version of the Code that prints it. -/
  text  : Date
  /-- First and last taxable year. `none` is open. -/
  years : Nat × Option Nat
  rows  : List Row

/-! ## The schedules -/

/-- Rows of the 1997 text below the top row. Shared by `s1998`, `s1999` and `s2000`. -/
private def rows1997 : List Row := [
  ⟨0, some 10000, 0, 5, 0⟩,
  ⟨10000, some 30000, 500, 10, 10000⟩,
  ⟨30000, some 70000, 2500, 15, 30000⟩,
  ⟨70000, some 140000, 8500, 20, 70000⟩,
  ⟨140000, some 250000, 22500, 25, 140000⟩,
  ⟨250000, some 500000, 50000, 30, 250000⟩]

/-- The 1997 text, taxable year 1998: top rate 34%. -/
def s1998 : Schedule :=
  ⟨"s1998", date! 1998-01-01, (1998, some 1998), rows1997 ++ [⟨500000, none, 125000, 34, 500000⟩]⟩

/-- The 1997 text, taxable year 1999: top rate 33% by its proviso. -/
def s1999 : Schedule :=
  ⟨"s1999", date! 1998-01-01, (1999, some 1999), rows1997 ++ [⟨500000, none, 125000, 33, 500000⟩]⟩

/-- The 1997 text, taxable years 2000 to 2007: top rate 32% by its proviso. The first year
is in the proviso. The end year is the year before RA 9504 first applies, not a year that
Sec. 24 states. -/
def s2000 : Schedule :=
  ⟨"s2000", date! 1998-01-01, (2000, some 2007), rows1997 ++ [⟨500000, none, 125000, 32, 500000⟩]⟩

/-- The table as RA 9504 reprints it. Its start year (2008) and end year (2017) are the years
in which RA 9504 and RA 10963 first apply, not years that Sec. 24 states. Its last row prints "Over P5000,000", and `over` keeps
that figure: incomes from P500,001 to P5,000,000 are in no row. -/
def s2008 : Schedule :=
  ⟨"s2008", date! 2008-07-06, (2008, some 2017),
    rows1997 ++ [⟨5000000, none, 125000, 32, 500000⟩]⟩

/-- TRAIN, Sec. 24(A)(2)(a): taxable years 2018 to 2022. -/
def s2018 : Schedule :=
  ⟨"s2018", date! 2018-01-01, (2018, some 2022), [
    ⟨0, some 250000, 0, 0, 0⟩,
    ⟨250000, some 400000, 0, 20, 250000⟩,
    ⟨400000, some 800000, 30000, 25, 400000⟩,
    ⟨800000, some 2000000, 130000, 30, 800000⟩,
    ⟨2000000, some 8000000, 490000, 32, 2000000⟩,
    ⟨8000000, none, 2410000, 35, 8000000⟩]⟩

/-- TRAIN, Sec. 24(A)(2)(a): taxable year 2023 onwards. -/
def s2023 : Schedule :=
  ⟨"s2023", date! 2018-01-01, (2023, none), [
    ⟨0, some 250000, 0, 0, 0⟩,
    ⟨250000, some 400000, 0, 15, 250000⟩,
    ⟨400000, some 800000, 22500, 20, 400000⟩,
    ⟨800000, some 2000000, 102500, 25, 800000⟩,
    ⟨2000000, some 8000000, 402500, 30, 2000000⟩,
    ⟨8000000, none, 2202500, 35, 8000000⟩]⟩

def schedules : List Schedule := [s1998, s1999, s2000, s2008, s2018, s2023]

/-- The schedule for a taxable year. -/
def scheduleFor (year : Nat) : Option Schedule :=
  schedules.find? fun s =>
    s.years.1 ≤ year && (match s.years.2 with | some l => year ≤ l | none => true)

/-! ## Tax -/

/-- The income is in the row: over `over` (a first row also takes `0`) and not over `upTo`. -/
private def Row.has (r : Row) (income : Nat) : Bool :=
  (r.over < income || income == 0) && (match r.upTo with | some u => income ≤ u | none => true)

/-- Tax in centavos on a taxable income in whole pesos.
`none` when the income falls in no printed row. -/
def tax (s : Schedule) (income : Nat) : Option Nat :=
  (s.rows.find? (·.has income)).map fun r => r.base * 100 + (income - r.excess) * r.rate

/-! ## Each table is in the text of its version -/

cite s1998_table : nirc.sec24 at 1998-01-01 says "Not over P10,000 | 5%\nOver P10,000 but not over P30,000 | P500+10% of the excess over P10,000\nOver P30,000 but not over P70,000 | P2,500+15% of the excess over P30,000\nOver P70,000 but not over P140,000 | P8,500+20% of the excess over P70,000\nOver P140,000 but not over P250,000 | P22,500+25% of the excess over P140,000\nOver P250,000 but not over P500,000 | P50,000+30% of the excess over P250,000\nOver P500,000 | P125,000+34% of the excess over P500,000 in 1998."

cite s1999_s2000_proviso : nirc.sec24 at 1998-01-01 says "Provided, That effective January 1, 1999, the top marginal rate shall be thirty-three percent (33%) and effective January 1, 2000, the said rate shall be thirty-two percent (32%)."

cite s2008_table : nirc.sec24 at 2008-07-06 says "Not over P10,000 | 5%\nOver P10,000 but not over P30,000 | P500+10% of the excess over P10,000\nOver P30,000 but not over P70,000 | P2,500+15% of the excess over P30,000\nOver P70,000 but not over P140,000 | P8,500+20% of the excess over P70,000\nOver P140,000 but not over P250,000 | P22,500+25% of the excess over P140,000\nOver P250,000 but not over P500,000 | P50,000+30% of the excess over P250,000\nOver P5000,000 | P125,000+32% of the excess over P500,000"

cite s2008_table_last : nirc.sec24 at 2016-06-14 says "Not over P10,000 | 5%\nOver P10,000 but not over P30,000 | P500+10% of the excess over P10,000\nOver P30,000 but not over P70,000 | P2,500+15% of the excess over P30,000\nOver P70,000 but not over P140,000 | P8,500+20% of the excess over P70,000\nOver P140,000 but not over P250,000 | P22,500+25% of the excess over P140,000\nOver P250,000 but not over P500,000 | P50,000+30% of the excess over P250,000\nOver P5000,000 | P125,000+32% of the excess over P500,000"

cite s1998_table_last : nirc.sec24 at 2006-12-13 says "Not over P10,000 | 5%\nOver P10,000 but not over P30,000 | P500+10% of the excess over P10,000\nOver P30,000 but not over P70,000 | P2,500+15% of the excess over P30,000\nOver P70,000 but not over P140,000 | P8,500+20% of the excess over P70,000\nOver P140,000 but not over P250,000 | P22,500+25% of the excess over P140,000\nOver P250,000 but not over P500,000 | P50,000+30% of the excess over P250,000\nOver P500,000 | P125,000+34% of the excess over P500,000 in 1998."

cite s2018_table : nirc.sec24 at 2018-01-01 says "(a) Tax Schedule Effective January 1, 2018 until December 31, 2022:\nNot over ₱250,000 | 0%\nOver ₱250,000 but not over ₱400,000 | 20% of the excess over ₱250,000\nOver ₱400,000 but not over ₱800,000 | ₱30,000 + 25% of the excess over ₱400,000\nOver ₱800,000 but not over ₱2,000,000 | ₱130,000 + 30% of the excess over ₱800,000\nOver ₱2,000,000 but not over ₱8,000,000 | ₱490,000 + 32% of the excess over ₱2,000,000\nOver ₱8,000,000 | ₱2,410,000 + 35% of the excess over ₱8,000,000"

cite s2023_table : nirc.sec24 at 2018-01-01 says "Tax Schedule Effective January 1, 2023 and onwards:\nNot over ₱250,000 | 0%\nOver ₱250,000 but not over ₱400,000 | 15% of the excess over ₱250,000\nOver ₱400,000 but not over ₱800,000 | ₱22,500 + 20% of the excess over ₱400,000\nOver ₱800,000 but not over ₱2,000,000 | ₱102,500 + 25% of the excess over ₱800,000\nOver ₱2,000,000 but not over ₱8,000,000 | ₱402,500 + 30% of the excess over ₱2,000,000\nOver ₱8,000,000 | ₱2,202,500 + 35% of the excess over ₱8,000,000"

-- The TRAIN tables are still in Sec. 24 in the latest version.
cite s2018_table_latest : nirc.sec24 at 2026-04-09 says "(a) Tax Schedule Effective January 1, 2018 until December 31, 2022:\nNot over ₱250,000 | 0%\nOver ₱250,000 but not over ₱400,000 | 20% of the excess over ₱250,000\nOver ₱400,000 but not over ₱800,000 | ₱30,000 + 25% of the excess over ₱400,000\nOver ₱800,000 but not over ₱2,000,000 | ₱130,000 + 30% of the excess over ₱800,000\nOver ₱2,000,000 but not over ₱8,000,000 | ₱490,000 + 32% of the excess over ₱2,000,000\nOver ₱8,000,000 | ₱2,410,000 + 35% of the excess over ₱8,000,000"

cite s2023_table_latest : nirc.sec24 at 2026-04-09 says "Tax Schedule Effective January 1, 2023 and onwards:\nNot over ₱250,000 | 0%\nOver ₱250,000 but not over ₱400,000 | 15% of the excess over ₱250,000\nOver ₱400,000 but not over ₱800,000 | ₱22,500 + 20% of the excess over ₱400,000\nOver ₱800,000 but not over ₱2,000,000 | ₱102,500 + 25% of the excess over ₱800,000\nOver ₱2,000,000 but not over ₱8,000,000 | ₱402,500 + 30% of the excess over ₱2,000,000\nOver ₱8,000,000 | ₱2,202,500 + 35% of the excess over ₱8,000,000"

/-! ## Properties, for all incomes -/

/-- Unfold `tax` on a schedule in the goal. -/
local macro "unfold_tax " s:ident : tactic =>
  `(tactic| simp only [tax, $s:ident, rows1997, List.cons_append, List.nil_append,
    List.find?_cons, List.find?_nil, Row.has])

/-- Split on which row is found, then settle each case with linear arithmetic. -/
local macro "split_rows" : tactic =>
  `(tactic| (repeat' split
             all_goals first | (simp at *; omega) | simp at *))

/-! ### `covers`: every income has a row, or the gap is exact -/

theorem covers_s1998 (i : Nat) : ∃ t, tax s1998 i = some t := by
  unfold_tax s1998; split_rows

theorem covers_s1999 (i : Nat) : ∃ t, tax s1999 i = some t := by
  unfold_tax s1999; split_rows

theorem covers_s2000 (i : Nat) : ∃ t, tax s2000 i = some t := by
  unfold_tax s2000; split_rows

/-- The RA 9504 print leaves a gap: incomes above P500,000 and up to P5,000,000 have no row. -/
theorem covers_s2008 (i : Nat) : tax s2008 i = none ↔ 500_000 < i ∧ i ≤ 5_000_000 := by
  unfold_tax s2008; split_rows

theorem covers_s2018 (i : Nat) : ∃ t, tax s2018 i = some t := by
  unfold_tax s2018; split_rows

theorem covers_s2023 (i : Nat) : ∃ t, tax s2023 i = some t := by
  unfold_tax s2023; split_rows

/-! ### `continuous`: at each edge the row below gives the next row's `base` -/

theorem continuous_s1998 :
    tax s1998 10_000 = some (500 * 100) ∧ tax s1998 30_000 = some (2_500 * 100) ∧
    tax s1998 70_000 = some (8_500 * 100) ∧ tax s1998 140_000 = some (22_500 * 100) ∧
    tax s1998 250_000 = some (50_000 * 100) ∧ tax s1998 500_000 = some (125_000 * 100) := by
  decide +kernel

theorem continuous_s1999 :
    tax s1999 10_000 = some (500 * 100) ∧ tax s1999 30_000 = some (2_500 * 100) ∧
    tax s1999 70_000 = some (8_500 * 100) ∧ tax s1999 140_000 = some (22_500 * 100) ∧
    tax s1999 250_000 = some (50_000 * 100) ∧ tax s1999 500_000 = some (125_000 * 100) := by
  decide +kernel

theorem continuous_s2000 :
    tax s2000 10_000 = some (500 * 100) ∧ tax s2000 30_000 = some (2_500 * 100) ∧
    tax s2000 70_000 = some (8_500 * 100) ∧ tax s2000 140_000 = some (22_500 * 100) ∧
    tax s2000 250_000 = some (50_000 * 100) ∧ tax s2000 500_000 = some (125_000 * 100) := by
  decide +kernel

/-- The last row's `base` is P125,000, which the row below it reaches at P500,000. The
printed lower bound of the last row, P5000,000, is not that edge, so the edge to the last row
is the gap of `covers_s2008`. -/
theorem continuous_s2008 :
    tax s2008 10_000 = some (500 * 100) ∧ tax s2008 30_000 = some (2_500 * 100) ∧
    tax s2008 70_000 = some (8_500 * 100) ∧ tax s2008 140_000 = some (22_500 * 100) ∧
    tax s2008 250_000 = some (50_000 * 100) ∧ tax s2008 500_000 = some (125_000 * 100) := by
  decide +kernel

theorem continuous_s2018 :
    tax s2018 250_000 = some 0 ∧ tax s2018 400_000 = some (30_000 * 100) ∧
    tax s2018 800_000 = some (130_000 * 100) ∧ tax s2018 2_000_000 = some (490_000 * 100) ∧
    tax s2018 8_000_000 = some (2_410_000 * 100) := by
  decide +kernel

theorem continuous_s2023 :
    tax s2023 250_000 = some 0 ∧ tax s2023 400_000 = some (22_500 * 100) ∧
    tax s2023 800_000 = some (102_500 * 100) ∧ tax s2023 2_000_000 = some (402_500 * 100) ∧
    tax s2023 8_000_000 = some (2_202_500 * 100) := by
  decide +kernel

/-! ### `monotone`: a higher income never pays less, for all incomes -/

theorem monotone_s1998 (i j a b : Nat) (h : i ≤ j)
    (ha : tax s1998 i = some a) (hb : tax s1998 j = some b) : a ≤ b := by
  revert ha hb; unfold_tax s1998; split_rows

theorem monotone_s1999 (i j a b : Nat) (h : i ≤ j)
    (ha : tax s1999 i = some a) (hb : tax s1999 j = some b) : a ≤ b := by
  revert ha hb; unfold_tax s1999; split_rows

theorem monotone_s2000 (i j a b : Nat) (h : i ≤ j)
    (ha : tax s2000 i = some a) (hb : tax s2000 j = some b) : a ≤ b := by
  revert ha hb; unfold_tax s2000; split_rows

theorem monotone_s2008 (i j a b : Nat) (h : i ≤ j)
    (ha : tax s2008 i = some a) (hb : tax s2008 j = some b) : a ≤ b := by
  revert ha hb; unfold_tax s2008; split_rows

theorem monotone_s2018 (i j a b : Nat) (h : i ≤ j)
    (ha : tax s2018 i = some a) (hb : tax s2018 j = some b) : a ≤ b := by
  revert ha hb; unfold_tax s2018; split_rows

theorem monotone_s2023 (i j a b : Nat) (h : i ≤ j)
    (ha : tax s2023 i = some a) (hb : tax s2023 j = some b) : a ≤ b := by
  revert ha hb; unfold_tax s2023; split_rows

/-! ## Comparisons between schedules, for all incomes -/

/-- Proof behind a finding in `PhLaw/Findings/NircTax.lean`. It is not part of the tax-model
interface; it is public because `Row.has` is private. The 2023 schedule taxes no income more than the 2018 one, and every income above
P250,000 less. -/
theorem s2023_vs_s2018 (i a b : Nat) (ha : tax s2018 i = some a) (hb : tax s2023 i = some b) :
    b ≤ a ∧ (250_000 < i → b < a) := by
  revert ha hb; unfold_tax s2018; unfold_tax s2023; split_rows

/-- Proof behind a finding in `PhLaw/Findings/NircTax.lean`. It is not part of the tax-model
interface; it is public because `Row.has` is private. The 2018 schedule taxes no income more than the 2000 one up to P11,833,333, and every
income from P11,833,334 up more. -/
theorem s2018_vs_s2000 (i a b : Nat) (ha : tax s2018 i = some a) (hb : tax s2000 i = some b) :
    (i ≤ 11_833_333 → a ≤ b) ∧ (11_833_334 ≤ i → b < a) := by
  revert ha hb; unfold_tax s2018; unfold_tax s2000; split_rows

end PhLaw.Nirc.IncomeTax
