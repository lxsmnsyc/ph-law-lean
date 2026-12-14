import PhLaw.Family

/-
The Family Code edits read back at dates on both sides of each amending law.
-/
open PhLaw PhLaw.family

-- RA 6809, effective 1989-12-18: majority at eighteen, Arts. 235 and 237 repealed.
cite majority_twenty_one : art234 at 1989-12-17 says "at the age of twenty-one years"
cite majority_eighteen : art234 at 1989-12-18 says "at the age of eighteen years"
cite emancipation_by_marriage : art234 at 1989-12-17 says "By the marriage of the minor"
cite recorded_agreement_gone : art235 at 1989-12-17 says "recorded agreement"
cite recorded_agreement_repealed : art235 at 1989-12-18 is repealed
cite annulment_revival_repealed : art237 at 1989-12-18 is repealed
cite marriage_consent_twenty_one : art236 at 1989-12-18 says "parental consent until the age of twenty-one"

-- RA 8533, effective 1998-03-15: Art. 39 no longer prescribes.
cite nullity_prescribes : art39 at 1998-03-14 says "shall prescribe in ten years after this Code shall have taken effect"
cite nullity_not_prescribe : art39 at 1998-03-15 says "shall not prescribe."

-- RA 9255, effective 2004-03-19: the father's surname.
cite surname_mother_only : art176 at 2004-03-18 says "all other provisions in the Civil Code governing successional rights"
cite surname_father : art176 at 2004-03-19 says "may use the surname of their father"

-- RA 9858, effective 2010-02-16: legitimation below marrying age.
cite legitimation_1988 : art177 at 2010-02-15 says "Only children conceived and born outside of wedlock"
cite legitimation_below_age : art177 at 2010-02-16 says "below eighteen (18) years of age"

-- RA 10572, effective 2013-06-15: professions and exclusive property.
cite profession_1988 : art73 at 2013-06-14 says "(1) The objection is proper; and"
cite profession_today : art73 at 2013-06-15 says "enforced against the community property"
cite property_1988 : art111 at 2013-06-14 says "appear alone in court to litigate"
cite property_today : art111 at 2026-01-01 says "Either spouse may mortgage, encumber, alienate"

-- EO 227 is in the base: Art. 26 has the foreign divorce paragraph from 1988-08-03.
cite divorce_abroad : art26 at 1988-08-03 says "divorce is thereafter validly obtained abroad by the alien spouse"

/-- error: cite: Art. 234 on 1989-12-17 does not contain "age of eighteen years" -/
#guard_msgs in
cite majority_too_early : art234 at 1989-12-17 says "age of eighteen years"
