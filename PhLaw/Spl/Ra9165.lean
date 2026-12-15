import PhLaw.Ra9165
import PhLaw.Spl.Model

/-!
# RA 9165: penalty clauses

Each clause below has a `cite` of the words that fix its penalty, on the date of the latest text
(2026-01-01). The cite `cNN_secS` belongs to the NNth clause, which is in Sec. S. A clause with a
`prison` of none prescribes only a fine, and one with a `fine` of none only imprisonment.
-/

namespace PhLaw.Spl.Ra9165
open PhLaw PhLaw.Penalty

cite c01_sec4 : ra9165.sec4 at 2026-01-01 says "The penalty of life imprisonment to death and a fine ranging from Five hundred thousand pesos (P500,000.00) to Ten million pesos (P10,000,000.00) shall be imposed upon any person, who, unless authorized by law, shall import or bring"
cite c02_sec4 : ra9165.sec4 at 2026-01-01 says "The penalty of imprisonment ranging from twelve (12) years and one (1) day to twenty (20) years and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person, who, unless authorized by law, shall import any controlled precursor"
cite c03_sec4 : ra9165.sec4 at 2026-01-01 says "The penalty of twelve (12) years and one (1) day to twenty (20) years of imprisonment and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person, who acts as a"
cite c04_sec5 : ra9165.sec5 at 2026-01-01 says "The penalty of life imprisonment to death and a fine ranging from Five hundred thousand pesos (P500,000.00) to Ten million pesos (P10,000,000.00) shall be imposed upon any person, who, unless authorized by law, shall sell, trade"
cite c05_sec5 : ra9165.sec5 at 2026-01-01 says "The penalty of imprisonment ranging from twelve (12) years and one (1) day to twenty (20) years and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person, who, unless authorized by law, shall sell, trade"
cite c06_sec5 : ra9165.sec5 at 2026-01-01 says "The penalty of twelve (12) years and one (1) day to twenty (20) years of imprisonment and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person, who acts as a"
cite c07_sec6 : ra9165.sec6 at 2026-01-01 says "The penalty of life imprisonment to death and a fine ranging from Five hundred thousand pesos (P500,000.00) to Ten million pesos (P10,000,000.00) shall be imposed upon any person or group of persons who shall maintain a den, dive or resort where any dangerous drug"
cite c08_sec6 : ra9165.sec6 at 2026-01-01 says "The penalty of imprisonment ranging from twelve (12) years and one (1) day to twenty (20) years and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person or group of persons who shall maintain a den, dive, or resort where any controlled precursor"
cite c09_sec6 : ra9165.sec6 at 2026-01-01 says "the penalty of death and a fine ranging from One million (P1,000,000.00) to Fifteen million pesos (P15,000,000.00) shall be imposed on the maintainer"
cite c10_sec6 : ra9165.sec6 at 2026-01-01 says "The penalty of twelve (12) years and one (1) day to twenty (20) years of imprisonment and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person, who acts as a"
cite c11_sec7 : ra9165.sec7 at 2026-01-01 says "The penalty of imprisonment ranging from twelve (12) years and one (1) day to twenty (20) years and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon:"
cite c12_sec8 : ra9165.sec8 at 2026-01-01 says "The penalty of life imprisonment to death and a fine ranging from Five hundred thousand pesos (P500,000.00) to Ten million pesos (P10,000,000.00) shall be imposed upon any person, who, unless authorized by law, shall engage in the manufacture"
cite c13_sec8 : ra9165.sec8 at 2026-01-01 says "The penalty of imprisonment ranging from twelve (12) years and one (1) day to twenty (20) years and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person, who, unless authorized by law, shall manufacture any controlled precursor"
cite c14_sec8 : ra9165.sec8 at 2026-01-01 says "The penalty of twelve (12) years and one (1) day to twenty (20) years of imprisonment and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person, who acts as a"
cite c15_sec9 : ra9165.sec9 at 2026-01-01 says "The penalty of imprisonment ranging from twelve (12) years and one (1) day to twenty (20) years and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person, who, unless authorized by law, shall illegally divert"
cite c16_sec10 : ra9165.sec10 at 2026-01-01 says "The penalty of imprisonment ranging from twelve (12) years and one (1) day to twenty (20) years and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person who shall deliver, possess with intent to deliver"
cite c17_sec10 : ra9165.sec10 at 2026-01-01 says "The penalty of imprisonment ranging from six (6) months and one (1) day to four (4) years and a fine ranging from Ten thousand pesos (P10,000.00) to Fifty thousand pesos (P50,000.00) shall be imposed if it will be used to inject"
cite c18_sec11 : ra9165.sec11 at 2026-01-01 says "The penalty of life imprisonment to death and a fine ranging from Five hundred thousand pesos (P500,000.00) to Ten million pesos (P10,000,000.00) shall be imposed upon any person, who, unless authorized by law, shall possess any dangerous drug in the following quantities"
cite c19_sec11 : ra9165.sec11 at 2026-01-01 says "Life imprisonment and a fine ranging from Four hundred thousand pesos (P400,000.00) to Five hundred thousand pesos (P500,000.00), if the quantity of methamphetamine hydrochloride or"
cite c20_sec11 : ra9165.sec11 at 2026-01-01 says "Imprisonment of twenty (20) years and one (1) day to life imprisonment and a fine ranging from Four hundred thousand pesos (P400,000.00) to Five hundred thousand pesos (P500,000.00), if the quantities of dangerous drugs are five (5) grams or more"
cite c21_sec11 : ra9165.sec11 at 2026-01-01 says "Imprisonment of twelve (12) years and one (1) day to twenty (20) years and a fine ranging from Three hundred thousand pesos (P300,000.00) to Four hundred thousand pesos (P400,000.00), if the quantities of dangerous drugs are less than five (5) grams"
cite c22_sec12 : ra9165.sec12 at 2026-01-01 says "The penalty of imprisonment ranging from six (6) months and one (1) day to four (4) years and a fine ranging from Ten thousand pesos (P10,000.00) to Fifty thousand pesos (P50,000.00) shall be imposed upon any person, who, unless authorized by law, shall possess or have under his/her control any equipment"
cite c23_sec15 : ra9165.sec15 at 2026-01-01 says "he/she shall suffer the penalty of imprisonment ranging from six (6) years and one (1) day to twelve (12) years and a fine ranging from Fifty thousand pesos (P50,000.00) to Two hundred thousand pesos (P200,000.00)"
cite c24_sec16 : ra9165.sec16 at 2026-01-01 says "The penalty of life imprisonment to death and a fine ranging from Five hundred thousand pesos (P500,000.00) to Ten million pesos (P10,000,000.00) shall be imposed upon any person, who shall plant, cultivate or culture marijuana"
cite c25_sec16 : ra9165.sec16 at 2026-01-01 says "The penalty of twelve (12) years and one (1) day to twenty (20) years of imprisonment and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) shall be imposed upon any person, who acts as a"
cite c26_sec17 : ra9165.sec17 at 2026-01-01 says "The penalty of imprisonment ranging from one (1) year and one (1) day to six (6) years and a fine ranging from Ten thousand pesos (P10,000.00) to Fifty thousand pesos (P50,000.00) shall be imposed upon any practitioner"
cite c27_sec18 : ra9165.sec18 at 2026-01-01 says "The penalty of imprisonment ranging from twelve (12) years and one (1) day to twenty (20) years and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00) and the additional penalty of the revocation of his/her license to practice"
cite c28_sec19 : ra9165.sec19 at 2026-01-01 says "The penalty of life imprisonment to death and a fine ranging from Five hundred thousand pesos (P500,000.00) to Ten million pesos (P10,000,000.00) shall be imposed upon any person, who, unless authorized by law, shall make or issue a prescription"
cite c29_sec27 : ra9165.sec27 at 2026-01-01 says "The penalty of life imprisonment to death and a fine ranging from Five hundred thousand pesos (P500,000.00) to Ten million pesos (P10,000,000.00), in addition to absolute perpetual disqualification from any public office, shall be imposed upon any public officer"
cite c30_sec29 : ra9165.sec29 at 2026-01-01 says "regardless of quantity and purity, shall suffer the penalty of death"
cite c31_sec32 : ra9165.sec32 at 2026-01-01 says "The penalty of imprisonment ranging from six (6) months and one (1) day to four (4) years and a fine ranging from Ten thousand pesos (P10,000.00) to Fifty thousand pesos (P50,000.00) shall be imposed upon any person found violating any regulation"
cite c32_sec37 : ra9165.sec37 at 2026-01-01 says "shall suffer the penalty of imprisonment ranging from six (6) years and one (1) day to twelve (12) years and a fine ranging from One hundred thousand pesos (P100,000.00) to Five hundred thousand pesos (P500,000.00)"
cite c33_sec72 : ra9165.sec72 at 2026-01-01 says "The penalty of imprisonment ranging from six (6) months and one (1) day to six (6) years and a fine ranging from One thousand pesos (P1,000.00) to Six thousand pesos (P6,000.00)"
cite c34_sec91 : ra9165.sec91 at 2026-01-01 says "shall be punished with imprisonment of not less than twelve (12) years and one (1) day to twenty (20) years and a fine of not less than Five hundred thousand pesos (P500,000.00)"
cite c35_sec91 : ra9165.sec91 at 2026-01-01 says "shall be penalized with imprisonment of not less than two (2) months and one (1) day but not more than six (6) years and a fine of not less than Ten thousand pesos (P10,000.00) but not more than Fifty thousand pesos (P50,000.00)"
cite c36_sec91 : ra9165.sec91 at 2026-01-01 says "Provided further, That his/her immediate superior shall be penalized with imprisonment of not less than two (2) months and one (1) day but not more than six (6) years and a fine of not less than Ten thousand pesos (P10,000.00) but not more than Fifty thousand pesos (P50,000.00)"
cite c37_sec92 : ra9165.sec92 at 2026-01-01 says "shall suffer the penalty of imprisonment ranging from twelve (12) years and one (1) day to twenty (20) years"
cite c38_sec98 : ra9165.sec98 at 2026-01-01 says "Where the offender is a minor, the penalty for acts punishable by life imprisonment to death provided herein shall be reclusion perpetua to death."

/-- The penalty clauses of RA 9165, as the text stands today. -/
def clauses : List Clause := [
  clause "ra9165" "4" "Importation of a dangerous drug"
    (some .lifeToDeath)
    (some (.pesos 500000 10000000)) .and,
  clause "ra9165" "4" "Importation of a controlled precursor or essential chemical"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "4" "Protector or coddler of a violator of this Section"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "5" "Sale, trading, delivery or transport of a dangerous drug"
    (some .lifeToDeath)
    (some (.pesos 500000 10000000)) .and,
  clause "ra9165" "5" "Sale, trading, delivery or transport of a controlled precursor or essential chemical"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "5" "Protector or coddler of a violator of this Section"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "6" "Maintaining a den, dive or resort where a dangerous drug is used or sold"
    (some .lifeToDeath)
    (some (.pesos 500000 10000000)) .and,
  clause "ra9165" "6" "Maintaining a den, dive or resort where a controlled precursor or essential chemical is used or sold"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "6" "Maintaining a den, dive or resort where a dangerous drug is the proximate cause of death"
    (some .death)
    (some (.pesos 1000000 15000000)) .and,
  clause "ra9165" "6" "Protector or coddler of a violator of this Section"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "7" "Employee or visitor of a den, dive or resort"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "8" "Manufacture of a dangerous drug"
    (some .lifeToDeath)
    (some (.pesos 500000 10000000)) .and,
  clause "ra9165" "8" "Manufacture of a controlled precursor or essential chemical"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "8" "Protector or coddler of a violator of this Section"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "9" "Illegal diversion of a controlled precursor or essential chemical"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "10" "Delivery or manufacture of equipment or paraphernalia for dangerous drugs"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "10" "Delivery or manufacture of paraphernalia for introducing a dangerous drug into the body"
    (some (.years (days 0 6 1) (days 4 0 0)))
    (some (.pesos 10000 50000)) .and,
  clause "ra9165" "11" "Possession of a dangerous drug in the quantities of the first paragraph (10 grams or more of opium, 50 grams or more of shabu, 500 grams or more of marijuana and the like)"
    (some .lifeToDeath)
    (some (.pesos 500000 10000000)) .and,
  clause "ra9165" "11" "Possession of 10 grams or more but less than 50 grams of shabu"
    (some .life)
    (some (.pesos 400000 500000)) .and,
  clause "ra9165" "11" "Possession of 5 grams or more but less than 10 grams of other dangerous drugs, or 300 grams or more but less than 500 grams of marijuana"
    (some (.yearsToLife (days 20 0 1)))
    (some (.pesos 400000 500000)) .and,
  clause "ra9165" "11" "Possession of less than 5 grams of dangerous drugs, or less than 300 grams of marijuana"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 300000 400000)) .and,
  clause "ra9165" "12" "Possession of equipment or paraphernalia for dangerous drugs"
    (some (.years (days 0 6 1) (days 4 0 0)))
    (some (.pesos 10000 50000)) .and,
  clause "ra9165" "15" "Use of a dangerous drug, second time"
    (some (.years (days 6 0 1) (days 12 0 0)))
    (some (.pesos 50000 200000)) .and,
  clause "ra9165" "16" "Cultivation of marijuana, opium poppy or another plant that is or yields a dangerous drug"
    (some .lifeToDeath)
    (some (.pesos 500000 10000000)) .and,
  clause "ra9165" "16" "Protector or coddler of a violator of this Section"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "17" "Failure to keep the original records of transactions on dangerous drugs"
    (some (.years (days 1 0 1) (days 6 0 0)))
    (some (.pesos 10000 50000)) .and,
  clause "ra9165" "18" "Unnecessary prescription of a dangerous drug"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "19" "Unlawful prescription of a dangerous drug"
    (some .lifeToDeath)
    (some (.pesos 500000 10000000)) .and,
  clause "ra9165" "27" "Misappropriation of confiscated or seized dangerous drugs by a public officer"
    (some .lifeToDeath)
    (some (.pesos 500000 10000000)) .and,
  clause "ra9165" "29" "Planting of a dangerous drug or controlled precursor"
    (some .death)
    (none) .and,
  clause "ra9165" "32" "Violation of a regulation of the Dangerous Drugs Board"
    (some (.years (days 0 6 1) (days 4 0 0)))
    (some (.pesos 10000 50000)) .and,
  clause "ra9165" "37" "False or fraudulent drug test result"
    (some (.years (days 6 0 1) (days 12 0 0)))
    (some (.pesos 100000 500000)) .and,
  clause "ra9165" "72" "Revealing the confidential records of a drug dependent"
    (some (.years (days 0 6 1) (days 6 0 0)))
    (some (.pesos 1000 6000)) .and,
  clause "ra9165" "91" "Law enforcer or official who fails to appear as a witness for the prosecution"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (some (.atLeast 500000)) .and,
  clause "ra9165" "91" "Immediate superior who does not exert reasonable effort to present the witness"
    (some (.years (days 0 2 1) (days 6 0 0)))
    (some (.pesos 10000 50000)) .and,
  clause "ra9165" "91" "Immediate superior who fails to notify the court of the transfer or re-assignment of the witness"
    (some (.years (days 0 2 1) (days 6 0 0)))
    (some (.pesos 10000 50000)) .and,
  clause "ra9165" "92" "Delay and bungling in the prosecution of drug cases"
    (some (.years (days 12 0 1) (days 20 0 0)))
    (none) .and,
  clause "ra9165" "98" "Minor offender of an act punishable by life imprisonment to death"
    (some (.rpc (.indivPair .reclusionPerpetua .death)))
    (none) .and]

end PhLaw.Spl.Ra9165
