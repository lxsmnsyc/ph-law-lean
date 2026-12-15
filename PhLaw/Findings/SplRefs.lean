import PhLaw.Ra9165
import PhLaw.Ra10175
import PhLaw.Bp22
import PhLaw.Ra3019
import PhLaw.Pd1612
import PhLaw.Ra9262
import PhLaw.Rpc
import PhLaw.Family
import PhLaw.Labor
import PhLaw.Refs
import PhLaw.Numbering
import PhLaw.Statutes.Ra9344

/-!
# References of the six special penal laws

The laws are RA 9165, RA 10175, BP 22, RA 3019, PD 1612 and RA 9262, each read as in force on the
date of its latest version (`data/refs/<id>.json`). `PhLaw.refs.<id>` proves that each "Section N"
of the text names a section with text (`tools/gen_refs.py`), `PhLaw.refs.cross` does the same for the
Articles of the Revised Penal Code, the Family Code and the Labor Code that the laws name by number,
and `PhLaw.numbering.<id>` proves the numbering of every dated version (`tools/gen_numbering.py`).
A reference that resolves can still name the wrong subject, or name a law that is gone: those are the
findings here. Each quotes the text with a dated `cite`, so a changed text breaks the build.

Laws outside this repo (RA 6425, PD 603, RA 1379 and the rest) cannot be quoted. A statement names
the law and the words of the saved page it relies on. Those words are checked by hand against the
pages in `data/<id>/sources/`.

The findings describe wording only. None uses case law or says how a court would read a provision.
-/

namespace PhLaw.Findings.SplRefs
open PhLaw

/-- The heading of the last version of an article. -/
def lastHeading (a : Article) : Option String := a.history.getLast?.map (·.heading)

/-! ## 1. Every reference resolves -/

/-- The references of today's text: RA 9165 has 44 to its own sections, RA 10175 5, BP 22 none,
RA 3019 6, PD 1612 none, RA 9262 7. None fails. To other instruments: RA 9165 names Art. 282 of the
Labor Code, RA 10175 Art. 355 of the Revised Penal Code, RA 9262 Arts. 73 and 58 of the Family Code. -/
theorem refs_resolve :
    PhLaw.refs.ra9165.resolved.length = 44 ∧ PhLaw.refs.ra9165.failing.length = 0 ∧
    PhLaw.refs.ra10175.resolved.length = 5 ∧ PhLaw.refs.ra10175.failing.length = 0 ∧
    PhLaw.refs.bp22.resolved.length = 0 ∧ PhLaw.refs.bp22.failing.length = 0 ∧
    PhLaw.refs.ra3019.resolved.length = 6 ∧ PhLaw.refs.ra3019.failing.length = 0 ∧
    PhLaw.refs.pd1612.resolved.length = 0 ∧ PhLaw.refs.pd1612.failing.length = 0 ∧
    PhLaw.refs.ra9262.resolved.length = 7 ∧ PhLaw.refs.ra9262.failing.length = 0 ∧
    PhLaw.refs.cross.ra9165_labor_resolved.length = 1 ∧ PhLaw.refs.cross.ra9165_labor_failing.length = 0 ∧
    PhLaw.refs.cross.ra10175_rpc_resolved.length = 1 ∧ PhLaw.refs.cross.ra10175_rpc_failing.length = 0 ∧
    PhLaw.refs.cross.ra9262_family_resolved.length = 2 ∧ PhLaw.refs.cross.ra9262_family_failing.length = 0 := by
  decide +kernel

cite ra9262_art73 : ra9262.sec3 at 2004-03-27 says "valid, serious and moral grounds as defined in Article 73 of the Family Code"
cite family_art73 : family.art73 at 2013-06-15 says "The latter may object only on valid, serious, and moral grounds."
cite ra9262_art58 : ra9262.sec19 at 2004-03-27 says "Article 58 of the Family Code shall not apply"
cite family_art58 : family.art58 at 2013-06-15 says "An action for legal separation shall in no case be tried before six months shall have elapsed since the filing of the petition."
cite labor_art282 : labor.art282 at 2019-10-01 says "An employer may terminate an employment for any of the following just causes"

/-- Art. 282 of the Labor Code, in this repo's numbering (the one before the renumbering of 2015, which put
it at Art. 297 of the new numbering), is Termination by employer, the subject RA 9165 Sec. 36(d) means. -/
theorem labor_art282_subject : lastHeading labor.art282 = some "Termination by employer." := by
  decide +kernel

/-! ## 2. RA 9165 Sec. 3(c) names Sec. 75 of Article VIII; Lawphil and Chan Robles print Sec. 34 -/

cite sec3_names : ra9165.sec3 at 2002-07-04 says "referred to in Section 75, Article VIII of this Act"
cite sec3_names_ix : ra9165.sec3 at 2002-07-04 says "Refers to the Dangerous Drugs Board under Section 77, Article IX of this Act"
cite sec3_names_pdea : ra9165.sec3 at 2002-07-04 says "Refers to the Philippine Drug Enforcement Agency under Section 82, Article IX of this Act"

/-- The Sec. 3 of today's text is the one of 2002: RA 10640 touched Sec. 21 only. Sec. 75 is
Treatment and Rehabilitation Centers in Article VIII (Secs. 54 to 76, module `Art08`); Sec. 34 is
Termination of the Grant of Immunity in Article II (Secs. 4 to 35, module `Art02`). Sec. 77 and
Sec. 82 are the Board and the PDEA of Article IX. -/
theorem sec3_subjects :
    ra9165.sec3.history.length = 1 ∧
    lastHeading ra9165.sec75 = some "Treatment and Rehabilitation Centers." ∧
    lastHeading ra9165.sec34 = some "Termination of the Grant of Immunity." ∧
    lastHeading ra9165.sec77 = some "The Dangerous Drugs Board." ∧
    lastHeading ra9165.sec82 = some "Creation of the Philippine Drug Enforcement Agency (PDEA)." := by
  decide +kernel

/-! ## 3. RA 10175 Sec. 8 names Sec. 4(c)(1), which RA 11930 repealed -/

cite sec8_names : ra10175.sec8 at 2022-08-23 says "enumerated in Section 4(c)(1) of this Act shall be punished with imprisonment of prision mayor"
cite sec4_cybersex : ra10175.sec4 at 2012-10-03 says "(1) Cybersex. — The willful engagement, maintenance, control, or operation"
cite sec4_after : ra10175.sec4 at 2022-08-23 says "(c) Content-related Offenses:\n(2) Child Pornography."

/-- Sec. 8 has one version. On 2012-10-03 Sec. 4 holds the paragraph "Cybersex"; on 2022-08-23 (RA 11930)
it does not, and no other paragraph of Sec. 4 deals with it. Sec. 8 still prints the penalty for it. -/
theorem sec8_names_repealed :
    ra10175.sec8.history.length = 1 ∧
    ra10175.sec8.at (date! 2012-10-03) = ra10175.sec8.at (date! 2022-08-23) ∧
    (ra10175.sec4.at (date! 2012-10-03)).map (contains (text! "Cybersex")) = some true ∧
    (ra10175.sec4.at (date! 2022-08-23)).map (contains (text! "Cybersex")) = some false ∧
    (ra10175.sec8.at (date! 2022-08-23)).map (contains (text! "Section 4(c)(1)")) = some true := by
  decide +kernel

/-! ## 4. RA 9165 still names RA 6425, which its own Sec. 100 repealed -/

cite sec55_names : ra9165.sec55 at 2002-07-04 says "the Dangerous Drugs Act of 1972 or Republic Act No. 6425, as amended"
cite sec66_names : ra9165.sec66 at 2002-07-04 says "the Dangerous Drugs Act of 1972, as amended; or of the Revised Penal Code"
cite sec100_repeals : ra9165.sec100 at 2002-07-04 says "Republic Act No. 6425, as amended, is hereby repealed"

/-- Secs. 55, 66 and 100 were never edited (RA 10640 changed Sec. 21 only), so the three sentences
stand together on 2014-08-07 as well. -/
theorem ra6425_in_force_text :
    ra9165.sec55.history.length = 1 ∧ ra9165.sec66.history.length = 1 ∧ ra9165.sec100.history.length = 1 ∧
    (ra9165.sec55.at (date! 2014-08-07)).map (contains (text! "Republic Act No. 6425")) = some true ∧
    (ra9165.sec66.at (date! 2014-08-07)).map (contains (text! "Dangerous Drugs Act of 1972")) = some true ∧
    (ra9165.sec100.at (date! 2014-08-07)).map (contains (text! "is hereby repealed")) = some true := by
  decide +kernel

/-! ## 5. RA 9165 Sec. 98 gives the Revised Penal Code a wrong Act number -/

cite sec98_act : ra9165.sec98 at 2002-07-04 says "the Revised Penal Code (Act No. 3814), as amended, shall not apply to the provisions of this Act, except in the case of minor offenders"

/-! ## 6. How each law names the Revised Penal Code -/

cite rpc_art10 : rpc.art10 at 2022-08-23 says "This Code shall be supplementary to such laws, unless the latter should specially provide the contrary"
cite ra9262_47 : ra9262.sec47 at 2004-03-27 says "the Revised Penal Code and other applicable laws, shall have suppletory application"
cite bp22_5 : bp22.sec5 at 1979-04-24 says "shall be without prejudice to any liability for violation of any provision of the Revised Penal Code"
cite ra10175_7 : ra10175.sec7 at 2012-10-03 says "without prejudice to any liability for violation of any provision of the Revised Penal Code, as amended, or special laws"
cite ra10175_6 : ra10175.sec6 at 2012-10-03 says "All crimes defined and penalized by the Revised Penal Code, as amended, and special laws"
cite pd1612_3 : pd1612.sec3 at 1979-03-02 says "the accessory penalty pertaining thereto provided in the Revised Penal Code shall also be imposed"
cite ra9165_98 : ra9165.sec98 at 2002-07-04 says "shall not apply to the provisions of this Act, except in the case of minor offenders"
cite ra9165_25 : ra9165.sec25 at 2002-07-04 says "the application of the penalty provided for in the Revised Penal Code shall be applicable"
cite ra10175_355 : ra10175.sec4 at 2012-10-03 says "libel as defined in Article 355 of the Revised Penal Code"
cite rpc_355 : rpc.art355 at 2022-08-23 says "A libel committed by means of writing, printing, lithography, engraving, radio"
cite ra3019_12 : ra3019.sec12 at 2016-08-16 says "under the provisions of the Revised Penal Code on bribery"
cite ra3019_13 : ra3019.sec13 at 2016-08-16 says "under Title 7, Book II of the Revised Penal Code"

/-- Art. 10 makes the Code supplementary to a special law unless the law provides the contrary. Art. 355
is Libel by means of writings; Arts. 210 to 212 are Direct bribery, Indirect bribery and Corruption of
public officials; Art. 203, the first article of Book Two, Title Seven, is Who are public officers. -/
theorem rpc_headings :
    lastHeading rpc.art10 = some "Offenses not subject to the provisions of this Code." ∧
    lastHeading rpc.art355 = some "Libel by means of writings or similar means." ∧
    lastHeading rpc.art210 = some "Direct bribery." ∧
    lastHeading rpc.art211 = some "Indirect bribery." ∧
    lastHeading rpc.art212 = some "Corruption of public officials." ∧
    lastHeading rpc.art203 = some "Who are public officers." := by
  decide +kernel

/-! ## 7. RPC penalty names in the six laws -/

cite ra9262_6_prison : ra9262.sec6 at 2004-03-27 says "those constituting serious physical injuries shall have the penalty of prison mayor"
cite ra9262_6_correccional : ra9262.sec6 at 2004-03-27 says "shall be punished by prision correccional"
cite ra10175_20_correctional : ra10175.sec20 at 2012-10-03 says "imprisonment of prision correctional in its maximum period"
cite ra10175_8_mayor : ra10175.sec8 at 2012-10-03 says "shall be punished with imprisonment of prision mayor"
cite pd1612_3_reclusion : pd1612.sec3 at 1979-03-02 says "the penalty shall be termed reclusion temporal"

/-- Art. 25 of the Revised Penal Code lists "Prision mayor", "Prision correccional", "Arresto mayor" and
"Reclusion temporal" and does not contain "prison mayor" or "correctional". -/
theorem penalty_names_in_art25 :
    (rpc.art25.at (date! 2022-08-23)).map (contains (text! "Prision mayor")) = some true ∧
    (rpc.art25.at (date! 2022-08-23)).map (contains (text! "Prision correccional")) = some true ∧
    (rpc.art25.at (date! 2022-08-23)).map (contains (text! "Arresto mayor")) = some true ∧
    (rpc.art25.at (date! 2022-08-23)).map (contains (text! "Reclusion temporal")) = some true ∧
    (rpc.art25.at (date! 2022-08-23)).map (contains (text! "prison mayor")) = some false ∧
    (rpc.art25.at (date! 2022-08-23)).map (contains (text! "correctional")) = some false := by
  decide +kernel

/-! ## 8. RA 3019 names Sections by words -/

cite ra3019_thirteen : ra3019.sec3 at 2016-08-16 says "without prejudice to Section thirteen of this Act"
cite ra3019_nine : ra3019.sec3 at 2016-08-16 says "be punished under Section nine of this Act"
cite ra3019_ra1379 : ra3019.sec8 at 2016-08-16 says "If in accordance with the provisions of Republic Act Numbered One thousand three hundred seventy-nine"

/-- The reader does not read a number in words, so these two are proved by hand: Sec. 3 names Sec. 13
(Suspension and loss of benefits) and Sec. 9 (Penalties for violations), and both have text. -/
theorem ra3019_words_resolve :
    (⟨[3 * 32], [13 * 32]⟩ : PhLaw.refs.Ref).ok PhLaw.refs.ra3019.live = true ∧
    (⟨[3 * 32], [9 * 32]⟩ : PhLaw.refs.Ref).ok PhLaw.refs.ra3019.live = true ∧
    lastHeading ra3019.sec13 = some "Suspension and loss of benefits." ∧
    lastHeading ra3019.sec9 = some "Penalties for violations." := by
  decide +kernel

/-! ## 9. Paragraph letters that the references name -/

cite ra9262_5a : ra9262.sec5 at 2004-03-27 says "(a) Causing physical harm to the woman or her child;"
cite ra9262_5f : ra9262.sec5 at 2004-03-27 says "(f) Inflicting or threatening to inflict physical harm on oneself"
cite ra9262_5g : ra9262.sec5 at 2004-03-27 says "(g) Causing or attempting to cause the woman or her child to engage in any sexual activity"
cite ra9262_5h : ra9262.sec5 at 2004-03-27 says "(h) Engaging in purposeful, knowing, or reckless conduct"
cite ra9262_5i : ra9262.sec5 at 2004-03-27 says "(i) Causing mental or emotional anguish"
cite ra9262_23 : ra9262.sec23 at 2004-03-27 says "acts punishable under Section 5(a) to 5(f)"
cite ra10175_4a5 : ra10175.sec4 at 2012-10-03 says "(5) Misuse of Devices."
cite ra10175_4b : ra10175.sec4 at 2012-10-03 says "(b) Computer-related Offenses:"
cite ra10175_4c2 : ra10175.sec4 at 2012-10-03 says "(2) Child Pornography."
cite ra10175_4c3 : ra10175.sec4 at 2012-10-03 says "(3) Unsolicited Commercial Communications."
cite ra3019_3b : ra3019.sec3 at 2016-08-16 says "(b) Directly or indirectly requesting or receiving any gift"
cite ra3019_3k : ra3019.sec3 at 2016-08-16 says "(k) Divulging valuable information"

/-! ## 10. Laws outside this repo -/

cite ra9165_pd603 : ra9165.sec66 at 2002-07-04 says "Article 192 of Presidential Decree No. 603, otherwise known as the Child and Youth Welfare Code, as amended by Presidential Decree No. 1179"
cite ra9165_rule119 : ra9165.sec33 at 2002-07-04 says "Section 17, Rule 119 of the Revised Rules of Criminal Procedure"
cite ra9165_rule113 : ra9165.sec44 at 2002-07-04 says "pursuant to Section 5, Rule 113 of the Rules of Court"
cite ra9165_labor : ra9165.sec36 at 2002-07-04 says "subject to the provisions of Article 282 of the Labor Code"
cite ra9262_lgc : ra9262.sec10 at 2004-03-27 says "under Section 409 of the Local Government Code of 1991"
cite ra10175_8792 : ra10175.sec30 at 2012-10-03 says "Section 33(a) of Republic Act No. 8792"
cite ra9344_repeal : ra9344.sec71 says "All existing laws, orders, decrees, rules and regulations or parts thereof inconsistent with the provisions of this Act are hereby repealed or modified accordingly."

end PhLaw.Findings.SplRefs
