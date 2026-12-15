import PhLaw.Ra9262
import PhLaw.Spl.Model

/-!
# RA 9262: penalty clauses

Each clause below has a `cite` of the words that fix its penalty, on the date of the latest text
(2026-01-01). The cite `cNN_secS` belongs to the NNth clause, which is in Sec. S. A clause with a
`prison` of none prescribes only a fine, and one with a `fine` of none only imprisonment.
-/

namespace PhLaw.Spl.Ra9262
open PhLaw PhLaw.Penalty

cite c01_sec6 : ra9262.sec6 at 2026-01-01 says "those constituting serious physical injuries shall have the penalty of prison mayor"
cite c02_sec6 : ra9262.sec6 at 2026-01-01 says "those constituting less serious physical injuries shall be punished by prision correccional"
cite c03_sec6 : ra9262.sec6 at 2026-01-01 says "those constituting slight physical injuries shall be punished by arresto mayor"
cite c04_sec6 : ra9262.sec6 at 2026-01-01 says "shall be punished by imprisonment of two degrees lower than the prescribed penalty for the consummated crime"
cite c05_sec6 : ra9262.sec6 at 2026-01-01 says "(b) Acts falling under Section 5(c) and 5(d) shall be punished by arresto mayor"
cite c06_sec6 : ra9262.sec6 at 2026-01-01 says "(c) Acts falling under Section 5(e) shall be punished by prision correccional"
cite c07_sec6 : ra9262.sec6 at 2026-01-01 says "(d) Acts falling under Section 5(f) shall be punished by arresto mayor"
cite c08_sec6 : ra9262.sec6 at 2026-01-01 says "(e) Acts falling under Section 5(g) shall be punished by prision mayor"
cite c09_sec6 : ra9262.sec6 at 2026-01-01 says "(f) Acts falling under Section 5(h) and Section 5(i) shall be punished by prision mayor"
cite c10_sec12 : ra9262.sec12 at 2026-01-01 says "a violation thereof shall be punishable with a fine ranging from Five Thousand Pesos (P5,000.00) to Fifty Thousand Pesos (P50,000.00) and/or imprisonment of six (6) months"
cite c11_sec21 : ra9262.sec21 at 2026-01-01 says "Violation of a BPO shall be punishable by imprisonment of thirty (30) days"
cite c12_sec30 : ra9262.sec30 at 2026-01-01 says "shall be liable for a fine not exceeding Ten Thousand Pesos (P10,000.00)"
cite c13_sec44 : ra9262.sec44 at 2026-01-01 says "shall suffer the penalty of one (1) year imprisonment and a fine of not more than Five Hundred Thousand pesos (P500,000.00)"

-- The fine of Sec. 6, last paragraph, which goes with the imprisonment of clauses c01 to c09.
cite fine_sec6 : ra9262.sec6 at 2026-01-01 says "In addition to imprisonment, the perpetrator shall (a) pay a fine in the amount of not less than One hundred thousand pesos (P100,000.00) but not more than three hundred thousand pesos (300,000.00)"

/-- The penalty clauses of RA 9262, as the text stands today. -/
def clauses : List Clause := [
  clause "ra9262" "6" "Violence under Sec. 5(a) resulting in serious physical injuries"
    (some (.rpc (.div .prisionMayor)))
    (some (.pesos 100000 300000)) .and,
  clause "ra9262" "6" "Violence under Sec. 5(a) resulting in less serious physical injuries"
    (some (.rpc (.div .prisionCorreccional)))
    (some (.pesos 100000 300000)) .and,
  clause "ra9262" "6" "Violence under Sec. 5(a) resulting in slight physical injuries"
    (some (.rpc (.div .arrestoMayor)))
    (some (.pesos 100000 300000)) .and,
  clause "ra9262" "6" "Attempt under Sec. 5(b)"
    (some (.shift (-2)))
    (some (.pesos 100000 300000)) .and,
  clause "ra9262" "6" "Acts under Sec. 5(c) and 5(d)"
    (some (.rpc (.div .arrestoMayor)))
    (some (.pesos 100000 300000)) .and,
  clause "ra9262" "6" "Acts under Sec. 5(e)"
    (some (.rpc (.div .prisionCorreccional)))
    (some (.pesos 100000 300000)) .and,
  clause "ra9262" "6" "Acts under Sec. 5(f)"
    (some (.rpc (.div .arrestoMayor)))
    (some (.pesos 100000 300000)) .and,
  clause "ra9262" "6" "Acts under Sec. 5(g)"
    (some (.rpc (.div .prisionMayor)))
    (some (.pesos 100000 300000)) .and,
  clause "ra9262" "6" "Acts under Sec. 5(h) and 5(i)"
    (some (.rpc (.div .prisionMayor)))
    (some (.pesos 100000 300000)) .and,
  clause "ra9262" "12" "Violation of a temporary or permanent protection order"
    (some (.years (days 0 6 0) (days 0 6 0)))
    (some (.pesos 5000 50000)) .andOr,
  clause "ra9262" "21" "Violation of a barangay protection order"
    (some (.years (days 0 0 30) (days 0 0 30)))
    (none) .and,
  clause "ra9262" "30" "Barangay official or law enforcer who fails to report the incident"
    (none)
    (some (.pesos 0 10000)) .and,
  clause "ra9262" "44" "Publishing identifying information of a victim"
    (some (.years (days 1 0 0) (days 1 0 0)))
    (some (.pesos 0 500000)) .and]

end PhLaw.Spl.Ra9262
