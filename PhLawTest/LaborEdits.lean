import PhLaw.Labor

/-
The Labor Code edits of 1975 to 1986 read back at dates on both sides of some laws.
The replay itself (`PhLaw.labor.replay_ok`) is proved in PhLaw/Labor.lean.
-/
open PhLaw PhLaw.labor

-- PD 626, effective 1975-01-01: Titles II and III of Book IV are replaced as a whole.
cite compensation_1974 : art167b at 1974-12-31 says "The State Insurance Fund shall be liable for compensation for injury or death"
cite compensation_1974_gone : art167b at 1975-01-01 is repealed
cite compensation_1975 : art172 at 1975-01-01 says "State Insurance Fund shall be liable for compensation to the employee or his dependents"
cite medicare_1974 : art209a at 1974-12-31 says "Coverage under this Title shall be compulsory and automatic"
cite medicare_1974_gone : art209a at 1975-01-01 is repealed
cite medicare_plan : art209 at 1975-01-01 says "Philippine Medical Care Plan shall be implemented"

-- PD 850, effective 1975-12-16: holiday pay moves from 209-y to 94, the foreign service article from 35-a to 21.
cite holiday_pay_before : art209y at 1975-12-15 says "regular daily wage during regular holidays"
cite holiday_pay_old_id_gone : art209y at 1975-12-16 is repealed
cite holiday_pay_new_id : art94 at 1975-12-16 says "twice his regular rate"
cite foreign_service_before : art35a at 1975-12-15 says "labor attaches or labor reporting officers"
cite foreign_service_after : art21 at 1975-12-16 says "the labor attaches, the labor reporting officers duly designated"
cite night_shift : art86 at 1975-12-16 says "night shift differential of no less than ten percent"

-- BP 70, effective 1980-05-01: the concept of unfair labor practice moves from 249-a to 247.
cite concept_before : art249a at 1980-04-30 says "The concept of unfair labor practice is hereby modified"
cite concept_old_id_gone : art249a at 1980-05-01 is repealed
cite concept_after : art247 at 1980-05-01 says "Unfair labor practices violate the constitutional right"

-- BP 130, effective 1981-08-21: Art. 220 repealed.
cite arbiters_assistance : art220 at 1981-08-20 says "assistance of other government officials"
cite arbiters_repealed : art220 at 1981-08-21 is repealed

-- PD 2018, effective 1986-01-26: illegal recruitment as economic sabotage.
cite penalties_before : art39 at 1986-01-25 says "imprisonment of not less than two years nor more than five years"
cite penalties_sabotage : art39 at 1986-01-26 says "economic sabotage"

/-- error: cite: Art. 94 on 1975-12-15 has no text -/
#guard_msgs in
cite holiday_pay_too_early : art94 at 1975-12-15 says "twice his regular rate"
