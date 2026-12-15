import PhLaw.Ra9165
import PhLaw.Ra10175
import PhLaw.Bp22
import PhLaw.Ra3019
import PhLaw.Pd1612
import PhLaw.Ra9262

/-
The six special penal laws read at their base dates and, where amended, today.
The replays themselves (`PhLaw.<id>.replay_ok`) are proved in PhLaw/<Id>.lean.
Names carry the law, because each law has its own `sec1`, `sec2` and so on.
-/
open PhLaw

-- RA 9165, effective 2002-07-04; RA 10640 (2014-08-07) rewrites Sec. 21.
cite ra9165_title : ra9165.sec1 at 2002-07-04 says "Comprehensive Dangerous Drugs Act of 2002"
cite ra9165_sale : ra9165.sec5 at 2002-07-04 says "The penalty of life imprisonment to death and a fine ranging from Five hundred thousand pesos"
cite ra9165_custody_2002 : ra9165.sec21 at 2002-07-04 says "a representative from the media and the Department of Justice (DOJ)"
cite ra9165_custody_2014 : ra9165.sec21 at 2014-08-07 says "with an elected public official and a representative of the National Prosecution Service or the media"
cite ra9165_custody_today : ra9165.sec21 at 2026-12-15 says "noncompliance of these requirements under justifiable grounds"
cite ra9165_custody_kept : ra9165.sec21 at 2026-12-15 says "Within twenty-four (24) hours upon confiscation/seizure of dangerous drugs"

-- RA 10175, effective 2012-10-03; RA 11930 (2022-08-23) repeals Sec. 4(c)(1) only.
cite ra10175_access : ra10175.sec4 at 2012-10-03 says "(1) Illegal Access. – The access to the whole or any part of a computer system without right."
cite ra10175_cybersex_2012 : ra10175.sec4 at 2012-10-03 says "(1) Cybersex. — The willful engagement, maintenance, control, or operation"
cite ra10175_access_today : ra10175.sec4 at 2026-12-15 says "(1) Illegal Access. – The access to the whole or any part of a computer system without right."
cite ra10175_child_today : ra10175.sec4 at 2026-12-15 says "(2) Child Pornography. — The unlawful or prohibited acts defined and punishable by Republic Act No. 9775"
-- Sec. 8 still names 4(c)(1) after RA 11930: left as printed (a finding for spl-refs).
cite ra10175_penalty_still_cites_it : ra10175.sec8 at 2026-12-15 says "enumerated in Section 4(c)(1) of this Act"

-- BP 22, effective 1979-04-24: never amended.
cite bp22_check : bp22.sec1 at 1979-04-24 says "Any person who makes or draws and issues any check to apply on account or for value"
cite bp22_evidence : bp22.sec2 at 1979-04-24 says "shall be prima facie evidence of knowledge of such insufficiency of funds or credit"

-- RA 3019, effective 1960-08-17: Sec. 7 five times, Secs. 8 to 13 once.
cite ra3019_policy : ra3019.sec1 at 1960-08-17 says "a public office is a public trust"
cite ra3019_injury : ra3019.sec3 at 1960-08-17 says "(e) Causing any undue injury to any party, including the Government"
cite ra3019_court_1960 : ra3019.sec10 at 1960-08-17 says "within the original jurisdiction of the proper Court of First Instance"
cite ra3019_court_today : ra3019.sec10 at 2026-12-15 says "within the original jurisdiction of the Sandiganbayan"
cite ra3019_prescribe_1960 : ra3019.sec11 at 1960-08-17 says "shall prescribe in ten years"
cite ra3019_prescribe_1982 : ra3019.sec11 at 1982-03-16 says "shall prescribe in fifteen years"
cite ra3019_prescribe_today : ra3019.sec11 at 2026-12-15 says "shall prescribe in twenty years"
cite ra3019_statement_1978 : ra3019.sec7 at 1978-01-24 says "on or before the fifteenth day of April following the close of every calendar year"

-- PD 1612, effective 1979-03-02: never amended.
cite pd1612_fence : pd1612.sec5 at 1979-03-02 says "Mere possession of any good, article, item, object, or anything of value"

-- RA 9262, effective 2004-03-27: never amended.
cite ra9262_physical : ra9262.sec5 at 2004-03-27 says "(a) Causing physical harm to the woman or her child;"
cite ra9262_effect : ra9262.sec50 at 2026-12-15 says "This Act shall take effect fifteen (15) days from the date of its complete publication"
