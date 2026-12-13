import PhLaw.Civil

/-
The Civil Code edits read back at dates on both sides of each amending law.
-/
open PhLaw PhLaw.civil

-- PD 1755, effective 1980-12-24, adds the Martial Law paragraph to Art. 1146.
cite prescription_1950 : art1146 at 1980-12-23 says "(1) Upon an injury to the rights of the plaintiff;\n(2) Upon a quasi-delict."
cite prescription_1980 : art1146 at 1980-12-24 says "arising from Martial Law"
cite prescription_today : art1146 at 2026-01-01 says "the same must be brought within one (1) year"

/-- error: cite: Art. 1146 on 1980-12-23 does not contain "Martial Law" -/
#guard_msgs in
cite prescription_too_early : art1146 at 1980-12-23 says "Martial Law"

-- EO 200, effective 1987-06-29: newspapers, and the spent second sentence kept.
cite effect_gazette_only : art2 at 1987-06-28 says "publication in the Official Gazette, unless"
cite effect_newspaper : art2 at 1987-06-29 says "either in the Official Gazette or in a newspaper of general circulation in the Philippines"
cite effect_code_kept : art2 at 1987-06-29 says "This Code shall take effect one year after such publication."

-- RA 6268 takes effect as of 1969-06-18, two years before its approval.
cite muslim_twenty : art78 at 1969-06-17 says "twenty years after approval of this Code"
cite muslim_thirty : art78 at 1969-06-18 says "thirty years after the approval of this Code"

-- RA 6514, effective 1972-07-22.
cite solemnize_rabbis : art95 at 1972-07-22 says "priests, ministers or rabbis"

-- Repeals: PD 603 (adoption), EO 209 (Family Code), RA 11057 (pledge).
cite adoption_1950 : art334 at 1975-06-09 says "may adopt"
cite adoption_gone : art334 at 1975-06-10 is repealed
cite marriage_gone : art52 at 1988-08-03 is repealed
cite pledge_gone : art2093 at 2018-08-17 is repealed
cite pledge_common_kept : art2092 at 2026-01-01 says "pledge"
