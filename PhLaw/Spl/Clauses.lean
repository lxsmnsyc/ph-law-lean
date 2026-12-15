import PhLaw.Spl.Ra9165
import PhLaw.Spl.Ra10175
import PhLaw.Spl.Bp22
import PhLaw.Spl.Ra3019
import PhLaw.Spl.Pd1612
import PhLaw.Spl.Ra9262

/-!
# Penalty clauses of the six special penal laws

`clauses` joins the clauses of `PhLaw.Spl.Ra9165`, `Ra10175`, `Bp22`, `Ra3019`, `Pd1612` and `Ra9262`.
Each has a `cite` of the words that fix it in its own module. Facts about the whole list are proved
law by law, with the lists short enough for `decide`.

What the text prescribes without a figure of its own is not a clause:

- "the maximum penalty provided for under this Section shall be imposed" (RA 9165 Secs. 4, 5, 6, 8,
  10, 13, 14, 16, 28 and 72): it picks the heavier end of a clause that is modeled;
- "shall be punished in accordance with the provisions of the Revised Penal Code" (RA 9262 Sec. 6(a),
  first sentence), "punished under Section nine" (RA 3019 Sec. 3, last paragraph), "punished as a
  fence" (PD 1612 Sec. 6) and "shall be penalized by the same penalty" (RA 9165 Sec. 26): each sends
  to another clause;
- six months of rehabilitation for a first use of a dangerous drug (RA 9165 Sec. 15), which is
  treatment and not imprisonment;
- accessory penalties, disqualification and confiscation, which `penalty-model` leaves out.
-/

namespace PhLaw.Spl

/-- Every penalty clause of the six laws, as the text stands today. -/
def clauses : List Clause :=
  Ra9165.clauses ++ Ra10175.clauses ++ Bp22.clauses ++ Ra3019.clauses ++ Pd1612.clauses
    ++ Ra9262.clauses

end PhLaw.Spl
