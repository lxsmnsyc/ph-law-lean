import PhLaw.Labor
import PhLaw.Renumbering.Labor

/-!
# Numbers that the 2015 renumbering of the Labor Code leaves ambiguous

The ids of this repo are the numbers before DOLE Department Advisory No. 001-15 (2015).
`PhLaw.renumbering.labor.pairs` is the advisory's map. Three post-2015 facts and two texts
that cite an article by number are read against it.

The latest version of the code is dated 2019-10-01.
-/

namespace PhLaw.Findings.LaborRenumber
open PhLaw PhLaw.labor PhLaw.renumbering.labor

/-! ## 1. RA 10757 and RA 10789 print the new numbers 302 and 302-A -/

cite art287_penal : art287 at 2019-10-01 says "subject to the penal provisions provided under Article 302 of this Code"
cite art287a_benefits : art287A at 2019-10-01 says "all retirement benefits provided for under Article 302 of this Code"

/-- The article the text calls "Article 302" is id 287 (Retirement) in the advisory's numbering. In this
repo's ids, 302 is the Repealing clause, and the penalties are id 288, which the advisory numbers 303. -/
theorem art302_is_retirement :
    oldOf "302" = some "287" ∧ newOf "302" = some "317" ∧ newOf "288" = some "303" := by
  decide +kernel

/-- The headings of ids 287, 287-A, 288 and 302. -/
theorem art302_headings :
    (art287.history.getLast?.map (·.heading)) = some "Retirement." ∧
    (art287A.history.getLast?.map (·.heading)) = some "Retirement Age of Racehorse Jockeys." ∧
    (art288.history.getLast?.map (·.heading)) = some "Penalties." ∧
    (art302.history.getLast?.map (·.heading)) = some "Repealing clause." := by
  decide +kernel

/-! ## 2. Art. 237 says "Subject to Article 284" -/

cite art237_subject : art237 at 2019-10-01 says "Subject to Article 284, if the applicant for registration is a federation or a national union"

/-- Id 284 is Disease as a ground for termination, which the advisory numbers 299. The number 284 of
the advisory is id 269, the prohibition against aliens. Neither is about registration of federations. -/
theorem art284_either_way :
    newOf "284" = some "299" ∧ oldOf "284" = some "269" ∧
    (art284.history.getLast?.map (·.heading)) = some "Disease as Ground for Termination." ∧
    (art269.history.getLast?.map (·.heading)) = some "Prohibition against aliens; Exceptions." ∧
    (art237.history.getLast?.map (·.heading)) = some "Additional Requirements for Federations or National Unions." := by
  decide +kernel

end PhLaw.Findings.LaborRenumber
