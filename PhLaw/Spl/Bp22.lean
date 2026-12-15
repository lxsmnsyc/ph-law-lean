import PhLaw.Bp22
import PhLaw.Spl.Model

/-!
# BP 22: penalty clauses

Each clause below has a `cite` of the words that fix its penalty, on the date of the latest text
(2026-01-01). The cite `cNN_secS` belongs to the NNth clause, which is in Sec. S. A clause with a
`prison` of none prescribes only a fine, and one with a `fine` of none only imprisonment.
-/

namespace PhLaw.Spl.Bp22
open PhLaw PhLaw.Penalty

cite c01_sec1 : bp22.sec1 at 2026-01-01 says "shall be punished by imprisonment of not less than thirty days but not more than one (1) year or by a fine of not less than but not more than double the amount of the check which fine shall in no case exceed Two Hundred Thousand Pesos, or both such fine and imprisonment at the discretion of the court"
cite c02_sec1 : bp22.sec1 at 2026-01-01 says "The same penalty shall be imposed upon any person who, having sufficient funds"

/-- The penalty clauses of BP 22, as the text stands today. -/
def clauses : List Clause := [
  clause "bp22" "1" "Issuing a check with insufficient funds"
    (some (.years (days 0 0 30) (days 1 0 0)))
    (some (.multipleCap 0 2 200000)) .andOr,
  clause "bp22" "1" "Failing to keep sufficient funds for a check presented within 90 days"
    (some (.years (days 0 0 30) (days 1 0 0)))
    (some (.multipleCap 0 2 200000)) .andOr]

end PhLaw.Spl.Bp22
