import PhLaw.Statutes.Act4103
import PhLaw.Statutes.Ra9344
import PhLaw.Statutes.Ra9346

/-! Quotes that prove `cite` works on each outside law. Each fails to compile if the quote is absent. -/

namespace PhLaw.Statutes
open PhLaw

cite ra9346_no_death : ra9346.sec1 says "The imposition of the penalty of death is hereby prohibited"
cite ra9346_life_imprisonment : ra9346.sec2 says "the penalty of life imprisonment"
cite ra9346_no_parole : ra9346.sec3 says "shall not be eligible for parole"

cite ra9344_age_fifteen : ra9344.sec6 says "fifteen (15) years of age or under"
cite ra9344_discernment : ra9344.sec6 says "unless he/she has acted with discernment"
cite ra9344_ijisc : ra9344.sec20A says "shall be deemed a neglected child"

cite act4103_rebellion : act4103.sec2 says "misprision of treason, rebellion, sedition or espionage"
cite act4103_board : act4103.sec3 says "Board of Pardons and Parole"
cite act4103_minimum : act4103.sec1 says "indeterminate sentence the maximum term of which"

end PhLaw.Statutes
