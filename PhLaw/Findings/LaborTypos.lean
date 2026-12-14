import PhLaw.Labor

/-!
# Typos in the Labor Code text

The base text is the Supreme Court E-Library copy of PD 442 with PD 570-A applied. Word by
word it was compared with Lawphil's consolidated page, Chan Robles' consolidated page, the
legaldex copy (a University of Minnesota copy was read but not saved, so no finding rests on it). A word is corrected
in `data/labor/corrections.json` only when two other copies print it. The text of later laws
(`data/labor/edits/`) carries its own correction list, for the words of the law's page that it
changes. Each statement says which copy prints which word.

A `cite` proves that the quote is in the article on a date. The findings describe wording
only. None uses case law.
-/

namespace PhLaw.Findings.LaborTypos
open PhLaw PhLaw.labor

/-! ## 1. Words corrected in the base text -/

cite fix1_art29 : labor.art29 at 1974-11-01 says "be used directly"
cite fix2_art45 : labor.art45 at 1974-11-01 says "and as ex"
cite fix3_art53 : labor.art53 at 1974-11-01 says "of age at"
cite fix4_art103 : labor.art103 at 1974-11-01 says "payments are made"
cite fix5_art108 : labor.art108 at 1974-11-01 says "subcontractor to furnish"
cite fix6_art114 : labor.art114 at 1974-11-01 says "Labor in appropriate"
cite fix7_art137 : labor.art137 at 1974-11-01 says "shall be unlawful"
cite fix8_art144 : labor.art144 at 1974-11-01 says "the househelper in"
cite fix9_art167 : labor.art167 at 1974-11-01 says "medicine and other"
cite fix10_art209y : labor.art209y at 1974-11-01 says "the twelfth of"
cite fix11_art227 : labor.art227 at 1974-11-01 says "or if there"
cite fix12_art249 : labor.art249 at 1974-11-01 says "or other things"
cite fix13_art273 : labor.art273 at 1974-11-01 says "relevance of labor"
cite fix14_art284 : labor.art284 at 1974-11-01 says "considered as one"
cite fix15_art288 : labor.art288 at 1974-11-01 says "fine of not less"
cite fix16_art212 : labor.art212 at 1974-11-01 says "in connection with any current labor dispute"
cite fix17_art218 : labor.art218 at 2019-10-01 says "and to testify in any investigation or hearing"
cite fix18_art241 : labor.art241 at 2019-10-01 says "any compensation other than the salaries and expenses"
cite fix19_art241 : labor.art241 at 2019-10-01 says "The record shall be attested to by the president"

/-! ## 2. OCR slips that one copy confirms -/

cite slip1_art120 : labor.art120 at 1974-11-01 says "number of employees arc receiving such wages"
cite slip2_art120 : labor.art120 at 1974-11-01 says "in a given industry arc receiving wages"
cite slip3_art124a : labor.art124a at 1974-11-01 says "reasonably calculated lo give"
cite slip4_art139 : labor.art139 at 1974-11-01 says "activities which arc not hazardous"
cite slip5_art176 : labor.art176 at 1974-11-01 says "the Genera) Manager of the GSIS"
cite slip6_art187b : labor.art187b at 1974-11-01 says "authorized depository hanks approved"
cite slip7_art192 : labor.art192 at 1974-11-01 says "twelve thousand pesos (PI2,000)"
cite slip8_art203 : labor.art203 at 1974-11-01 says "weekly wage of die injured employee"
cite slip9_art208k : labor.art208k at 1974-11-01 says "the members of the SSS and GS1S;"
cite slip10_art209q : labor.art209q at 1974-11-01 says "where there arc no existing government"
cite slip11_art212 : labor.art212 at 1974-11-01 says "this definition arc considered rank and file"
cite slip12_art296 : labor.art296 at 1974-11-01 says "Department of Labor arc hereby abolished"
cite slip13_art299 : labor.art299 at 1974-11-01 says "processed in accord-ance with"
cite slip14_art52 : labor.art52 at 1974-11-01 says "one-half (Vi) of the value"
cite slip15_art167a : labor.art167a at 1974-11-01 says "but docs not include a parent of a stepparent"
cite slip16_art187b : labor.art187b at 1974-11-01 says "shall he accumulated in a fund"

/-! ## 2b. Art. 218 "die Secretary" -/

cite art218_die : labor.art218 at 1974-11-01 says "subject to the approval of die Secretary of Labor"

/-! ## 3. Art. 253 prints "exists" and "or" -/

cite art253_exists : labor.art253 at 2019-10-01 says "When there exists a collective bargaining agreement"
cite art253_or : labor.art253 at 2019-10-01 says "neither party shall terminate or modify such agreement"

/-! ## 4. Art. 82 quotation marks, corrected in the PD 850 edit -/

cite fix20_art82 : labor.art82 at 2019-10-01 says "\"Field personnel\" refers to non-agricultural employees"

/-! ## 5. EO 47 Art. 215: "there for two" -/

cite art215_there : labor.art215 at 1986-10-13 says "three for four (4) years, and there for two (2) years"

/-! ## 6. EO 111 Art. 244: "employers", corrected in the EO 111 edit -/

cite fix21_art244 : labor.art244 at 2019-10-01 says "to bargain collectively with their respective employers"

/-! ## 7. RA 9347 Art. 214: "eight divisions" -/

cite art214_eight : labor.art214 at 2019-10-01 says "the seventh and eight divisions in the cities of Cebu and Cagayan de Oro"

/-! ## 8. RA 6715 Arts. 265 and 277: "Department of Labor and Employment", corrected in the RA 6715 edit -/

cite fix22_art265 : labor.art265 at 2019-10-01 says "the Department of Labor and Employment shall conduct a referendum"
cite fix23_art277 : labor.art277 at 2019-10-01 says "The Department of Labor and Employment shall endeavor to enlighten"

end PhLaw.Findings.LaborTypos
