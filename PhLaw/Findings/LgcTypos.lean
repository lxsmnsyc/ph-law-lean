import PhLaw.Lgc

/-!
# Typos in the text of the Local Government Code

The base text is the Supreme Court E-Library page of RA 7160, with Lawphil's page as the second copy
and a Chan Robles page as the third (`data/lgc/sources/`). A word of the base is corrected in
`data/lgc/corrections.json` only when both other copies print the same corrected word in the same
sentence. The amending laws have no `corrections`: the text of each is the Lawphil page, the E-Library page
of the law is the only other copy of it, and Chan Robles pages of RA 9640 and RA 9244 were saved as a third
copy. Where the copies differ and fewer than two other copies print the corrected word, the word stays as
printed and a finding names which copy prints which word. Chan Robles pages of RA 11683 and RA 11535 could
not be fetched (every URL tried gave the site's home page), so those two laws have two copies.

A `cite` proves that the quote is in the section on a date. The findings describe wording only.
None uses case law.
-/

namespace PhLaw.Findings.LgcTypos
open PhLaw PhLaw.lgc

/-! ## 1. Words corrected in the base text -/

cite fix_sec41 : sec41 at 1992-01-01 says "shall be elected by district as may be provided for by law"
cite fix_sec100 : sec100 at 1992-01-01 says "the ensuing fiscal"
cite fix_sec111 : sec111 at 1992-01-01 says "the governor as"
cite fix_sec334 : sec334 at 1992-01-01 says "Representatives of the Commission on Audit shall"
cite fix_sec43 : sec43 at 1992-01-01 says "May 1994."
cite fix_sec140 : sec140 at 1992-01-01 says "thirty percent (30%)"
cite fix_sec444 : sec444 at 1992-01-01 says "municipality; provide efficient"
cite fix_sec458 : sec458 at 1992-01-01 says "under R.A. 6758"

/-! ## 2. Sec. 472: "Title Two under Book II" -/

cite title_two_under : sec472 at 1992-01-01 says "in accordance with Title Two under Book II of this Code;"

/-- Sec. 472 has one version: no later law touched it. -/
theorem sec472_one_version : sec472.history.length = 1 := by
  decide +kernel

/-! ## 3. Sec. 143: figures that differ between the copies -/

cite sec143_302 : sec143 at 1992-01-01 says "15,000.00 or more but less than | 20,000.00 | 302.00"
cite sec143_19800 : sec143 at 1992-01-01 says "3,000,000.00 or more but less than | 4,000,000.00 | 19,800.00"
cite sec143_last : sec143 at 1992-01-01 says "5,000,000.00 or more but less than | 6,500,000.00 | 24,375.00\n6,500,000.00 or more | at a rate not exceeding thirty-seven and a half percent"

/-- Sec. 143 has one version, so no later law restated the schedule. -/
theorem sec143_one_version : sec143.history.length = 1 := by
  decide +kernel

/-! ## 4. The E-Library page carries wording that neither other copy prints -/

cite elib_484 : sec484 at 1992-01-01 says "natural calamities and disasters"
cite elib_490 : sec490 at 1992-01-01 says "officer is mandatory"
cite elib_486 : sec486 at 1992-01-01 says "and at least one"

/-! ## 5. RA 9640 Sec. 140: four slips printed by two copies -/

cite sec140_admissions : sec140 at 2009-08-25 says "of the gross receipts from the admissions fees\n"
cite sec140_devided : sec140 at 2009-08-25 says "before the gross receipts are devided between said proprietors"
cite sec140_paintings : sec140 at 2009-08-25 says "recitals, paintings, and art exhibitions"
cite sec140_interest : sec140 at 2009-08-25 says "such surcharges, interest and penalties as it may deem appropriate."

/-- The words "devided" and "admissions fees" are in the version of RA 9640 and not in the one before. -/
theorem sec140_slips_come_from_ra9640 :
    (sec140.history.map (·.law)) = ["ra7160", "ra9640"] ∧
    (sec140.at (date! 2009-08-25)).map (contains (text! "devided")) = some true ∧
    (sec140.at (date! 2009-08-24)).map (contains (text! "devided")) = some false := by
  decide +kernel

/-! ## 6. RA 9244 Sec. 70: five slips printed by two copies -/

cite sec70_nits : sec70 at 2004-03-16 says "in the case of local government nits with a voting population"
cite sec70_positive : sec70 at 2004-03-16 says "acceptance of candidates to the positive and thereafter"
cite sec70_form : sec70 at 2004-03-16 says "within three (3) days form the issuance of the certification"
cite sec70_in : sec70 at 2004-03-16 says "cause its publication a national newspaper of general circulation"
cite sec70_therefore : sec70 at 2004-03-16 says "reasons and justifications therefore."

/-- The slips are in the version of RA 9244 and not in the one before. -/
theorem sec70_slips_come_from_ra9244 :
    (sec70.history.map (·.law)) = ["ra7160", "ra9244"] ∧
    (sec70.at (date! 2004-03-16)).map (contains (text! "local government nits")) = some true ∧
    (sec70.at (date! 2004-03-15)).map (contains (text! "local government nits")) = some false := by
  decide +kernel

/-! ## 7. RA 11683 Sec. 450 -/

cite sec450_territory : sec450 at 2022-04-10 says "(i) a contiguous territory of at least territory of at least one hundred (100) square kilometers"
cite sec450_population : sec450 at 2022-04-10 says "either a population of not less than one by the PSA"
cite sec450_before : sec450 at 2022-04-09 says "(i) a contiguous territory of at least one hundred (100) square kilometers"

/-- The slips are in the version of RA 11683 and not in the one before (RA 9009, which has the words
once). -/
theorem sec450_slips_come_from_ra11683 :
    (sec450.history.map (·.law)) = ["ra7160", "ra9009", "ra11683"] ∧
    (sec450.at (date! 2022-04-10)).map (contains (text! "of at least territory of at least")) = some true ∧
    (sec450.at (date! 2022-04-09)).map (contains (text! "of at least territory of at least")) = some false := by
  decide +kernel

/-! ## 8. RA 11535 Secs. 463 and 487 -/

cite sec463_stop : sec463 at 2021-05-11 says "a provincial accountant. a provincial engineer, a provincial budget officer"
cite sec463_al : sec463 at 2021-05-11 says "Al provincial CDO shall also be appointed"
cite sec487_preferable : sec487 at 2021-05-11 says "preferable a resident of the local government unit concerned"

end PhLaw.Findings.LgcTypos
