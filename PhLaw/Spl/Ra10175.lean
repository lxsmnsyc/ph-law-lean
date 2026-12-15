import PhLaw.Ra10175
import PhLaw.Spl.Model

/-!
# RA 10175: penalty clauses

Each clause below has a `cite` of the words that fix its penalty, on the date of the latest text
(2026-01-01). The cite `cNN_secS` belongs to the NNth clause, which is in Sec. S. A clause with a
`prison` of none prescribes only a fine, and one with a `fine` of none only imprisonment.
-/

namespace PhLaw.Spl.Ra10175
open PhLaw PhLaw.Penalty

cite c01_sec4 : ra10175.sec4 at 2026-01-01 says "if no damage has yet been caused, the penalty imposable shall be one (1) degree lower"
cite c02_sec4 : ra10175.sec4 at 2026-01-01 says "if no damage has yet been caused, the penalty imposable shall be one (1) degree lower"
cite c03_sec4 : ra10175.sec4 at 2026-01-01 says "the penalty to be imposed shall be (1) one degree higher than that provided for in Republic Act No. 9775"
cite c04_sec6 : ra10175.sec6 at 2026-01-01 says "the penalty to be imposed shall be one (1) degree higher than that provided for by the Revised Penal Code, as amended, and special laws, as the case may be"
cite c05_sec8 : ra10175.sec8 at 2026-01-01 says "shall be punished with imprisonment of prision mayor or a fine of at least Two hundred thousand pesos (PhP200,000.00) up to a maximum amount commensurate to the damage incurred or both"
cite c06_sec8 : ra10175.sec8 at 2026-01-01 says "shall be punished with imprisonment of prision mayor or a fine of not more than Five hundred thousand pesos (PhP500,000.00) or both"
cite c07_sec8 : ra10175.sec8 at 2026-01-01 says "the penalty of reclusion temporal or a fine of at least Five hundred thousand pesos (PhP500,000.00) up to maximum amount commensurate to the damage incurred or both, shall be imposed"
cite c08_sec8 : ra10175.sec8 at 2026-01-01 says "shall be punished with imprisonment of prision mayor or a fine of at least Two hundred thousand pesos (PhP200,000.00) but not exceeding One million pesos (PhP1,000,000.00) or both"
cite c09_sec8 : ra10175.sec8 at 2026-01-01 says "Provided, That the penalty to be imposed shall be one (1) degree higher than that provided for in Republic Act No. 9775, if committed through a computer system"
cite c10_sec8 : ra10175.sec8 at 2026-01-01 says "shall be punished with imprisonment of arresto mayor or a fine of at least Fifty thousand pesos (PhP50,000.00) but not exceeding Two hundred fifty thousand pesos (PhP250,000.00) or both"
cite c11_sec8 : ra10175.sec8 at 2026-01-01 says "shall be punished with imprisonment one (1) degree lower than that of the prescribed penalty for the offense or a fine of at least One hundred thousand pesos (PhP100,000.00) but not exceeding Five hundred thousand pesos (PhP500,000.00) or both"
cite c12_sec9 : ra10175.sec9 at 2026-01-01 says "the juridical person shall be held liable for a fine equivalent to at least double the fines imposable in Section 7 up to a maximum of Ten million pesos (PhP10,000,000.00)"
cite c13_sec9 : ra10175.sec9 at 2026-01-01 says "the juridical person shall be held liable for a fine equivalent to at least double the fines imposable in Section 7 up to a maximum of Five million pesos (PhP5,000,000.00)"
cite c14_sec20 : ra10175.sec20 at 2026-01-01 says "imprisonment of prision correctional in its maximum period or a fine of One hundred thousand pesos (Php100,000.00) or both"

/-- The penalty clauses of RA 10175, as the text stands today. -/
def clauses : List Clause := [
  clause "ra10175" "4" "Computer-related fraud (Sec. 4(b)(2)): no damage yet caused"
    (some (.shift (-1)))
    (none) .and,
  clause "ra10175" "4" "Computer-related identity theft (Sec. 4(b)(3)): no damage yet caused"
    (some (.shift (-1)))
    (none) .and,
  clause "ra10175" "4" "Child pornography (Sec. 4(c)(2)), committed through a computer system"
    (some (.shift (1)))
    (none) .and,
  clause "ra10175" "6" "Any crime of the Revised Penal Code or a special law, committed through information and communications technologies"
    (some (.shift (1)))
    (none) .and,
  clause "ra10175" "8" "Offenses of Sec. 4(a) and 4(b)"
    (some (.rpc (.div .prisionMayor)))
    (some (.atLeast 200000)) .andOr,
  clause "ra10175" "8" "Misuse of devices (Sec. 4(a)(5))"
    (some (.rpc (.div .prisionMayor)))
    (some (.pesos 0 500000)) .andOr,
  clause "ra10175" "8" "Offenses of Sec. 4(a) committed against critical infrastructure"
    (some (.rpc (.div .reclusionTemporal)))
    (some (.atLeast 500000)) .andOr,
  clause "ra10175" "8" "Cybersex (Sec. 4(c)(1)), which RA 11930 repealed"
    (some (.rpc (.div .prisionMayor)))
    (some (.pesos 200000 1000000)) .andOr,
  clause "ra10175" "8" "Child pornography (Sec. 4(c)(2)), committed through a computer system"
    (some (.shift (1)))
    (none) .and,
  clause "ra10175" "8" "Unsolicited commercial communications (Sec. 4(c)(3))"
    (some (.rpc (.div .arrestoMayor)))
    (some (.pesos 50000 250000)) .andOr,
  clause "ra10175" "8" "Aiding, abetting or attempting a cybercrime (Sec. 5)"
    (some (.shift (-1)))
    (some (.pesos 100000 500000)) .andOr,
  clause "ra10175" "9" "Juridical person liable for an act of a person in a leading position"
    (none)
    (some (.pesos 0 10000000)) .and,
  clause "ra10175" "9" "Juridical person liable for lack of supervision or control"
    (none)
    (some (.pesos 0 5000000)) .and,
  clause "ra10175" "20" "Noncompliance with an order of law enforcement authorities"
    (some (.rpc (.divPeriods .prisionCorreccional .maximum .maximum)))
    (some (.pesos 100000 100000)) .andOr]

end PhLaw.Spl.Ra10175
