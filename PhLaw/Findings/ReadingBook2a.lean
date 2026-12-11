import PhLaw.Rpc.Book1.Title03
import PhLaw.Rpc.Book2.Title01
import PhLaw.Rpc.Book2.Title02
import PhLaw.Rpc.Book2.Title03
import PhLaw.Rpc.Book2.Title04
import PhLaw.Rpc.Book2.Title05
import PhLaw.Rpc.Book2.Title06
import PhLaw.Rpc.Book2.Title07

/-!
# Reading findings, Book Two, Arts. 114 to 245

Every article of Book Two from Art. 114 to Art. 245 was read as in force on
2026-01-01. Each finding below quotes the text with a dated `cite`, so a changed
text breaks the build. A cite at an earlier date shows what the text said before
the amending law named in the finding. A theorem is added where a finding claims
more than the presence of a quote, such as the absence of a phrase from an article
or two spellings in one article.

Left out on purpose: the death penalty, ages and obsolete names (`fossils`). No
case law is used.

Reading choices are named in each finding's statement in `data/findings/reading-book2a.json`.
-/

namespace PhLaw.Findings.ReadingBook2a
open PhLaw

/-! ## "correctional" for "correccional" (Arts. 128, 145, 177, 195) -/

cite correctional_128 : rpc.art128 at 2026-01-01 says "the penalty shall be prision correctional in its medium and maximum periods"
cite correctional_145 : rpc.art145 at 2026-01-01 says "the penalty of prision correctional shall be imposed upon any public officer or employee"
cite correctional_177 : rpc.art177 at 2026-01-01 says "shall suffer the penalty of prision correctional in its minimum and medium periods"
cite correctional_195b : rpc.art195 at 2026-01-01 says "(b) The penalty of prision correctional in its maximum degree"
cite correctional_195c : rpc.art195 at 2026-01-01 says "(c) The penalty of prision correctional in its medium degree"
cite correccional_25 : rpc.art25 at 2026-01-01 says "Prision correccional,"
theorem art128_both_spellings :
    (rpc.art128 ⊨[2026-01-01] "prision correccional") ∧ (rpc.art128 ⊨[2026-01-01] "prision correctional") := by decide +kernel

/-! ## "degree" for "period" (Art. 195 (b), (c)) -/

cite degree_195b : rpc.art195 at 2026-01-01 says "in its maximum degree shall be imposed upon the maintainer, conductor, or banker"
cite degree_195c : rpc.art195 at 2026-01-01 says "in its medium degree shall be imposed upon any person who shall, knowingly and without lawful purpose"
cite period_195a : rpc.art195 at 2026-01-01 says "the culprit shall be punished by the penalty provided for in this article in its maximum period"
cite periods_76 : rpc.art76 at 2026-01-01 says "forming three periods, the minimum, the medium, and the maximum"

/-! ## "That is" for "that if" (Art. 183) -/

cite provided_that_is_183 : rpc.art183 at 2026-01-01 says "Provided, That is the person responsible for the commission of this felony is a public officer or employee"

/-! ## "merit of service" (Art. 174) -/

cite merit_of_service_174 : rpc.art174 at 2026-01-01 says "shall issue a false certificate of merit of service, good conduct or similar circumstances"
cite merit_or_service_174_2015 : rpc.art174 at 2015-08-08 says "shall issue a false certificate of merit or service, good conduct or similar circumstances"

/-! ## Capital "Which" (Art. 179) -/

cite capital_which_179 : rpc.art179 at 2026-01-01 says "to a class of persons of Which he is not a member"

/-! ## "prescribed" for "proscribed" (Art. 201) -/

cite prescribed_201 : rpc.art201 at 2026-01-01 says "which are prescribed by virtue hereof, shall include those which"

/-! ## Missing words (Art. 223) -/

cite missing_words_223 : rpc.art223 at 2026-01-01 says "shall consent to the escape of a prisoner custody or charge"

/-! ## Spelling of coup d'etat (Arts. 134-A, 135, 136) -/

cite coup_134a : rpc.art134A at 2026-01-01 says "The crime of coup D′ÉTAT is a swift attack"
cite coup_135 : rpc.art135 at 2026-01-01 says "undertake a coup D′ÉTAT shall suffer the penalty of reclusion perpetua"
cite coup_136 : rpc.art136 at 2026-01-01 says "The conspiracy and proposal to commit coup d’etat shall be punished"
cite coup_136_2015 : rpc.art136 at 2015-08-08 says "The conspiracy and proposal to commit coup D′ÉTAT shall be punished"

/-! ## "or;" (Art. 123) -/

cite or_semicolon_123 : rpc.art123 at 2026-01-01 says "Whenever the pirates have abandoned their victims without means of saving themselves or;"
cite semicolon_or_123_1993 : rpc.art123 at 1993-12-30 says "Whenever the pirates have abandoned their victims without means of saving themselves; or"

/-! ## Two verbs (Art. 217) -/

cite double_verb_217 : rpc.art217 at 2026-01-01 says "or shall take or misappropriate or shall consent, through abandonment or negligence, shall permit any other person to take such public funds or property"
cite double_verb_217_2015 : rpc.art217 at 2015-08-08 says "or shall take or misappropriate shall consent, or through abandonment or negligence, shall permit any other person to take such public funds or property"

/-! ## Missing "Upon" (Art. 245 (2)) -/

cite art245_upon_1 : rpc.art245 at 2026-01-01 says "1. Upon any public officer who shall solicit or make immoral or indecent advances to a woman interested in matters pending before such officer"
cite art245_any_warden_2 : rpc.art245 at 2026-01-01 says "2. Any warden or other public officer directly charged with the care and custody of prisoners"

/-! ## "special temporary disqualification" (Arts. 76, 210, 237) -/

cite temporary_special_25 : rpc.art25 at 2026-01-01 says "Perpetual or temporary special disqualification"
cite absolute_25 : rpc.art25 at 2026-01-01 says "Perpetual or temporary absolute disqualification"
cite temporary_special_205 : rpc.art205 at 2026-01-01 says "shall be punished by arresto mayor and temporary special disqualification"
cite special_temporary_76 : rpc.art76 at 2026-01-01 says "Prision mayor, absolute disqualification and special temporary disqualification"
cite special_temporary_210 : rpc.art210 at 2026-01-01 says "the culprit shall suffer the penalty of special temporary disqualification"
cite special_temporary_237 : rpc.art237 at 2026-01-01 says "special temporary disqualification in its minimum period"
/-- The scale of penalties in Art. 25 never says "special temporary disqualification". -/
theorem art25_no_special_temporary :
    ¬ rpc.art25 ⊨[2026-01-01] "special temporary disqualification" := by decide +kernel

/-! ## "perpetual disqualification" (Art. 226) -/

cite perpetual_226 : rpc.art226 at 2026-01-01 says "temporary special disqualification in its maximum period to perpetual disqualification shall be imposed"
cite perpetual_special_226_2015 : rpc.art226 at 2015-08-08 says "temporary special disqualification in its maximum period to perpetual special disqualification shall be imposed"
cite perpetual_special_214 : rpc.art214 at 2026-01-01 says "temporary special disqualification in its maximum period to perpetual special disqualification shall be imposed"
/-- Art. 25 never says "perpetual disqualification" without "absolute" or "special". -/
theorem art25_no_perpetual_disqualification :
    ¬ rpc.art25 ⊨[2026-01-01] "perpetual disqualification" := by decide +kernel

/-! ## "habitual criminal" (Art. 160) -/

cite habitual_criminal_160 : rpc.art160 at 2026-01-01 says "who is not a habitual criminal"
cite rule5_160 : rpc.art160 at 2026-01-01 says "Besides the provisions of rule 5 of article 62"
cite rule5_62 : rpc.art62 at 2026-01-01 says "5. Habitual delinquency shall have the following effects"
cite habitual_delinquent_62 : rpc.art62 at 2026-01-01 says "a person shall be deemed to be a habitual delinquent"
/-- Art. 62, the article Art. 160 sends the reader to, never says "habitual criminal". -/
theorem art62_no_habitual_criminal :
    ¬ rpc.art62 ⊨[2026-01-01] "habitual criminal" := by decide +kernel

end PhLaw.Findings.ReadingBook2a
