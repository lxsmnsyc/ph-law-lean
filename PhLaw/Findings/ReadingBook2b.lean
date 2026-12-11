import PhLaw.Rpc.Book2.Title08
import PhLaw.Rpc.Book2.Title09
import PhLaw.Rpc.Book2.Title10
import PhLaw.Rpc.Book2.Title11
import PhLaw.Rpc.Book2.Title12
import PhLaw.Rpc.Book2.Title13
import PhLaw.Rpc.Book2.Title14
import PhLaw.Rpc.Book2.Title15
import PhLaw.Rpc.Book1.Title01

/-!
# Reading findings, Book Two, Arts. 246 to 367

Every article of Book Two from Art. 246 to Art. 367 was read as in force on
2026-01-01. Each finding below quotes the text with a dated `cite`, so a changed
text breaks the build. A theorem is added where a finding claims more than the
presence of a quote, such as the absence of a word or two spellings in one article.

Left out on purpose: the death penalty, ages and obsolete names (`fossils`), and the
amendment timelines of Arts. 266-A and 335 (`history`). No case law is used.

Reading choices are named in each finding's statement in `data/findings/reading-book2b.json`.
-/

namespace PhLaw.Findings.ReadingBook2b
open PhLaw

/-! ### typo-correctional-spelling -/

cite a251_correctional : rpc.art251 at 2026-01-01 says "prision correctional in its medium and maximum periods"
cite a258_correctional : rpc.art258 at 2026-01-01 says "prision correctional in its medium and maximum periods"
cite a321_correctional : rpc.art321 at 2026-01-01 says "prision correctional in its medium and maximum periods"
cite a326_correctional : rpc.art326 at 2026-01-01 says "to prision correctional in its minimum period"
theorem art258_both_spellings :
    (rpc.art258 ⊨[2026-01-01] "prision correccional") ∧ (rpc.art258 ⊨[2026-01-01] "prision correctional") := by decide +kernel
theorem art321_both_spellings :
    (rpc.art321 ⊨[2026-01-01] "prision correccional") ∧ (rpc.art321 ⊨[2026-01-01] "prision correctional") := by decide +kernel

/-! ### typo-art274-semicolon -/

cite a274_semicolon : rpc.art274 at 2026-01-01 says "The penalty of arresto mayor; in its maximum period to prision correccional in its minimum period"

/-! ### typo-art300-garbled -/

cite a300_garbled : rpc.art300 at 2026-01-01 says "The robbery mentioned in the next preceding article, to a band, if committed in an uninhabited place and by a band"

/-! ### typo-art303-missing-in -/

cite a303_missing_in : rpc.art303 at 2026-01-01 says "In the cases enumerated articles 299 and 302"

/-! ### typo-art306-missing-or -/

cite a306_missing_or : rpc.art306 at 2026-01-01 says "or to obtain ransom, for any other purpose to be attained by means of force and violence"

/-! ### typo-art320-or-for-of -/

cite a320_or_for_of : rpc.art320 at 2026-01-01 says "the burning merely constitutes an overt act in the commission or another violation of law"

/-! ### typo-art326b-defendants -/

cite a326b_defendants : rpc.art326B at 2026-01-01 says "necessary in the course of the defendants business"

/-! ### typo-art361-stray-period -/

cite a361_stray_period : rpc.art361 at 2026-01-01 says "the matter charged as libelous is. true"

/-! ### typo-art337-offender-have -/

cite a337_offender_have : rpc.art337 at 2026-01-01 says "seduction is committed when the offender have carnal knowledge of any of the persons"

/-! ### typo-art360-the-chapter -/

cite a360_the_chapter : rpc.art360 at 2026-01-01 says "as provided for in the chapter shall be conducted"
cite a360_this_chapter : rpc.art360 at 2026-01-01 says "as provided for in this chapter, shall be filed"

/-! ### typo-art278-capital-years -/

cite a278_capital_years : rpc.art278 at 2026-01-01 says "under sixteen (16) Years of age"
cite a278_lower_years : rpc.art278 at 2026-01-01 says "under sixteen (16) years of age to perform"

/-! ### typo-art365-less-serious-felony -/

cite a365_less_grave : rpc.art365 at 2026-01-01 says "if it would have constituted a less grave felony"
cite a365_less_serious : rpc.art365 at 2026-01-01 says "if it would have constituted a less serious felony"
cite a9_less_grave : rpc.art9 at 2026-01-01 says "Less grave felonies are those which the law punishes"
theorem art9_no_less_serious_felony :
    ¬ (rpc.art9 ⊨[2026-01-01] "less serious felony") := by decide +kernel

/-! ### reference-art266a-this-act -/

cite a266a_this_act : rpc.art266A at 2026-01-01 says "As used in this Act, non-abusive shall mean"
cite a266a_this_act_2022 : rpc.art266A at 2022-03-23 says "As used in this Act, non-abusive shall mean"
theorem art266A_no_this_act_before_2022 :
    ¬ (rpc.art266A ⊨[2022-03-22] "this Act") := by decide +kernel
theorem art266A_no_this_code :
    ¬ (rpc.art266A ⊨[2026-01-01] "this Code") := by decide +kernel

/-! ### reference-art336-repealed-art335 -/

cite a336_preceding : rpc.art336 at 2026-01-01 says "under any of the circumstances mentioned in the preceding article"
cite art335_empty : rpc.art335 at 2026-01-01 is repealed

/-! ### reference-art271-two-preceding-articles -/

cite a271_two_preceding : rpc.art271 at 2026-01-01 says "If the person committing any of the crimes covered by the two (2) preceding articles shall be the father or the mother of the minor"
cite a269_unlawful_arrest : rpc.art269 at 2026-01-01 says "shall arrest or detain another for the purpose of delivering him to the proper authorities"
theorem art269_no_minor :
    ¬ (rpc.art269 ⊨[2026-01-01] "minor") := by decide +kernel

/-! ### contradiction-art321-arson-small-damage -/

cite a321_3a : rpc.art321 at 2026-01-01 says "(a), (c) and (d) in the next preceding subdivision does not exceed 6,000 pesos"
cite a321_2d : rpc.art321 at 2026-01-01 says "(d) If grain fields, pasture lands, forests, or planting are set on fire, and the damage caused exceeds 6,000 pesos"
cite a321_4b : rpc.art321 at 2026-01-01 says "paragraphs (c) and (d) of subdivision 2 of this article does not exceed 200 pesos"
cite a321_pen3 : rpc.art321 at 2026-01-01 says "3. By prision mayor:"
cite a321_pen4 : rpc.art321 at 2026-01-01 says "4. By prision correccional in its maximum period to prision mayor in its medium period:"
cite a321_pen8 : rpc.art321 at 2026-01-01 says "8. The penalty of arresto mayor and a fine ranging from fifty to one hundred per centum of the damage caused"
cite a321_8 : rpc.art321 at 2026-01-01 says "the property burned consist of grain fields, pasture lands, forests, or plantations when the value of such property does not exceed 200 pesos"

/-! ### contradiction-art344-pardon-vs-art266c -/

cite a344_rape : rpc.art344 at 2026-01-01 says "seduction, abduction, rape or acts of lasciviousness, shall not be prosecuted except upon a complaint filed by the offended party or her parents, grandparents, or guardian"
cite a344_pardon : rpc.art344 at 2026-01-01 says "nor, in any case, if the offender has been expressly pardoned by the above named persons"
cite a266c_marriage : rpc.art266C at 2026-01-01 says "The subsequent valid marriage between the offender and the offended party shall extinguish the criminal action or the penalty imposed"
cite a266c_forgiveness : rpc.art266C at 2026-01-01 says "In case it is the legal husband who is the offender, the subsequent forgiveness by the wife as the offended party shall extinguish the criminal action or the penalty"

end PhLaw.Findings.ReadingBook2b
