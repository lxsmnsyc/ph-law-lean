import PhLaw.Pd1612
import PhLaw.Spl.Model

/-!
# PD 1612: penalty clauses

Each clause below has a `cite` of the words that fix its penalty, on the date of the latest text
(2026-01-01). The cite `cNN_secS` belongs to the NNth clause, which is in Sec. S. A clause with a
`prison` of none prescribes only a fine, and one with a `fine` of none only imprisonment.
-/

namespace PhLaw.Spl.Pd1612
open PhLaw PhLaw.Penalty

cite c01_sec3 : pd1612.sec3 at 2026-01-01 says "a) The penalty of prision mayor, if the value of the property involved is more than 12,000 pesos but not exceeding 22,000 pesos"
cite c02_sec3 : pd1612.sec3 at 2026-01-01 says "if the value of such property exceeds the latter sum, the penalty provided in this paragraph shall be imposed in its maximum period, adding one year for each additional 10,000 pesos; but the total penalty which may be imposed shall not exceed twenty years"
cite c03_sec3 : pd1612.sec3 at 2026-01-01 says "b) The penalty of prision correccional in its medium and maximum periods, if the value of the property robbed or stolen is more than 6,000 pesos but not exceeding 12,000 pesos"
cite c04_sec3 : pd1612.sec3 at 2026-01-01 says "c) The penalty of prision correccional in its minimum and medium periods, if the value of the property involved is more than 200 pesos but not exceeding 6,000 pesos"
cite c05_sec3 : pd1612.sec3 at 2026-01-01 says "d) The penalty of arresto mayor in its medium period to prision correccional in its minimum period, if the value of the property involved is over 50 pesos but not exceeding 200 pesos"
cite c06_sec3 : pd1612.sec3 at 2026-01-01 says "e) The penalty of arresto mayor in its medium period if such value is over five (5) pesos but not exceeding 50 pesos"
cite c07_sec3 : pd1612.sec3 at 2026-01-01 says "f) The penalty of arresto mayor in its minimum period if such value does not exceed 5 pesos"

/-- The penalty clauses of PD 1612, as the text stands today. -/
def clauses : List Clause := [
  clause "pd1612" "3" "Fencing, 3(a): value more than 12,000 but not more than 22,000 pesos"
    (some (.rpc (.div .prisionMayor)))
    (none) .and (some (12000, some 22000)),
  clause "pd1612" "3" "Fencing, 3(a): value over 22,000 pesos, maximum period plus one year for each additional 10,000 pesos, up to 20 years"
    (some (.rpc (.divPeriods .prisionMayor .maximum .maximum)))
    (none) .and (some (22000, none)),
  clause "pd1612" "3" "Fencing, 3(b): value more than 6,000 but not more than 12,000 pesos"
    (some (.rpc (.divPeriods .prisionCorreccional .medium .maximum)))
    (none) .and (some (6000, some 12000)),
  clause "pd1612" "3" "Fencing, 3(c): value more than 200 but not more than 6,000 pesos"
    (some (.rpc (.divPeriods .prisionCorreccional .minimum .medium)))
    (none) .and (some (200, some 6000)),
  clause "pd1612" "3" "Fencing, 3(d): value over 50 but not more than 200 pesos"
    (some (.rpc (Penalty.spanning (.prisionCorreccional, .minimum) (.arrestoMayor, .medium))))
    (none) .and (some (50, some 200)),
  clause "pd1612" "3" "Fencing, 3(e): value over 5 but not more than 50 pesos"
    (some (.rpc (.divPeriods .arrestoMayor .medium .medium)))
    (none) .and (some (5, some 50)),
  clause "pd1612" "3" "Fencing, 3(f): value not more than 5 pesos"
    (some (.rpc (.divPeriods .arrestoMayor .minimum .minimum)))
    (none) .and (some (0, some 5))]

end PhLaw.Spl.Pd1612
