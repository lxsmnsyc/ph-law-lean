import PhLaw.Lgc

/-
The Local Government Code edits of 1994 to 2024 read back at dates on both sides of each law.
The replay itself (`PhLaw.lgc.replay_ok`) is proved in PhLaw/Lgc.lean.
-/
open PhLaw PhLaw.lgc

-- RA 7808 (1994-09-03): Sec. 532(a) sets the next election of the sangguniang kabataan.
cite sk_election_1993 : sec532 at 1994-09-02 says "the regular elections for the sangguniang kabataan shall be held one hundred twenty (120) days after the barangay elections"
cite sk_election_1994 : sec532 at 1994-09-03 says "shall be held on the first Monday of May 1996"
cite sk_election_rest : sec532 at 1994-09-03 says "The Omnibus Election Code shall govern the elections of the sangguniang kabataan."

-- RA 8185 (1996-07-05): the calamity fund of Sec. 324(d).
cite calamity_1996_before : sec324 at 1996-07-04 says "annual lump sum appropriation for unforeseen expenditures"
cite calamity_1996 : sec324 at 1996-07-05 says "annual lump sum appropriations for relief, rehabilitation, reconstruction"

-- RA 8553 (1998-03-07): Sec. 41(b) says how many provincial board members each class of province has.
cite members_before : sec41 at 1998-03-06 says "shall be elected by district as may be provided for by law"
cite members_after : sec41 at 1998-03-07 says "First and second-class provinces shall have ten (10) regular members"

-- RA 8524 (1998-03-10): five years for the barangay and sangguniang kabataan.
cite term_three_years : sec43 at 1998-03-09 says "shall be for three (3) years, which shall begin after the regular election of barangay officials on the second Monday of May 1994"
cite term_five_years : sec43 at 1998-03-10 says "shall be for five (5) years, which shall begin after the regular election of barangay officials on the second Monday of May 1997"

-- RA 9009 (2001-06-30) and RA 11683 (2022-04-10): the income a municipality needs to become a component city.
cite city_income_1991 : sec450 at 2001-06-29 says "Twenty million pesos (P20,000,000.00)"
cite city_income_9009 : sec450 at 2001-06-30 says "One hundred million pesos (P100,000,000)"
cite city_income_11683 : sec450 at 2022-04-10 says "Four hundred million pesos (P400,000,000.00)"
cite city_income_today : sec450 at 2026-12-15 says "shall be effective for a period of three (3) years from conversion into cityhood"

-- RA 9164 (2002-04-02): Secs. 424 and 428 take the age bracket of fifteen to under eighteen; RA 10742 (2016-02-04) repeals both.
cite katipunan_age_before : sec424 at 2002-04-01 says "fifteen (15) but not more than twenty-one (21) years of age"
cite katipunan_age_after : sec424 at 2002-04-02 says "fifteen (15) but less than eighteen (18) years of age"
cite katipunan_repealed : sec424 at 2016-02-04 is repealed
cite qualifications_after : sec428 at 2002-04-02 says "at least fifteen (15) years but less than eighteen (18) years of age"
cite qualifications_repealed : sec428 at 2026-12-15 is repealed

-- RA 9244 (2004-03-16): no preparatory recall assembly.
cite recall_assembly : sec70 at 2004-03-15 says "Recall may be initiated by a preparatory recall assembly"
cite recall_petition : sec70 at 2004-03-16 says "shall be commenced by a petition of a registered voter in the local government unit concerned"
cite recall_election_days : sec71 at 2004-03-16 says "which shall not be later than thirty (30) days upon the completion of the procedure outlined in the preceding article"

-- RA 9640 (2009-08-25): the amusement tax rate falls to ten percent.
cite amusement_before : sec140 at 2009-08-24 says "not more than thirty percent (30%) of the gross receipts from admission fees"
cite amusement_after : sec140 at 2009-08-25 says "not more than ten percent (10%) of the gross receipts from the admissions fees"

-- RA 10742 (2016-02-04): repeals Sec. 329 and Secs. 423 to 439.
cite sk_budget_before : sec329 at 2016-02-03 says "sangguniang kabataan"
cite sk_budget_repealed : sec329 at 2016-02-04 is repealed
cite sk_federation_repealed : sec439 at 2016-02-04 is repealed

-- RA 11535 (2021-05-11): a cooperatives development officer in every municipality, city and province.
cite cdo_municipal_before : sec443 at 2021-05-10 says "a municipal engineer/building official, a municipal health officer and a municipal civil registrar."
cite cdo_municipal : sec443 at 2021-05-11 says "A municipal Cooperatives Development Officer (CDO) shall also be appointed"
cite cdo_municipal_kept : sec443 at 2021-05-11 says "(c) The sangguniang bayan may:"
cite cdo_city_kept : sec454 at 2021-05-11 says "The appointment of a city population officer shall be optional in the city"
cite cdo_qualifications : sec487 at 2021-05-11 says "is mandatory for the municipal, city and provincial governments"

-- RA 12001 (2024-07-05): three definitions of Sec. 199 go; Secs. 212 and 219 are repealed.
cite definitions_before : sec199 at 2024-07-04 says "(g) \"Assessment Level\" is the percentage applied to the fair market value"
cite definitions_after : sec199 at 2024-07-05 says "(f) \"Assessment\" is the act or process of determining the value of a property"
cite schedule_repealed : sec212 at 2024-07-05 is repealed
cite revision_before : sec219 at 2024-07-04 says "shall undertake a general revision of real property assessments"
cite revision_repealed : sec219 at 2024-07-05 is repealed
