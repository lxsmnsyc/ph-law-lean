import PhLaw.Ra3019
import PhLaw.Spl.Model

/-!
# RA 3019: penalty clauses

Each clause below has a `cite` of the words that fix its penalty, on the date of the latest text
(2026-01-01). The cite `cNN_secS` belongs to the NNth clause, which is in Sec. S. A clause with a
`prison` of none prescribes only a fine, and one with a `fine` of none only imprisonment.
-/

namespace PhLaw.Spl.Ra3019
open PhLaw PhLaw.Penalty

cite c01_sec9 : ra3019.sec9 at 2026-01-01 says "shall be punished with imprisonment for not less than six years and one month nor more than fifteen years, perpetual disqualification from public office"
cite c02_sec9 : ra3019.sec9 at 2026-01-01 says "shall be punished by a fine of not less than one thousand pesos nor more than five thousand pesos, or by imprisonment not exceeding one year and six months, or by both such fine and imprisonment, at the discretion of the Court"

/-- The penalty clauses of RA 3019, as the text stands today. -/
def clauses : List Clause := [
  clause "ra3019" "9" "Corrupt practice of Secs. 3, 4, 5 or 6 (9(a))"
    (some (.years (days 6 1 0) (days 15 0 0)))
    (none) .and,
  clause "ra3019" "9" "Failure to file a statement of assets under Sec. 7 (9(b))"
    (some (.years (days 0 0 0) (days 1 6 0)))
    (some (.pesos 1000 5000)) .andOr]

end PhLaw.Spl.Ra3019
