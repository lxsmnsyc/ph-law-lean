import PhLaw.Lgc.Tax

/-
Worked examples for the local tax model, with the figures worked out by hand from the text of
Secs. 137, 139, 140, 143, 144, 151, 191, 218, 233, 235 and 284 as in force on 2024-07-05.
Money is in centavos and rates in parts per million.
-/
namespace PhLawTest.LgcTax
open PhLaw.Lgc.Tax

-- Secs. 137, 139, 140.
example : franchiseCap false = 5000 ∧ franchiseCap true = 500 := by decide
example : professionalCap = 30_000 ∧ amusementCap = 100_000 := by decide

-- The contract's usage lines.
#eval rptCap .province
#eval rptCap .municipality
#eval businessCap .retailer .municipality 50_000_000
#eval businessCap .retailer .city 50_000_000
#eval iraShare 3
example : rptCap .province = some 10000 := by decide
example : rptCap .municipality = none := by decide
-- P500,000 of retail sales: 1% is P5,000; a city may go 50% higher, P7,500.
example : businessCap .retailer .municipality 50_000_000 = some 500_000 := by decide
example : businessCap .retailer .city 50_000_000 = some 750_000 := by decide
example : iraShare 3 = 40 := by decide

-- Sec. 143(d): 2% up to P400,000.00, 1% above. The barangays alone tax P30,000 or less in a
-- municipality and P50,000 or less in a city.
example : businessCap .retailer .municipality 40_000_000 = some 800_000 := by decide
example : businessCap .retailer .municipality 40_000_001 = some 400_001 := by decide
example : businessCap .retailer .municipality 3_000_000 = none := by decide
example : businessCap .retailer .municipality 3_000_001 = some 60_001 := by decide
example : businessCap .retailer .city 5_000_000 = none := by decide
example : businessCap .retailer .city 5_000_001 = some 150_001 := by decide
example : businessCap .retailer .mmMunicipality 4_000_000 = some 120_000 := by decide
example : businessCap .retailer .province 50_000_000 = none := by decide

-- Sec. 143(a): manufacturers.
example : businessCap .manufacturer .municipality 0 = some 16_500 := by decide
example : businessCap .manufacturer .municipality 999_999 = some 16_500 := by decide
example : businessCap .manufacturer .municipality 1_000_000 = some 22_000 := by decide
example : businessCap .manufacturer .municipality 649_999_999 = some 2_437_500 := by decide
-- 37.5% of 1% of P6,500,000.00 is P24,375.00, the same as the row below it.
example : businessCap .manufacturer .municipality 650_000_000 = some 2_437_500 := by decide
example : businessCap .manufacturer .city 650_000_000 = some 3_656_250 := by decide
example : businessCap .manufacturer .city 1_000_000 = some 33_000 := by decide
-- Rounded up to the centavo: 3/2 of P0.01 is P0.02.
example : businessCap .peddler .municipality 0 = some 5_000 := by decide
example : businessCap .peddler .city 0 = some 7_500 := by decide

-- Sec. 143(b): wholesalers.
example : businessCap .wholesaler .municipality 99_999 = some 1_800 := by decide
example : businessCap .wholesaler .municipality 100_000 = some 3_300 := by decide
example : businessCap .wholesaler .municipality 200_000_000 = some 1_000_000 := by decide
example : businessCap .wholesaler .municipality 300_000_000 = some 1_500_000 := by decide
example : businessCap .wholesaler .city 300_000_000 = some 2_250_000 := by decide

-- Sec. 143(e): contractors. The top row (0.5% of P2,000,000) is under the row below it.
example : businessCap .contractor .municipality 199_999_999 = some 1_150_000 := by decide
example : businessCap .contractor .municipality 200_000_000 = some 1_000_000 := by decide

-- Sec. 143(f), (g), (h): banks, peddlers, other businesses.
example : businessCap .bank .municipality 100_000_000 = some 500_000 := by decide
example : businessCap .bank .city 100_000_000 = some 750_000 := by decide
example : businessCap .other .municipality 100_000_000 = none := by decide
example : otherNircCap .municipality 100_000_000 = some 2_000_000 := by decide
example : otherNircCap .province 100_000_000 = none := by decide
example : businessCap .manufacturer .province 100_000_000 = none := by decide

-- Sec. 143(c): half of the most of (a), (b) and (d). On P100,000: manufacturers P2,200,
-- wholesalers P1,870 and retailers 2% of P100,000 = P2,000, so half of P2,200. On P1,000,000:
-- P13,750, P10,000 and P10,000, so half of P13,750.
example : businessCap .essential .municipality 10_000_000 = some 110_000 := by decide
example : businessCap .essential .municipality 100_000_000 = some 687_500 := by decide

-- Sec. 151: cityRate.
example : cityRate 10_000 = 15_000 ∧ cityRate 1 = 1 ∧ cityRate 3 = 4 := by decide

-- Sec. 191.
example : adjusted 100 = 110 ∧ adjusted 5 = 5 ∧ adjusted 10 = 11 := by decide
example : mayAdjust 2020 2024 = false ∧ mayAdjust 2020 2025 = true := by decide

-- Secs. 233 and 235.
example : rptCap .city = some 20_000 ∧ rptCap .mmMunicipality = some 20_000 ∧ sefRate = 10_000 := by decide

-- Sec. 218: buildings. P175,000.00 is the last peso of the first row of the residential table.
example : assessmentLevel .residential 17_500_000 = some 0 := by decide
example : assessmentLevel .residential 17_500_001 = some 100_000 := by decide
example : assessmentLevel .residential 1_000_000_000 = some 500_000 := by decide
example : assessmentLevel .residential 1_000_000_001 = some 600_000 := by decide
example : assessmentLevel .agricultural 30_000_000 = some 250_000 := by decide
example : assessmentLevel .commercial 200_000_000 = some 600_000 := by decide
example : assessmentLevel .industrial 1_000_000_001 = some 800_000 := by decide
example : assessmentLevel .timberland 50_000_000 = some 500_000 := by decide
example : assessmentLevel .timberland 50_000_001 = some 550_000 := by decide
example : assessmentLevel .mineral 100 = none ∧ assessmentLevel .machinery 100 = none ∧
    assessmentLevel .special 100 = none := by decide
example : landLevel .residential = some 200_000 ∧ landLevel .mineral = some 500_000 ∧
    landLevel .machinery = none := by decide
example : machineryLevel .commercial = some 800_000 ∧ machineryLevel .mineral = none := by decide

-- rptDue: P1,000,000 of commercial building is at the 50% level, P500,000 assessed; a province
-- may levy 1% + 1% on that, P10,000; a city 2% + 1%, P15,000.
example : rptDue .province .commercial 100_000_000 = some 1_000_000 := by decide
example : rptDue .city .commercial 100_000_000 = some 1_500_000 := by decide
example : rptDue .municipality .commercial 100_000_000 = none := by decide
example : rptDue .city .special 100_000_000 = none := by decide
example : rptDueAt .province 200_000 100_000_000 = some 400_000 := by decide

-- Sec. 284.
example : iraShare 1 = 30 ∧ iraShare 2 = 35 ∧ iraShare 3 = 40 ∧ iraShare 30 = 40 ∧ iraShare 0 = 30 := by decide
