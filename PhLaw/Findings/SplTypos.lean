import PhLaw.Ra9165
import PhLaw.Ra10175
import PhLaw.Bp22
import PhLaw.Ra3019
import PhLaw.Pd1612
import PhLaw.Ra9262

/-!
# Typos in the text of the six special penal laws

The base text of each law is the Supreme Court E-Library page, with Lawphil's page as the second
copy and, for RA 3019, RA 9262, RA 9165, RA 10175 and PD 1612, a Chan Robles page as the third
(`data/<id>/sources/`). A word of the base is corrected in `data/<id>/corrections.json` only when
both other copies print the same corrected word in the same sentence and the corrected word reads
in its sentence. Where the copies differ and the base reads, the base stays and a finding names
which copy prints which word. No Chan Robles page of BP 22 could be fetched (every URL tried gave
the site's home page), so BP 22 has two copies.

A `cite` proves that the quote is in the section on a date. The findings describe wording only.
None uses case law.
-/

namespace PhLaw.Findings.SplTypos
open PhLaw

/-- The heading of the last version of an article. -/
def lastHeading (a : Article) : Option String := a.history.getLast?.map (·.heading)

/-! ## 1. Words corrected in the base text -/

cite fix1_ra3019_sec3 : ra3019.sec3 at 1960-08-17 says "(d) Accepting or having any member of his family accept employment"
cite fix2_ra3019_sec3 : ra3019.sec3 at 1960-08-17 says "during the pendency thereof or within one year"
cite fix3_ra9262_sec3 : ra9262.sec3 at 2004-03-27 says "(a) rape, sexual harassment, acts of lasciviousness"
cite fix4_ra9262_sec3 : ra9262.sec3 at 2004-03-27 says "coercion, harassment or arbitrary deprivation"
cite fix5_ra9262_sec5 : ra9262.sec5 at 2004-03-27 says "personal belongings or inflicting harm to animals or pets"
cite fix6_ra9262_sec8 : ra9262.sec8 at 2004-03-27 says "removal of personal belongings;"
cite fix7_ra9262_sec26 : ra9262.sec26 at 2004-03-27 says "do not incur any criminal and civil liability"
cite fix9_ra9165_sec21 : ra9165.sec21 at 2002-07-04 says "Provided, further, That a representative sample, duly weighed and recorded is retained"
cite fix9b_ra9165_sec21 : ra9165.sec21 at 2014-08-07 says "Provided, further, That a representative sample, duly weighed and recorded is retained"
cite fix10_ra9165_sec97 : ra9165.sec97 at 2002-07-04 says "ten (10) years from the effectivity of this Act"
cite fix11_pd1612_sec3 : pd1612.sec3 at 1979-03-02 says "b) The penalty of prision correccional in its medium and maximum periods"
cite fix12_pd1612_sec3 : pd1612.sec3 at 1979-03-02 says "c) The penalty of prision correccional in its minimum and medium periods"
cite fix13_pd1612_sec3 : pd1612.sec3 at 1979-03-02 says "to prision correccional in its minimum period"

/-- The heading of RA 9262 Sec. 24 is "Prescriptive Period." (E-Library prints "Prescription Period."), and
Sec. 21 of RA 9165 has one more version than the base, RA 10640's, which carries the corrected word. -/
theorem fix8_ra9262_sec24_heading :
    lastHeading ra9262.sec24 = some "Prescriptive Period." ∧
    (ra9165.sec21.history.map (·.law)) = ["ra9165", "ra10640"] := by
  decide +kernel

/-! ## 2. Words that the edit of BP 195 corrected earlier (spl-text) -/

cite fix14_ra3019_sec13 : ra3019.sec13 at 1982-03-16 says "he shall lose all retirement or gratuity benefits"
cite fix15_ra3019_sec13 : ra3019.sec13 at 1982-03-16 says "under any law, but if he is acquitted"

/-! ## 3. RA 9262 Sec. 39: E-Library leaves out the Commission on Human Rights -/

cite sec39_without_chr : ra9262.sec39 at 2004-03-27 says "(c) Civil Service Commission (CSC);\n(d) Council for the Welfare of Children (CWC);"

/-- Sec. 39 has one version, so no later law took the Commission out. The text on 2004-03-27 does not
contain "Commission on Human". -/
theorem sec39_no_chr :
    ra9262.sec39.history.length = 1 ∧
    (ra9262.sec39.at (date! 2004-03-27)).map (contains (text! "Commission on Human")) = some false := by
  decide +kernel

/-! ## 4. RA 9262 Secs. 23 and 24 print "5(I)" for Sec. 5(i) -/

cite sec23_big_i : ra9262.sec23 at 2004-03-27 says "acts punishable under Section 5(g) to 5(I)."
cite sec24_big_i : ra9262.sec24 at 2004-03-27 says "Acts falling under Sections 5(g) to 5(I) shall prescribe in ten (10) years."
cite sec5_item_i : ra9262.sec5 at 2004-03-27 says "(i) Causing mental or emotional anguish"

/-! ## 5. RA 9165: words that Lawphil and Chan Robles print differently and the base keeps -/

cite sec11_mdma : ra9165.sec11 at 2002-07-04 says "methylenedioxymethamphetamine (MDMA) or \"ecstasy\""
cite sec59_be : ra9165.sec59 at 2002-07-04 says "of this Act and be subjected under Section 61"
cite sec62_the : ra9165.sec62 at 2002-07-04 says "In the event the Board determines"
cite sec81_estimated : ra9165.sec81 at 2002-07-04 says "seizures of and estimated need for"
cite sec84_seized : ra9165.sec84 at 2002-07-04 says "action on seized or confiscated drugs"

/-! ## 6. RA 3019: words that Lawphil and Chan Robles leave out -/

cite sec7_first : ra3019.sec7 at 1960-08-17 says "may file their first statements in the following months of January"
cite sec9_fair : ra3019.sec9 at 1960-08-17 says "or the fair value of such thing"
cite sec9_violating : ra3019.sec9 at 1960-08-17 says "(b) Any public officer violating any of the provisions of Section 7"
cite sec9_fair_bp195 : ra3019.sec9 at 1982-03-16 says "or the fair value of such thing"

/-- Sec. 7 was amended by RA 3047, which prints "first" as well; Sec. 9 was edited by BP 195, whose own page
prints "fair" and "violating" (data/ra3019/sources/bp195.html and sc-elibrary-bp195.html). -/
theorem ra3019_sec9_edit_law :
    (ra3019.sec9.history.map (·.law)).contains "bp195" = true ∧
    (ra3019.sec7.history.map (·.law)).contains "ra3047" = true := by
  decide +kernel

/-! ## 7. BP 22 Sec. 2: Lawphil drops "five" -/

cite bp22_five : bp22.sec2 at 1979-04-24 says "within five (5) banking days after receiving notice"

/-! ## 8. RA 10175: a question mark for the closing quotation mark -/

cite sec1_query : ra10175.sec1 at 2012-10-03 says "Cybercrime Prevention Act of 2012?."
cite sec8_query : ra10175.sec8 at 2012-10-03 says "Anti-Child Pornography Act of 2009?: Provided"

end PhLaw.Findings.SplTypos
