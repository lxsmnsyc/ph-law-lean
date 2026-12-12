import PhLaw.Nirc

/-!
# Typos in the National Internal Revenue Code that the laws print

Each finding is a slip that a scan of the law prints, except the RA 9504 finding: no scan
of RA 9504 was found, only web copies (Lawphil and the E-Library page) were checked, and
those printed slips of their own in other laws. The statement of each finding says which.
A slip that only the web copies print and a scan corrects is a data fix, not a finding: see
`docs/roadmaps/v1/nodes/nirc-typos/outcome.md`.

A `cite` proves the quote is in the section on a date. `sec24_2018_drops_overtime_words`
proves that words are absent, so the finding that uses it is marked Lean.
-/

namespace PhLaw.Findings.NircTypos
open PhLaw

/-! ## RA 9504, Sec. 24: "Over P5000,000" in the rate table -/

cite sec24_ra9504_row : nirc.sec24 at 2008-06-17 says "Over P5000,000 | P125,000+32% of the excess over P500,000"
cite sec24_ra9504_row_last : nirc.sec24 at 2016-06-10 says "Over P5000,000 | P125,000+32% of the excess over P500,000"

/-! ## RA 10963, Sec. 24(A)(2)(a): words lost from the minimum wage earner proviso -/

cite sec24_ra9504_proviso : nirc.sec24 at 2016-06-10 says "That the holiday pay, overtime pay, night shift differential pay and hazard pay received by such minimum wage earners shall likewise be exempt from income tax"
cite sec24_ra10963_proviso : nirc.sec24 at 2018-01-01 says "That the holiday pay, pay received by such minimum wage earners shall likewise be exempt from income tax"
cite sec24_today_proviso : nirc.sec24 at 2026-04-09 says "That the holiday pay, pay received by such minimum wage earners shall likewise be exempt from income tax"

/-- The words that RA 9504 printed are not in Sec. 24 on 2018-01-01. -/
theorem sec24_2018_drops_overtime_words :
    ¬ ContainsAt nirc.sec24 (date! 2018-01-01)
      (text! "overtime pay, night shift differential pay and hazard pay") := by
  decide +kernel

/-! ## RA 12214, Sec. 34: two paragraphs labelled (M) -/

cite sec34_new_m : nirc.sec34 at 2026-04-09 says "(M) An additional deduction of fifty percent (50%) of the employer's actual contributions"
cite sec34_old_m : nirc.sec34 at 2026-04-09 says "(M) Premium Payments on Health and/or Hospitalization Insurance of an Individual Taxpayer"
cite sec34_before_ra12214 : nirc.sec34 at 2024-12-24 says "(M) Premium Payments on Health and/or Hospitalization Insurance of an Individual Taxpayer"

/-! ## RA 12214, Sec. 127: "one-tenths" -/

cite sec127_one_tenths : nirc.sec127 at 2026-04-09 says "in lieu of capital gains tax, a tax at the rate of one-tenths of one percent (1/10 of 1%)"

/-! ## RA 11976, Sec. 236: "transfering" -/

cite sec236_transfering : nirc.sec236 at 2026-04-09 says "if the transfering registered person is subject of an audit investigation"

end PhLaw.Findings.NircTypos
