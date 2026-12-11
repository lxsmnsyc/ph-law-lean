import PhLaw.Rpc.Book1.Title03

/-!
# Article text behind the penalty model

Each `cite` quotes the text of the Revised Penal Code in force on 2026-01-01 (the latest
version, 2022-08-23). The tables in `PhLaw/Penalty/Basic.lean` and the rules in
`PhLaw/Penalty/Degree.lean` follow these words.
-/

namespace PhLaw.Penalty.Cites
open PhLaw

cite art25_reclusion_perpetua : rpc.art25 at 2026-01-01 says "Reclusion perpetua,"
cite art25_reclusion_temporal : rpc.art25 at 2026-01-01 says "Reclusion temporal,"
cite art25_prision_mayor : rpc.art25 at 2026-01-01 says "Prision mayor."
cite art25_prision_correccional : rpc.art25 at 2026-01-01 says "Prision correccional,"
cite art25_arresto_mayor : rpc.art25 at 2026-01-01 says "Arresto mayor,"
cite art25_destierro : rpc.art25 at 2026-01-01 says "Destierro."
cite art25_arresto_menor : rpc.art25 at 2026-01-01 says "Arresto menor,"
cite art25_public_censure : rpc.art25 at 2026-01-01 says "Public censure."
cite art25_fine : rpc.art25 at 2026-01-01 says "Fine, and"
cite art27_reclusion_perpetua : rpc.art27 at 2026-01-01 says "The penalty of reclusion perpetua shall be from twenty years and one day to forty years."
cite art27_reclusion_temporal : rpc.art27 at 2026-01-01 says "The penalty of reclusion temporal shall be from twelve years and one day to twenty years."
cite art27_prision_mayor : rpc.art27 at 2026-01-01 says "shall be from six years and one day to twelve years"
cite art27_prision_correccional : rpc.art27 at 2026-01-01 says "shall be from six months and one day to six years"
cite art27_arresto_mayor : rpc.art27 at 2026-01-01 says "shall be from one month and one day to six months"
cite art27_arresto_menor : rpc.art27 at 2026-01-01 says "shall be from one day to thirty days"
cite art61_single_indivisible : rpc.art61 at 2026-01-01 says "the penalty next lower in degree shall be that immediately following that indivisible penalty in the respective graduated scale prescribed in article seventy-one of this Code"
cite art61_rule4_periods : rpc.art61 at 2026-01-01 says "the penalty next lower in degree shall be composed of the period immediately following the minimum prescribed"
cite art63_single : rpc.art63 at 2026-01-01 says "it shall be applied by the courts regardless of any mitigating or aggravating circumstances"
cite art63_one_aggravating : rpc.art63 at 2026-01-01 says "When in the commission of the deed there is present only one aggravating circumstance, the greater penalty shall be applied."
cite art63_neither : rpc.art63 at 2026-01-01 says "When there are neither mitigating nor aggravating circumstances in the commission of the deed, the lesser penalty shall be applied."
cite art64_medium : rpc.art64 at 2026-01-01 says "they shall impose the penalty prescribed by law in its medium period"
cite art64_minimum : rpc.art64 at 2026-01-01 says "they shall impose the penalty in its minimum period"
cite art64_maximum : rpc.art64 at 2026-01-01 says "they shall impose the penalty in its maximum period"
cite art64_offset : rpc.art64 at 2026-01-01 says "the court shall reasonably offset those of one class against the other according to their relative weight"
cite art64_next_lower : rpc.art64 at 2026-01-01 says "the court shall impose the penalty next lower to that prescribed by law"
cite art64_not_greater : rpc.art64 at 2026-01-01 says "the courts shall not impose a greater penalty than that prescribed by law, in its maximum period"
cite art70_threefold : rpc.art70 at 2026-01-01 says "the maximum duration of the convict's sentence shall not be more than threefold the length of time corresponding to the most severe of the penalties imposed upon him"
cite art70_forty : rpc.art70 at 2026-01-01 says "Such maximum period shall in no case exceed forty years."
cite art70_perpetual_thirty : rpc.art70 at 2026-01-01 says "the duration of perpetual penalties (pena perpetua) shall be computed at thirty years"
cite art70_scale : rpc.art70 at 2026-01-01 says "Death,\nReclusion perpetua,\nReclusion temporal,\nPrision mayor,\nPrision correctional,\nArresto mayor,\nArresto menor,\nDestierro,\nPerpetual absolute disqualification,\nTemporary absolute disqualification,\nSuspension from public office, the right to vote and be voted for, the right to follow profession or calling, and\nPublic censure."
cite art71_scale1 : rpc.art71 at 2026-01-01 says "SCALE NO. 1\n1. Death,\n2. Reclusion perpetua,\n3. Reclusion temporal,\n4. Prision mayor,\n5. Prision correccional,\n6. Arresto mayor,\n7. Destierro,\n8. Arresto menor,\n9. Public censure,\n10. Fine."
cite art71_scale2 : rpc.art71 at 2026-01-01 says "SCALE NO. 2\n1. Perpetual absolute disqualification,\n2. Temporary absolute disqualification,\n3. Suspension from public office, the right to vote and be voted for, and the right to follow a profession or calling,\n4. Public censure,\n5. Fine."
cite art76_reclusion_temporal : rpc.art76 at 2026-01-01 says "Reclusion temporal | From 12 years and 1 day to 20 years. | From 12 years and 1 day to 14 years and 8 months. | From 14 years, 8 months and 1 day to 17 years and 4 months | From 17 years, 4 months and 1 day to 20 years."
cite art76_prision_mayor : rpc.art76 at 2026-01-01 says "Prision mayor, absolute disqualification and special temporary disqualification. | From 6 years and 1 day to 12 years. | From 6 years and 1 day to 8 years. | From 8 years and 1 day to 10 years. | From 10 years and 1 day to 12 years."
cite art76_prision_correccional : rpc.art76 at 2026-01-01 says "Prision correccional, suspension and destierro | From 6 months and 1 day to 6 years. | From 6 months and 1 day to 2 years and 4 months. | From 2 years, 4 months and 1 day to 4 years and 2 months. | From 4 years, 2 months and 1 day to 6 years."
cite art76_arresto_mayor : rpc.art76 at 2026-01-01 says "Arresto mayor | From 1 month and 1 day to 6 months. | From 1 to 2 months. | From 2 months and 1 day to 4 months. | From 4 months and 1 day to 6 months."
cite art76_arresto_menor : rpc.art76 at 2026-01-01 says "Arresto menor | From 1 to 30 days. | From 1 to 10 days. | From 11 to 20 days. | From 21 to 30 days."
cite art76_arresto_mayor_minimum : rpc.art76 at 2026-01-01 says "From 1 to 2 months."

end PhLaw.Penalty.Cites
