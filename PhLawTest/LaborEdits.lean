import PhLaw.Labor

/-
The Labor Code edits of 1975 to 2019 read back at dates on both sides of some laws.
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

-- PD 823, effective 1975-11-03: Secs. 4 to 9, 11 and 12 become Arts. 266 to 272 (the decree names no article).
cite arrest_before : art266 at 1975-11-02 is repealed
cite arrest_pd823 : art266 at 1975-11-03 says "no union members or union organizers may be arrested or detained"
cite aliens_pd823 : art269 at 1975-11-03 says "All aliens, natural or juridical"
cite deportation_pd823 : art272 at 1975-11-03 says "immediate and summary deportation"

-- PD 835, effective 1975-11-27, and PD 849, effective 1975-12-16: Secs. 8 and 11 of PD 823 are amended.
cite agents_pd835 : art270 at 1975-11-27 says "No Filipino individual, organization or entity may act as agent"
cite agents_before_pd835 : art272 at 1975-11-26 says "shall forthwith be arrested and taken into custody"
cite penalties_pd835 : art272 at 1975-11-27 says "rectification of the violation has been made"
cite agents_gone_pd849 : art270 at 1975-12-16 says "Trade union activities"
cite penalties_pd849 : art272 at 1975-12-16 says "General Order No. 2-A and General Order No. 49"

-- BP 70, effective 1980-05-01: the concept of unfair labor practice moves from 249-a to 247.
cite concept_before : art249a at 1980-04-30 says "The concept of unfair labor practice is hereby modified"
cite concept_old_id_gone : art249a at 1980-05-01 is repealed
cite concept_after : art247 at 1980-05-01 says "Unfair labor practices violate the constitutional right"

-- BP 130, effective 1981-08-21: Art. 220 and paragraph (b) of Art. 273 (id 272) repealed.
cite arbiters_assistance : art220 at 1981-08-20 says "assistance of other government officials"
cite arbiters_repealed : art220 at 1981-08-21 is repealed
cite deportation_before_bp130 : art272 at 1981-08-20 says "immediate and summary deportation"
cite deportation_after_bp130 : art272 at 1981-08-21 says "General Order No. 2-A"

-- BP 227, effective 1982-06-01: Art. 273 (id 272) is printed whole.
cite penalties_bp227 : art272 at 1982-06-01 says "Any person violating any of the provisions of Article 265"

-- PD 2018, effective 1986-01-26: illegal recruitment as economic sabotage.
cite penalties_before : art39 at 1986-01-25 says "imprisonment of not less than two years nor more than five years"
cite penalties_sabotage : art39 at 1986-01-26 says "economic sabotage"

-- EO 47, effective 1986-10-13: the National Labor Relations Commission is reorganized.
cite nlrc_before_eo47 : art213 at 1986-10-12 says "composed of a chairman and two members representing the public"
cite nlrc_eo47 : art213 at 1986-10-13 says "composed of the Minister of Labor and Employment as Chairman and nine (9) Commissioners"

-- EO 126, effective 1987-03-30 (Official Gazette publication): the ECC Executive Director joins the Employees' Compensation Commission.
cite ecc_before_eo126 : art176 at 1987-03-29 says "composed of four ex-officio members"
cite ecc_eo126 : art176 at 1987-03-30 says "the Executive Director of the ECC"

-- EO 111, effective 1987-03-03: the federation conditions article is repealed.
cite federations_before : art237a at 1987-03-02 says "No federation or national union shall be registered"
cite federations_repealed : art237a at 1987-03-03 is repealed

-- RA 6715, effective 1989-03-21: Chapter on grievance machinery and voluntary arbitration; new Art. 253-A.
cite grievance_before : art259a at 1989-03-20 says "The parties to a collective bargaining shall include in their agreement"
cite grievance_old_id_gone : art259a at 1989-03-21 is repealed
cite grievance_after : art260 at 1989-03-21 says "provisions that will ensure the mutual observance of its terms and conditions"
cite cba_term : art253A at 1989-03-21 says "be for a term of five (5) years"

-- RA 6727, effective 1989-06-30: the Wage Boards.
cite wage_boards : art122 at 1989-06-30 says "Regional Tripartite Wages and Productivity Boards"
cite wage_order_effectivity_gone : art124a at 1989-06-30 is repealed

-- RA 10151, effective 2011-08-16: night work is allowed; Arts. 130 and 131 are repealed.
cite night_work_before : art130 at 2011-08-15 says "No woman, regardless of age, shall be employed"
cite night_work_repealed : art130 at 2011-08-16 is repealed
cite night_workers : art155A at 2011-08-16 says "permitted or suffered to work at night"

-- RA 10361, effective 2013-02-09: Chapter III (Employment of Househelpers) is repealed.
cite househelpers_repealed : art142 at 2013-02-09 is repealed

-- RA 10396, effective 2013-04-06: Art. 228 is restored.
cite conciliation_before : art228 at 2013-04-05 is repealed
cite conciliation_after : art228 at 2013-04-06 says "mandatory conciliation-mediation"

-- RA 10789, effective 2016-05-24: Art. 287-A (printed 302-A) for racehorse jockeys.
cite jockeys : art287A at 2016-05-24 says "fifty-five (55) years"

-- RA 11360, effective 2019-10-01: service charges are distributed in full.
cite service_charges : art96 at 2019-10-01 says "distributed completely and equally among the covered workers"

/-- error: cite: Art. 94 on 1975-12-15 has no text -/
#guard_msgs in
cite holiday_pay_too_early : art94 at 1975-12-15 says "twice his regular rate"
