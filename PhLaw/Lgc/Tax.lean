import PhLaw.Lgc

/-!
# Local tax limits of the Local Government Code as Lean functions

The ceilings that the Local Government Code (RA 7160) sets on local taxes, read as in force on
2024-07-05: the franchise, professional and amusement taxes (Secs. 137, 139, 140), the business
tax schedules of Sec. 143, the cities' fifty percent (Sec. 151) and the Metropolitan Manila
municipalities' (Sec. 144), the adjustment of rates (Sec. 191), the real property tax and its
assessment levels (Secs. 218, 233, 235) and the share of local governments in national internal
revenue taxes (Sec. 284). The Code sets ceilings, so each function returns the most a local
government may levy. The ordinance picks the rate under it.

Money is in centavos and rates in parts per million (`Ppm`), so "thirty-seven and a half percent
(37 1/2%) of one percent (1%)" is `3750` and no rate needs a fraction. A ceiling is rounded up to
the centavo, as in `PhLaw.Labor.Pay`. Every number below is checked with `cite` against the text.
A table is checked by quoting all its printed rows at once.

Reading choices:

- A schedule row is "less than X", so a tier holds the gross below its upper bound, and the last
  tier has none. A retailer's "P400,000.00 or less" is below 40,000,001 centavos.
- A municipality uses Sec. 143 as printed. A city (Sec. 151) and a municipality within
  Metropolitan Manila (Sec. 144) may go fifty percent above it: the factor 3/2 is applied to
  the exact amount and then rounded up, so a city's ceiling is never below a municipality's.
  A province levies no Sec. 143 tax.
- Sec. 143(d)'s proviso gives barangays the exclusive power to tax retailers whose gross is
  P50,000 or less in a city and P30,000 or less in a municipality. In that range a city or
  municipality has no ceiling, so `businessCap` is `none`.
- Sec. 143(c) halves "the rates prescribed under subsection (a), (b) and (d)" for essential
  commodities, and does not say which of the three applies. `businessCap .essential` takes the
  most of the three, without the barangay proviso, so it is a ceiling for any of them.
- Sec. 143(h) prints a figure only for a business that is subject to a tax of the NIRC (2% of
  gross sales or receipts). For another business the Code prints none, so `businessCap .other` is
  `none` and `otherNircCap` has the 2%.
- Sec. 143(f) taxes a bank on its gross receipts from lending and the other items printed, so
  `gross` is that figure for a bank.
- Sec. 218 prints levels for lands (by class), for buildings and other structures (by class and
  fair market value), for machinery and for special classes. `assessmentLevel` is the table
  for buildings, the only one by value. `landLevel` and `machineryLevel` hold the others.
  A class without a level in a table is `none`. Special classes depend on the actual use, which
  `PropClass` does not hold, so they have no function.
- "Not over" in Sec. 218 is a bound that holds the value: P175,000.00 or less is in the first row.

Left out: fees and charges (Secs. 147 to 155 other than Sec. 151), the community tax, barangay
taxes and the idle land tax, and case law.
-/

namespace PhLaw.Lgc.Tax
open PhLaw PhLaw.lgc

/-- Money is in centavos. -/
abbrev Centavos := Nat
/-- A rate in parts per million: one percent is `10_000`. -/
abbrev Ppm := Nat

/-! ## Rounding up -/

/-- `⌈a / b⌉` for `b > 0`. -/
def ceilDiv (a b : Nat) : Nat := (a + b - 1) / b

theorem le_mul_ceilDiv (a : Nat) {b : Nat} (hb : 0 < b) : a ≤ b * ceilDiv a b := by
  unfold ceilDiv
  have h1 := Nat.div_add_mod (a + b - 1) b
  have h2 := Nat.mod_lt (a + b - 1) hb
  omega

theorem ceilDiv_mono {a a' : Nat} (b : Nat) (h : a ≤ a') : ceilDiv a b ≤ ceilDiv a' b :=
  Nat.div_le_div_right (by omega)

/-! ## The levels of government -/

/-- A province, a municipality, a municipality within Metropolitan Manila (which Secs. 144,
233 and 235 treat like a city) and a city. -/
inductive Lgu where
  | province | municipality | mmMunicipality | city
  deriving DecidableEq, Repr

/-- The classes of business of Sec. 143 (a) to (h). -/
inductive BizClass where
  | manufacturer | wholesaler | essential | retailer | contractor | bank | peddler | other
  deriving DecidableEq, Repr

/-- The classes of property of Sec. 218. -/
inductive PropClass where
  | residential | agricultural | commercial | industrial | mineral | timberland
  | machinery | special
  deriving DecidableEq, Repr

/-! ## Franchise, professional and amusement taxes (Secs. 137, 139, 140) -/

cite franchise137 : sec137 at 2024-07-05 says "at a rate not exceeding fifty percent (50%) of one percent (1%) of the gross annual receipts for the preceding calendar year"
cite franchiseNew137 : sec137 at 2024-07-05 says "In the case of a newly started business, the tax shall not exceed one-twentieth (1/20) of one percent (1%) of the capital investment."

/-- Sec. 137: 50% of 1% of the gross annual receipts of the year before, or 1/20 of 1% of the
capital investment for a newly started business. -/
def franchiseCap (newBusiness : Bool) : Ppm := if newBusiness then 500 else 5000

cite professional139 : sec139 at 2024-07-05 says "shall in no case exceed Three hundred pesos (P300.00)"

/-- Sec. 139(a): P300 a year. -/
def professionalCap : Centavos := 30_000

cite amusement140 : sec140 at 2024-07-05 says "at a rate of not more than ten percent (10%) of the gross receipts from the admissions fees"

/-- Sec. 140(a) as it reads today: 10% of the gross receipts from admission fees. -/
def amusementCap : Ppm := 100_000

/-! ## Business tax (Sec. 143) -/

/-- One row of a schedule: a flat amount a year, or a rate on the gross. -/
inductive Row where
  | flat (c : Nat)
  | rate (p : Nat)
  deriving DecidableEq, Repr

/-- The most a row allows on `gross` centavos, times `n / d`, rounded up to the centavo. -/
def Row.val (n d : Nat) : Row → Nat → Nat
  | .flat c, _ => ceilDiv (c * n) d
  | .rate p, g => ceilDiv (g * p * n) (d * 1_000_000)

/-- A tier of a schedule: gross below the bound (none: no bound) pays the row. -/
abbrev Tier := Option Nat × Row

/-- The row of the first tier whose bound is above `g`. `none` when no tier holds `g`. -/
def pick : List Tier → Nat → Option Row
  | [], _ => none
  | (none, r) :: _, _ => some r
  | (some h, r) :: ts, g => if g < h then some r else pick ts g

/-- Sec. 143(a), manufacturers and the like, in centavos. -/
def mfrRows : List Tier := [
  (some 1_000_000, .flat 16_500),
  (some 1_500_000, .flat 22_000),
  (some 2_000_000, .flat 30_200),
  (some 3_000_000, .flat 44_000),
  (some 4_000_000, .flat 66_000),
  (some 5_000_000, .flat 82_500),
  (some 7_500_000, .flat 132_000),
  (some 10_000_000, .flat 165_000),
  (some 15_000_000, .flat 220_000),
  (some 20_000_000, .flat 275_000),
  (some 30_000_000, .flat 385_000),
  (some 50_000_000, .flat 550_000),
  (some 75_000_000, .flat 800_000),
  (some 100_000_000, .flat 1_000_000),
  (some 200_000_000, .flat 1_375_000),
  (some 300_000_000, .flat 1_650_000),
  (some 400_000_000, .flat 1_980_000),
  (some 500_000_000, .flat 2_310_000),
  (some 650_000_000, .flat 2_437_500),
  (none, .rate 3750)]

/-- Sec. 143(b), wholesalers, distributors and dealers. -/
def wholeRows : List Tier := [
  (some 100_000, .flat 1_800),
  (some 200_000, .flat 3_300),
  (some 300_000, .flat 5_000),
  (some 400_000, .flat 7_200),
  (some 500_000, .flat 10_000),
  (some 600_000, .flat 12_100),
  (some 700_000, .flat 14_300),
  (some 800_000, .flat 16_500),
  (some 1_000_000, .flat 18_700),
  (some 1_500_000, .flat 22_000),
  (some 2_000_000, .flat 27_500),
  (some 3_000_000, .flat 33_000),
  (some 4_000_000, .flat 44_000),
  (some 5_000_000, .flat 66_000),
  (some 7_500_000, .flat 99_000),
  (some 10_000_000, .flat 132_000),
  (some 15_000_000, .flat 187_000),
  (some 20_000_000, .flat 242_000),
  (some 30_000_000, .flat 330_000),
  (some 50_000_000, .flat 440_000),
  (some 75_000_000, .flat 660_000),
  (some 100_000_000, .flat 880_000),
  (some 200_000_000, .flat 1_000_000),
  (none, .rate 5000)]

/-- Sec. 143(e), contractors and other independent contractors. -/
def contrRows : List Tier := [
  (some 500_000, .flat 2_750),
  (some 1_000_000, .flat 6_160),
  (some 1_500_000, .flat 10_450),
  (some 2_000_000, .flat 16_500),
  (some 3_000_000, .flat 27_500),
  (some 4_000_000, .flat 38_500),
  (some 5_000_000, .flat 55_000),
  (some 7_500_000, .flat 88_000),
  (some 10_000_000, .flat 132_000),
  (some 15_000_000, .flat 198_000),
  (some 20_000_000, .flat 264_000),
  (some 25_000_000, .flat 363_000),
  (some 30_000_000, .flat 462_000),
  (some 40_000_000, .flat 616_000),
  (some 50_000_000, .flat 825_000),
  (some 75_000_000, .flat 925_000),
  (some 100_000_000, .flat 1_025_000),
  (some 200_000_000, .flat 1_150_000),
  (none, .rate 5000)]

/-- Sec. 143(d), retailers: 2% up to and including P400,000.00, then 1%. -/
def retailRows : List Tier := [
  (some 40_000_001, .rate 20_000),
  (none, .rate 10_000)]

cite mfr143a : sec143 at 2024-07-05 says "Less than P10,000.00 | P165.00\nP10,000.00 or more but less than | 15,000.00 | 220.00\n15,000.00 or more but less than | 20,000.00 | 302.00\n20,000.00 or more but less than | 30,000.00 | 440.00\n30,000.00 or more but less than | 40,000.00 | 660.00\n40,000.00 or more but less than | 50,000.00 | 825.00\n50,000.00 or more but less than | 75,000.00 | 1,320.00\n75,000.00 or more but less than | 100,000.00 | 1,650.00\n100,000.00 or more but less than | 150,000.00 | 2,200.00\n150,000.00 or more but less than | 200,000.00 | 2,750.00\n200,000.00 or more but less than | 300,000.00 | 3,850.00\n300,000.00 or more but less than | 500,000.00 | 5,500.00\n500,000.00 or more but less than | 750,000.00 | 8,000.00\n750,000.00 or more but less than | 1,000,000.00 | 10,000.00\n1,000,000.00 or more but less than | 2,000,000.00 | 13,750.00\n2,000,000.00 or more but less than | 3,000,000.00 | 16,500.00\n3,000,000.00 or more but less than | 4,000,000.00 | 19,800.00\n4,000,000.00 or more but less than | 5,000,000.00 | 23,100.00\n5,000,000.00 or more but less than | 6,500,000.00 | 24,375.00\n6,500,000.00 or more | at a rate not exceeding thirty-seven and a half percent (37½%) of one percent (1%)"
cite mfrTop143a : sec143 at 2024-07-05 says "6,500,000.00 or more | at a rate not exceeding thirty-seven and a half percent (37½%) of one percent (1%)"
cite whole143b : sec143 at 2024-07-05 says "Less than P1,000.00 | P18.00\nP1,000.00 or more but less than | P2,000.00 | 33.00\n2,000.00 or more but less than | 3,000.00 | 50.00\n3,000.00 or more but less than | 4,000.00 | 72.00\n4,000.00 or more but less than | 5,000.00 | 100.00\n5,000.00 or more but less than | 6,000.00 | 121.00\n6,000.00 or more but less than | 7,000.00 | 143.00\n7,000.00 or more but less than | 8,000.00 | 165.00\n8,000.00 or more but less than | 10,000.00 | 187.00\n10,000.00 or more but less than | 15,000.00 | 220.00\n15,000.00 or more but less than | 20,000.00 | 275.00\n20,000.00 or more but less than | 30,000.00 | 330.00\n30,000.00 or more but less than | 40,000.00 | 440.00\n40,000.00 or more but less than | 50,000.00 | 660.00\n50,000.00 or more but less than | 75,000.00 | 990.00\n75,000.00 or more but less than | 100,000.00 | 1,320.00\n100,000.00 or more but less than | 150,000.00 | 1,870.00\n150,000.00 or more but less than | 200,000.00 | 2,420.00\n200,000.00 or more but less than | 300,000.00 | 3,300.00\n300,000.00 or more but less than | 500,000.00 | 4,400.00\n500,000.00 or more but less than | 750,000.00 | 6,600.00\n750,000.00 or more but less than | 1,000,000.00 | 8,800.00\n1,000,000.00 or more but less than | 2,000,000.00 | 10,000.00\n2,000,000.00 or more | at a rate not exceeding fifty percent (50%) of one percent (1 %)."
cite wholeTop143b : sec143 at 2024-07-05 says "2,000,000.00 or more | at a rate not exceeding fifty percent (50%) of one percent (1 %)."
cite contr143e : sec143 at 2024-07-05 says "Less than P5,000.00 | P27.50\nP5,000.00 or more but less than | P10,000.00 | 61.60\n10,000.00 or more but less than | 15,000.00 | 104.50\n15,000.00 or more but less than | 20,000.00 | 165.00\n20,000.00 or more but less than | 30,000.00 | 275.00\n30,000.00 or more but less than | 40,000.00 | 385.00\n40,000.00 or more but less than | 50,000.00 | 550.00\n50,000.00 or more but less than | 75,000.00 | 880.00\n75,000.00 or more but less than | 100,000.00 | 1,320.00\n100,000.00 or more but less than | 150,000.00 | 1,980.00\n150,000.00 or more but less than | 200,000.00 | 2,640.00\n200,000.00 or more but less than | 250,000.00 | 3,630.00\n250,000.00 or more but less than | 300,000.00 | 4,620.00\n300,000.00 or more but less than | 400,000.00 | 6,160.00\n400,000.00 or more but less than | 500,000.00 | 8,250.00\n500,000.00 or more but less than | 750,000.00 | 9,250.00\n750,000.00 or more but less than | 1,000,000.00 | 10,250.00\n1,000,000.00 or more but less than | 2,000,000.00 | 11,500.00\n2,000,000.00 or more | at a rate not exceeding fifty percent (50%) of one percent (1%)"
cite contrTop143e : sec143 at 2024-07-05 says "2,000,000.00 or more | at a rate not exceeding fifty percent (50%) of one percent (1%)"
cite retail143d : sec143 at 2024-07-05 says "P400,000.00 or less | 2%\nmore than P400,000.00 | 1%"
cite bank143f : sec143 at 2024-07-05 says "On banks and other financial institutions, at a rate not exceeding fifty percent (50%) of one percent (1%) on the gross receipts of the preceding calendar year"
cite peddler143g : sec143 at 2024-07-05 says "at a rate not exceeding Fifty pesos (P50.00) per peddler annually"
cite essential143c : sec143 at 2024-07-05 says "at a rate not exceeding one-half (½) of the rates prescribed under subsection (a), (b) and (d) of this Section"
cite other143h : sec143 at 2024-07-05 says "the rate of tax shall not exceed two percent (2%) of gross sales or receipts of the preceding calendar year"
cite schedule143 : sec143 at 2024-07-05 says "The sanggunian concerned may prescribe a schedule of graduated tax rates but in no case to exceed the rates prescribed herein."
cite municipality143 : sec143 at 2024-07-05 says "The municipality may impose taxes on the following businesses:"
cite mm144 : sec144 at 2024-07-05 says "The municipalities within the Metropolitan Manila Area may levy taxes at rates which shall not exceed by fifty percent (50%) the maximum rates prescribed in the preceding section."
cite city151 : sec151 at 2024-07-05 says "The rates of taxes that the city may levy may exceed the maximum rates allowed for the province or municipality by not more than fifty percent (50%) except the rates of professional and amusement taxes."
cite barangay143d : sec143 at 2024-07-05 says "That barangays shall have the exclusive power to levy taxes, as provided under Section 152 hereof, on gross sales or receipts of the preceding calendar year of Fifty thousand pesos (P50,000.00) or less, in the case of cities, and Thirty thousand pesos (P30,000.00) or less, in the case of municipalities."

/-- The factor `n / d` of a level of government on the Sec. 143 rates: a municipality as printed,
a city or a Metropolitan Manila municipality 3/2 (Secs. 151 and 144), a province none. -/
def factor : Lgu → Option (Nat × Nat)
  | .province => none
  | .municipality => some (1, 1)
  | .mmMunicipality => some (3, 2)
  | .city => some (3, 2)

/-- Sec. 143(d)'s proviso: the gross (in centavos) up to which a barangay alone may tax a retailer. -/
def barangayOnly : Lgu → Nat
  | .city => 5_000_000
  | _ => 3_000_000

/-- The ceiling of Sec. 143, times `n / d`, with no barangay proviso. -/
def capCore (c : BizClass) (g : Centavos) (n d : Nat) : Option Centavos :=
  match c with
  | .manufacturer => (pick mfrRows g).map (·.val n d g)
  | .wholesaler => (pick wholeRows g).map (·.val n d g)
  | .contractor => (pick contrRows g).map (·.val n d g)
  | .retailer => (pick retailRows g).map (·.val n d g)
  | .essential =>
    match pick mfrRows g, pick wholeRows g, pick retailRows g with
    | some a, some b, some r => some (max (a.val n (2 * d) g) (max (b.val n (2 * d) g) (r.val n (2 * d) g)))
    | _, _, _ => none
  | .bank => some ((Row.rate 5000).val n d g)
  | .peddler => some ((Row.flat 5_000).val n d g)
  | .other => none

/-- Sec. 143 with Secs. 144 and 151: the most a business of class `c` may be taxed a year, on the
gross sales or receipts `gross` of the year before. A province levies no such tax. A retailer
whose gross is in the barangays' range has no ceiling. -/
def businessCap (c : BizClass) (lgu : Lgu) (gross : Centavos) : Option Centavos :=
  match factor lgu with
  | none => none
  | some (n, d) =>
    if c = .retailer ∧ gross ≤ barangayOnly lgu then none else capCore c gross n d

/-- Sec. 143(h): 2% of the gross sales or receipts, for a business subject to a tax of the NIRC,
times `n / d`. -/
def otherNircCap (lgu : Lgu) (gross : Centavos) : Option Centavos :=
  (factor lgu).map fun nd => (Row.rate 20_000).val nd.1 nd.2 gross

/-- Sec. 151: a city's ceiling is the municipal rate and half again, rounded down. -/
def cityRate (municipal : Nat) : Nat := municipal * 3 / 2

/-! ## Adjusting rates (Sec. 191) -/

cite adjust191 : sec191 at 2024-07-05 says "not oftener than once every five (5) years, but in no case shall such adjustment exceed ten percent (10%) of the rates fixed under this Code"

/-- Sec. 191: a rate raised by at most 10%, rounded down. -/
def adjusted (rate : Nat) : Nat := rate * 11 / 10

/-- Sec. 191: an adjustment in `lastYear` allows the next in `thisYear` when five years have passed. -/
def mayAdjust (lastYear thisYear : Nat) : Bool := decide (lastYear + 5 ≤ thisYear)

/-! ## Real property tax (Secs. 218, 233, 235) -/

cite rpt233a : sec233 at 2024-07-05 says "(a) In the case of a province, at the rate not exceeding one percent (1%) of the assessed value of real property; and"
cite rpt233b : sec233 at 2024-07-05 says "(b) In the case of a city or a municipality within the Metropolitan Manila Area, at the rate not exceeding two percent (2%) of the assessed value of real property."
cite sef235 : sec235 at 2024-07-05 says "may levy and collect an annual tax of one percent (1%) on the assessed value of real property which shall be in addition to the basic real property tax"

/-- Sec. 233: the basic real property tax, 1% for a province, 2% for a city or a municipality within
Metropolitan Manila. Another municipality has no basic tax in the Code. -/
def rptCap : Lgu → Option Ppm
  | .province => some 10_000
  | .municipality => none
  | .mmMunicipality => some 20_000
  | .city => some 20_000

/-- Sec. 235: the additional levy for the Special Education Fund, 1%. -/
def sefRate : Ppm := 10_000

cite land218 : sec218 at 2024-07-05 says "Residential | 20%\nAgricultural | 40%\nCommercial | 50%\nIndustrial | 50%\nMineral | 50%\nTimberland | 20%"
cite res218 : sec218 at 2024-07-05 says "P175,000.00 | 0%\nP175,000.00 | 300,000.00 | 10%\n300,000.00 | 500,000.00 | 20%\n500,000.00 | 750,000.00 | 25%\n750,000.00 | 1,000,000.00 | 30%\n1,000,000.00 | 2,000,000.00 | 35%\n2,000,000.00 | 5,000,000.00 | 40%\n5,000,000.00 | 10,000,000.00 | 50%\n10,000,000.00 | 60%"
cite agr218 : sec218 at 2024-07-05 says "P300,000.00 | 25%\nP300,000.00 | 500,000.00 | 30%\n500,000.00 | 750,000.00 | 35%\n750,000.00 | 1,000,000.00 | 40%\n1,000,000.00 | 2,000,000.00 | 45%\n2,000,000.00 | 50%"
cite com218 : sec218 at 2024-07-05 says "P300,000.00 | 30%\nP300,000.00 | 500,000.00 | 35%\n500,000.00 | 750,000.00 | 40%\n750,000.00 | 1,000,000.00 | 50%\n1,000,000.00 | 2,000,000.00 | 60%\n2,000,000.00 | 5,000,000.00 | 70%\n5,000,000.00 | 10,000,000.00 | 75%\n10,000,000.00 | 80%"
cite tim218 : sec218 at 2024-07-05 says "P300,000.00 | 45%\nP300,000.00 | 500,000.00 | 50%\n500,000.00 | 750,000.00 | 55%\n750,000.00 | 1,000,000.00 | 60%\n1,000,000.00 | 2,000,000.00 | 65%\n2,000,000.00 | 70%"
cite mach218 : sec218 at 2024-07-05 says "Agricultural | 40%\nResidential | 50%\nCommercial | 80%\nIndustrial | 80%"

/-- A tier of a table of levels: a fair market value below the bound (none: no bound) has the level. -/
abbrev LevelTier := Option Nat × Ppm

/-- The level of the first tier whose bound is above `v`. -/
def pickLevel : List LevelTier → Nat → Option Ppm
  | [], _ => none
  | (none, p) :: _, _ => some p
  | (some h, p) :: ts, v => if v < h then some p else pickLevel ts v

/-- Sec. 218(b)(1), buildings: residential. "Not over P175,000.00" is below 17,500,001 centavos. -/
def residentialLevels : List LevelTier := [
  (some 17_500_001, 0), (some 30_000_001, 100_000), (some 50_000_001, 200_000),
  (some 75_000_001, 250_000), (some 100_000_001, 300_000), (some 200_000_001, 350_000),
  (some 500_000_001, 400_000), (some 1_000_000_001, 500_000), (none, 600_000)]

/-- Sec. 218(b)(2), buildings: agricultural. -/
def agriculturalLevels : List LevelTier := [
  (some 30_000_001, 250_000), (some 50_000_001, 300_000), (some 75_000_001, 350_000),
  (some 100_000_001, 400_000), (some 200_000_001, 450_000), (none, 500_000)]

/-- Sec. 218(b)(3), buildings: commercial and industrial. -/
def commercialLevels : List LevelTier := [
  (some 30_000_001, 300_000), (some 50_000_001, 350_000), (some 75_000_001, 400_000),
  (some 100_000_001, 500_000), (some 200_000_001, 600_000), (some 500_000_001, 700_000),
  (some 1_000_000_001, 750_000), (none, 800_000)]

/-- Sec. 218(b)(4), buildings: timberland. -/
def timberlandLevels : List LevelTier := [
  (some 30_000_001, 450_000), (some 50_000_001, 500_000), (some 75_000_001, 550_000),
  (some 100_000_001, 600_000), (some 200_000_001, 650_000), (none, 700_000)]

/-- Sec. 218(b): the level for buildings and other structures of class `k` and fair market value
`marketValue`. Mineral, machinery and special property have no building table. -/
def assessmentLevel (k : PropClass) (marketValue : Centavos) : Option Ppm :=
  match k with
  | .residential => pickLevel residentialLevels marketValue
  | .agricultural => pickLevel agriculturalLevels marketValue
  | .commercial => pickLevel commercialLevels marketValue
  | .industrial => pickLevel commercialLevels marketValue
  | .timberland => pickLevel timberlandLevels marketValue
  | _ => none

/-- Sec. 218(a): the level for lands, by class. -/
def landLevel : PropClass → Option Ppm
  | .residential => some 200_000
  | .agricultural => some 400_000
  | .commercial => some 500_000
  | .industrial => some 500_000
  | .mineral => some 500_000
  | .timberland => some 200_000
  | _ => none

/-- Sec. 218(c): the level for machinery, by class. -/
def machineryLevel : PropClass → Option Ppm
  | .agricultural => some 400_000
  | .residential => some 500_000
  | .commercial => some 800_000
  | .industrial => some 800_000
  | _ => none

/-- The most a year's basic tax plus Special Education Fund levy can be on real property of
`marketValue` assessed at `level`: market value times level times (basic cap + SEF), rounded
up. `none` where the Code gives the unit no basic tax. -/
def rptDueAt (lgu : Lgu) (level : Ppm) (marketValue : Centavos) : Option Centavos :=
  (rptCap lgu).map fun r => ceilDiv (marketValue * level * (r + sefRate)) 1_000_000_000_000

/-- The most a year's basic tax plus SEF levy can be on a building or other structure of class
`k`, from Secs. 218, 233 and 235. -/
def rptDue (lgu : Lgu) (k : PropClass) (marketValue : Centavos) : Option Centavos :=
  (assessmentLevel k marketValue).bind fun level => rptDueAt lgu level marketValue

/-! ## Share in national internal revenue taxes (Sec. 284) -/

cite ira284 : sec284 at 2024-07-05 says "(a) On the first year of the effectivity of this Code, thirty percent (30%);\n(b) On the second year, thirty-five percent (35%); and\n(c) On the third year and thereafter, forty percent (40%)."
cite iraFloor284 : sec284 at 2024-07-05 says "but in no case shall the allotment be less than thirty percent (30%) of the collection of national internal revenue taxes of the third fiscal year preceding the current fiscal year"

/-- Sec. 284: the percent of the national internal revenue taxes that local governments share,
by year of effectivity (the first year is 1). Year 0 is before the Code and has the floor. -/
def iraShare (year : Nat) : Nat :=
  if year ≤ 1 then 30 else if year = 2 then 35 else 40

/-! ## Theorems -/

theorem adjusted_le (r : Nat) : adjusted r * 10 ≤ r * 11 := by
  unfold adjusted; omega

theorem iraShare_floor (y : Nat) : 30 ≤ iraShare y := by
  unfold iraShare; split <;> (try split) <;> omega

theorem rptCap_city_double : rptCap .city = (rptCap .province).map (2 * ·) := rfl

theorem cityRate_ge (m : Nat) : m ≤ cityRate m := by
  unfold cityRate; omega

/-- A factor above 1 never lowers a row's ceiling. -/
theorem val_city_ge (r : Row) (g : Nat) : r.val 1 1 g ≤ r.val 3 2 g := by
  cases r with
  | flat c => simp only [Row.val, ceilDiv]; omega
  | rate p =>
    simp only [Row.val, ceilDiv]
    generalize g * p = x
    omega

/-- The same for the half-rates of essential commodities. -/
theorem val_city_ge_half (r : Row) (g : Nat) : r.val 1 2 g ≤ r.val 3 4 g := by
  cases r with
  | flat c => simp only [Row.val, ceilDiv]; omega
  | rate p =>
    simp only [Row.val, ceilDiv]
    generalize g * p = x
    omega

theorem map_val_ge (o : Option Row) (g m t : Nat)
    (hm : o.map (·.val 1 1 g) = some m) (ht : o.map (·.val 3 2 g) = some t) : m ≤ t := by
  cases o with
  | none => simp at hm
  | some r =>
    simp only [Option.map_some, Option.some.injEq] at hm ht
    subst hm; subst ht
    exact val_city_ge r g

theorem capCore_city_ge (c : BizClass) (g m t : Nat)
    (hm : capCore c g 1 1 = some m) (ht : capCore c g 3 2 = some t) : m ≤ t := by
  cases c with
  | manufacturer => exact map_val_ge _ g m t hm ht
  | wholesaler => exact map_val_ge _ g m t hm ht
  | contractor => exact map_val_ge _ g m t hm ht
  | retailer => exact map_val_ge _ g m t hm ht
  | essential =>
    simp only [capCore, Nat.reduceMul] at hm ht
    cases h1 : pick mfrRows g <;> cases h2 : pick wholeRows g <;> cases h3 : pick retailRows g <;>
      simp only [h1, h2, h3] at hm ht <;> try simp at hm
    rename_i a b r
    simp only [Option.some.injEq] at hm ht
    subst hm; subst ht
    have := val_city_ge_half a g
    have := val_city_ge_half b g
    have := val_city_ge_half r g
    omega
  | bank =>
    simp only [capCore, Option.some.injEq] at hm ht
    subst hm; subst ht
    exact val_city_ge (.rate 5000) g
  | peddler =>
    simp only [capCore, Option.some.injEq] at hm ht
    subst hm; subst ht
    exact val_city_ge (.flat 5_000) g
  | other => simp [capCore] at hm

/-- A city's ceiling is at least a municipality's (Sec. 151). -/
theorem businessCap_city_ge (c : BizClass) (g m t : Nat)
    (hm : businessCap c .municipality g = some m) (ht : businessCap c .city g = some t) : m ≤ t := by
  simp only [businessCap, factor] at hm ht
  split at hm
  · simp at hm
  · split at ht
    · simp at ht
    · exact capCore_city_ge c g m t hm ht

/-- A municipality within Metropolitan Manila has a city's ceiling, except in the barangays'
range for retailers (Sec. 144). -/
theorem businessCap_mm_city (c : BizClass) (hc : c ≠ .retailer) (g : Nat) :
    businessCap c .mmMunicipality g = businessCap c .city g := by
  simp [businessCap, factor, hc]

/-! ## Within a schedule a larger gross is never taxed less

Not for every schedule: Sec. 143(d) and (e) print a lower amount for a larger gross at one
point each (see `PhLaw.Findings.LgcTax`). `asc` checks, row by row, that a table does not drop. -/

theorem val_mono_g (n d : Nat) (r : Row) {g g' : Nat} (h : g ≤ g') : r.val n d g ≤ r.val n d g' := by
  cases r with
  | flat c => exact Nat.le_refl _
  | rate p => exact ceilDiv_mono _ (Nat.mul_le_mul_right n (Nat.mul_le_mul_right p h))

/-- A table does not drop: the amount for the last gross of a tier is at most the amount for the
first gross of the next, and the bounds rise. -/
def asc (n d : Nat) : List Tier → Bool
  | [] => true
  | [_] => true
  | (none, _) :: _ :: _ => false
  | (some h, r) :: (t1, t2) :: ts =>
    decide (0 < h) && (match t1 with | none => true | some h' => decide (h < h')) &&
      decide (r.val n d (h - 1) ≤ t2.val n d h) && asc n d ((t1, t2) :: ts)

theorem pick_mono (n d : Nat) : ∀ (ts : List Tier), asc n d ts = true →
    ∀ (g g' : Nat) (r r' : Row), g ≤ g' → pick ts g = some r → pick ts g' = some r' →
      r.val n d g ≤ r'.val n d g'
  | [], _, _, _, _, _, _, h1, _ => by simp [pick] at h1
  | [(none, r0)], _, g, g', r, r', hg, h1, h2 => by
    simp only [pick, Option.some.injEq] at h1 h2
    subst h1; subst h2; exact val_mono_g n d _ hg
  | [(some h, r0)], _, g, g', r, r', hg, h1, h2 => by
    by_cases hg1 : g < h
    · by_cases hg2 : g' < h
      · simp only [pick, hg1, hg2, ite_true, Option.some.injEq] at h1 h2
        subst h1; subst h2; exact val_mono_g n d _ hg
      · simp [pick, hg2] at h2
    · simp [pick, hg1] at h1
  | (none, _) :: _ :: _, hasc, _, _, _, _, _, _, _ => by simp [asc] at hasc
  | (some h, r0) :: (t1, t2) :: ts, hasc, g, g', r, r', hg, h1, h2 => by
    simp only [asc, Bool.and_eq_true, decide_eq_true_eq] at hasc
    obtain ⟨⟨⟨hpos, hlt⟩, hval⟩, hrest⟩ := hasc
    by_cases hg1 : g < h
    · have e1 : r0 = r := by simpa [pick, hg1] using h1
      subst e1
      by_cases hg2 : g' < h
      · have e2 : r0 = r' := by simpa [pick, hg2] using h2
        subst e2; exact val_mono_g n d _ hg
      · have h2' : pick ((t1, t2) :: ts) g' = some r' := by simpa [pick, hg2] using h2
        have hp : pick ((t1, t2) :: ts) h = some t2 := by
          cases t1 with
          | none => rfl
          | some h' =>
            simp only [decide_eq_true_eq] at hlt
            simp [pick, hlt]
        have key := pick_mono n d ((t1, t2) :: ts) hrest h g' t2 r' (by omega) hp h2'
        exact Nat.le_trans (Nat.le_trans (val_mono_g n d _ (by omega : g ≤ h - 1)) hval) key
    · have h1' : pick ((t1, t2) :: ts) g = some r := by simpa [pick, hg1] using h1
      have h2' : pick ((t1, t2) :: ts) g' = some r' := by
        simpa [pick, show ¬ g' < h by omega] using h2
      exact pick_mono n d ((t1, t2) :: ts) hrest g g' r r' hg h1' h2'

theorem map_pick_mono (n d : Nat) (rows : List Tier) (hasc : asc n d rows = true) {g g' a b : Nat}
    (hg : g ≤ g') (ha : (pick rows g).map (·.val n d g) = some a)
    (hb : (pick rows g').map (·.val n d g') = some b) : a ≤ b := by
  cases hp : pick rows g with
  | none => simp [hp] at ha
  | some r =>
    cases hq : pick rows g' with
    | none => simp [hq] at hb
    | some r' =>
      simp only [hp, hq, Option.map_some, Option.some.injEq] at ha hb
      subst ha; subst hb
      exact pick_mono n d rows hasc g g' r r' hg hp hq

theorem asc_mfr : asc 1 1 mfrRows = true ∧ asc 3 2 mfrRows = true := by decide +kernel
theorem asc_whole : asc 1 1 wholeRows = true ∧ asc 3 2 wholeRows = true := by decide +kernel

theorem capCore_mono (n d : Nat) (h1 : asc n d mfrRows = true) (h2 : asc n d wholeRows = true)
    (c : BizClass) (hc : c = .manufacturer ∨ c = .wholesaler ∨ c = .bank ∨ c = .peddler)
    {g g' a b : Nat} (hg : g ≤ g') (ha : capCore c g n d = some a) (hb : capCore c g' n d = some b) :
    a ≤ b := by
  rcases hc with rfl | rfl | rfl | rfl
  · exact map_pick_mono n d _ h1 hg ha hb
  · exact map_pick_mono n d _ h2 hg ha hb
  · simp only [capCore, Option.some.injEq] at ha hb
    subst ha; subst hb; exact val_mono_g n d _ hg
  · simp only [capCore, Option.some.injEq] at ha hb
    subst ha; subst hb; exact Nat.le_refl _

/-- Within the schedules of manufacturers and of wholesalers, and for banks and peddlers, a larger
gross is not taxed less, for a municipality and for a city alike. -/
theorem businessCap_mono (c : BizClass)
    (hc : c = .manufacturer ∨ c = .wholesaler ∨ c = .bank ∨ c = .peddler) (lgu : Lgu)
    {g g' a b : Nat} (hg : g ≤ g') (ha : businessCap c lgu g = some a)
    (hb : businessCap c lgu g' = some b) : a ≤ b := by
  have hne : c ≠ .retailer := by rcases hc with rfl | rfl | rfl | rfl <;> decide
  cases lgu <;> simp only [businessCap, factor, hne, false_and, ite_false] at ha hb
  · simp at ha
  · exact capCore_mono 1 1 asc_mfr.1 asc_whole.1 c hc hg ha hb
  · exact capCore_mono 3 2 asc_mfr.2 asc_whole.2 c hc hg ha hb
  · exact capCore_mono 3 2 asc_mfr.2 asc_whole.2 c hc hg ha hb

end PhLaw.Lgc.Tax
