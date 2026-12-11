import PhLaw.Rpc

/-!
# Reading findings, Book One (Arts. 1 to 113)

Each finding quotes the text in force on 2026-01-01 with a dated `cite`. A `cite`
proves the quote is present, nothing more. The reading each finding relies on is
named in its statement in `data/findings/reading-book1.json`.

`art80_repealed` proves a repeal (no text on that date), so the Art. 80 finding is
marked Lean. The other findings are marked Read.
-/

namespace PhLaw.Findings.ReadingBook1
open PhLaw

/-! ## fine-40000-light-or-correctional -/

cite fine_40000_light_or_correctional_1 : rpc.art9 at 2026-01-01 says "a fine not exceeding Forty thousand pesos (₱40,000)"
cite fine_40000_light_or_correctional_2 : rpc.art9 at 2026-01-01 says "Less grave felonies are those which the law punishes with penalties which in their maximum period are correctional"
cite fine_40000_light_or_correctional_3 : rpc.art26 at 2026-01-01 says "a correctional penalty, if it does not exceed One million two hundred thousand pesos (₱1,200,000) but is not less than Forty thousand pesos (₱40,000)"
cite fine_40000_light_or_correctional_4 : rpc.art26 at 2026-01-01 says "a light penalty, if it be less than Forty thousand pesos (₱40,000)"

/-! ## art80-repealed-still-cited -/

cite art80_repealed_still_cited_1 : rpc.art12 at 2026-01-01 says "in accordance with the provisions of article 80 of this Code"
cite art80_repealed_still_cited_2 : rpc.art13 at 2026-01-01 says "in accordance with the provisions of article 80"
cite art80_repealed_still_cited_3 : rpc.art24 at 2026-01-01 says "The commitment of a minor to any of the institutions mentioned in article 80"
cite art80_repealed_still_cited_4 : rpc.art68 at 2026-01-01 says "the paragraph next to the last of article 80 of this Code"
cite art80_repealed : rpc.art80 at 2026-01-01 is repealed
cite art80_before_repeal : rpc.art80 at 1977-08-14 says "under sixteen years of age at the date of the commission of a grave or less grave felony"

/-! ## habitual-criminal-not-defined -/

cite habitual_criminal_not_defined_1 : rpc.art22 at 2026-01-01 says "who is not a habitual criminal, as this term is defined in rule 5 of article 62 of this Code"
cite habitual_criminal_not_defined_2 : rpc.art62 at 2026-01-01 says "a person shall be deemed to be a habitual delinquent"

/-! ## art29-this-act -/

cite art29_this_act_1 : rpc.art29 at 2026-01-01 says "recidivists, habitual delinquents, escapees and persons charged with heinous crimes are excluded from the coverage of this Act"
cite art29_this_act_2 : rpc.art1 at 2026-01-01 says "This Code shall take effect"
cite art29_this_act_3 : rpc.art10 at 2026-01-01 says "This Code shall be supplementary to such laws"

/-! ## art58-or-for-of -/

cite art58_or_for_of_1 : rpc.art58 at 2026-01-01 says "shall suffer the additional penalty or absolute perpetual disqualification"

/-! ## disqualification-word-order -/

cite disqualification_word_order_1 : rpc.art25 at 2026-01-01 says "Perpetual or temporary absolute disqualification"
cite disqualification_word_order_2 : rpc.art58 at 2026-01-01 says "and that of absolute temporary disqualification"
cite disqualification_word_order_3 : rpc.art76 at 2026-01-01 says "Prision mayor, absolute disqualification and special temporary disqualification."

/-! ## art3-means-of-fault -/

cite art3_means_of_fault_1 : rpc.art3 at 2026-01-01 says "but also means of fault"

/-! ## art14-wrong-capital -/

cite art14_wrong_capital_1 : rpc.art14 at 2026-01-01 says "That the Wrong done in the commission of the crime"

/-! ## art19-whenever-capital -/

cite art19_whenever_capital_1 : rpc.art19 at 2026-01-01 says "or Whenever the author of the crime"

/-! ## art29-lestierro -/

cite art29_lestierro_1 : rpc.art29 at 2026-01-01 says "the maximum penalty to which the accused may be sentenced is lestierro"

/-! ## art39-fight-felony -/

cite art39_fight_felony_1 : rpc.art39 at 2026-01-01 says "if for a fight felony"

/-! ## art70-correctional-spelling -/

cite art70_correctional_spelling_1 : rpc.art70 at 2026-01-01 says "Prision correctional,"
cite art70_correctional_spelling_2 : rpc.art25 at 2026-01-01 says "Prision correccional,"
cite art70_correctional_spelling_3 : rpc.art71 at 2026-01-01 says "5. Prision correccional,"

/-! ## art84-may-authorized -/

cite art84_may_authorized_1 : rpc.art84 at 2026-01-01 says "such persons as the Director of Prisons may authorized"

/-! ## art88a-in-the-discretion -/

cite art88a_in_the_discretion_1 : rpc.art88a at 2026-01-01 says "The court in the discretion may"

end PhLaw.Findings.ReadingBook1
