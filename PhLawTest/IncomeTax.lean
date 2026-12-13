import PhLaw.Nirc.IncomeTax

/-
Known values of the Sec. 24(A)(2) schedules. Tax is in centavos.
-/
namespace PhLawTest.IncomeTax
open PhLaw.Nirc.IncomeTax

example : tax s2023 1_000_000 = some 15_250_000 := by decide +kernel
example : tax s2018 1_000_000 = some 19_000_000 := by decide +kernel

-- The edges of a row: "not over" keeps the lower row, "over" takes the next.
example : tax s2023 250_000 = some 0 := by decide +kernel
example : tax s2023 250_001 = some 15 := by decide +kernel
example : tax s2023 0 = some 0 := by decide +kernel
example : tax s2023 8_000_000 = some 220_250_000 := by decide +kernel
example : tax s2023 8_000_001 = some 220_250_035 := by decide +kernel

-- The 1997 text, one income, three taxable years.
example : tax s1998 600_000 = some 15_900_000 := by decide +kernel
example : tax s1999 600_000 = some 15_800_000 := by decide +kernel
example : tax s2000 600_000 = some 15_700_000 := by decide +kernel

-- The RA 9504 print: P500,000 has a row, the next P4,500,000 have none.
example : tax s2008 500_000 = some 12_500_000 := by decide +kernel
example : tax s2008 600_000 = none := by decide +kernel
example : tax s2008 5_000_001 = some 156_500_032 := by decide +kernel

-- Schedules by taxable year.
example : (scheduleFor 2024).map (·.id) = some "s2023" := by decide +kernel
example : (scheduleFor 1997).map (·.id) = none := by decide +kernel
example : (scheduleFor 1998).map (·.id) = some "s1998" := by decide +kernel
example : (scheduleFor 1999).map (·.id) = some "s1999" := by decide +kernel
example : (scheduleFor 2007).map (·.id) = some "s2000" := by decide +kernel
example : (scheduleFor 2008).map (·.id) = some "s2008" := by decide +kernel
example : (scheduleFor 2017).map (·.id) = some "s2008" := by decide +kernel
example : (scheduleFor 2018).map (·.id) = some "s2018" := by decide +kernel
example : (scheduleFor 2022).map (·.id) = some "s2018" := by decide +kernel
example : (scheduleFor 2023).map (·.id) = some "s2023" := by decide +kernel

-- Every schedule is listed once, in order of years.
example : schedules.map (·.id) = ["s1998", "s1999", "s2000", "s2008", "s2018", "s2023"] := by
  decide +kernel

end PhLawTest.IncomeTax
