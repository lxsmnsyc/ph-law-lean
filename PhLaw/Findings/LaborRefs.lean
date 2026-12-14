import PhLaw.Labor
import PhLaw.Refs.Labor
import PhLaw.Numbering.Labor

/-!
# Labor Code references, fossils and reading findings

The code is the Labor Code (PD 442) read as in force on 2019-10-01, the date of its latest
version, with the ids of this repo (the numbers before the 2015 renumbering, see
`PhLaw.Findings.LaborRenumber`). Each finding quotes the text with a dated `cite`, so a changed
text breaks the build. A theorem is added where a finding claims more than the presence of a
quote: the history of an article, a text that did not change between two dates, or the ids that
have no text.

`PhLaw.refs.labor` proves that each "Article N" of the text names an article with text
(`tools/gen_refs.py`), and `PhLaw.numbering.labor` proves the numbering of every dated version
(`tools/gen_numbering.py`). A reference that has text but names the wrong subject is what
the findings here describe.

Laws outside this repo (EO 111, PD 1391, EO 797, BP 130, RA 9492) cannot be quoted by a `cite`.
A finding names the law and its section in the statement, taken from the saved page in
`data/labor/sources/`. The words of those laws in a statement are checked by hand against the
saved page.

The findings describe wording only. None uses case law or says how a court would read a
provision.
-/

namespace PhLaw.Findings.LaborRefs
open PhLaw PhLaw.labor

/-- The headings of the last version of each article, for the claims about subject. -/
def lastHeading (a : Article) : Option String := a.history.getLast?.map (·.heading)

/-! ## 1. Every reference resolves -/

/-- The 31 references of today's text name 22 distinct articles; each has text on 2019-10-01. -/
theorem refs_resolve :
    PhLaw.refs.labor.resolved.length = 31 ∧ PhLaw.refs.labor.failing.length = 0 := by
  decide +kernel

/-! ## 2. Art. 295 names Art. 16 for the Overseas Employment Development Board -/

cite art295_names : art295 at 2019-10-01 says "The Overseas Employment Development Board and the National Seamen Board referred to in Articles 16 and 20, respectively, of this Code"
cite art16_private : art16 at 2019-10-01 says "no person or entity, other than the public employment offices and the OEDB for overseas employment, shall engage in the recruitment and placement of workers"
cite art17_board : art17 at 2019-10-01 says "An Overseas Employment Development Board is hereby created"
cite art20_board : art20 at 2019-10-01 says "A National Seamen Board is hereby created"

/-- Art. 295 has one version (the base text of 1974), so no later law touched it. Art. 16 is
Private Recruitment (it first has text on 1975-12-16, by PD 850) and the Board is Art. 17. -/
theorem art295_wrong_number :
    art295.history.length = 1 ∧ (art295.history.map (·.law)) = ["pd442"] ∧
    (art16.history.map (·.date)).head? = some (date! 1975-12-16) ∧
    lastHeading art16 = some "Private Recruitment." ∧
    lastHeading art17 = some "Overseas Employment Development Board." ∧
    lastHeading art20 = some "National Seamen Board." := by
  decide +kernel

/-! ## 3. Art. 246 names itself -/

cite art246_itself : art246 at 2019-10-01 says "subject to the provisions of Article 246 of this Code"
cite art264_prohibited : art264 at 2019-10-01 says "No labor organization or employer shall declare a strike or lockout"

/-- Art. 246 has two versions, the base and BP 70 (1980-05-01), so the sentence is BP 70's.
Art. 264 is Prohibited activities. -/
theorem art246_is_bp70 :
    (art246.history.map (·.law)) = ["pd442", "bp70"] ∧
    art246.at (date! 2019-10-01) = art246.at (date! 1980-05-01) ∧
    lastHeading art246 = some "Non-abridgment of right to self-organization." ∧
    lastHeading art264 = some "Prohibited activities." := by
  decide +kernel

/-! ## 4. Art. 237 names Art. 284, the number of a repealed article -/

cite art237_names : art237 at 2019-10-01 says "Subject to Article 284, if the applicant for registration is a federation or a national union"
cite art237a_before : art237a at 1986-10-13 says "No federation or national union shall be registered to engage in any organizational activity in more than one industry in any area or region"
cite art237a_after : art237a at 1987-03-03 is repealed

/-- Art. 237 was never edited. Id 237-a (Conditions for Registration of Federations or National
Unions) had text from the base to 1987-03-02 and EO 111 repealed it on 1987-03-03. -/
theorem art237_names_repealed :
    art237.history.length = 1 ∧ (art237a.history.map (·.law)) = ["pd442", "eo111"] ∧
    (art237a.at (date! 1987-03-02)).isSome = true ∧ (art237a.at (date! 1987-03-03)).isSome = false ∧
    lastHeading art237a = some "Conditions for Registration of Federations or National Unions." ∧
    lastHeading art237 = some "Additional Requirements for Federations or National Unions." := by
  decide +kernel

/-! ## 5. EO 111 Sec. 5 names Art. 258, which its Sec. 7 amends -/

cite art238_before : art238 at 1986-10-13 says "The Bureau upon approval of this Code shall immediately institute cancellation proceedings"
cite art240_before : art240 at 1986-10-13 says "Incumbent affiliates of existing federations or national unions may disaffiliate only"
cite art257_after : art257 at 1987-03-03 says "In any establishments where there is no certified bargaining agent"
cite art256_after : art256 at 1987-03-03 says "In organized establishments, when a petition questioning the majority status"

/-- On 1987-03-03 (EO 111) the second paragraph of 238 and of 240 is gone, 237-a has no text,
and 256 and 257 have the new text of Sec. 7 (printed there as Arts. 257 and 258). -/
theorem eo111_sec5 :
    (art238.at (date! 1987-03-02)).map (contains (text! "Bureau upon approval of this Code")) = some true ∧
    (art238.at (date! 1987-03-03)).map (contains (text! "Bureau upon approval of this Code")) = some false ∧
    (art240.at (date! 1987-03-02)).map (contains (text! "Incumbent affiliates")) = some true ∧
    (art240.at (date! 1987-03-03)).map (contains (text! "Incumbent affiliates")) = some false ∧
    (art237a.at (date! 1987-03-03)).isNone = true ∧
    (art257.history.map (·.law)).contains "eo111" = true ∧ (art256.history.map (·.law)).contains "eo111" = true ∧
    (art257.at (date! 2019-10-01)).isSome = true := by
  decide +kernel

/-! ## 6. PD 1391 raised the NLRC to ten members; the text does not say so -/

cite art213_1986 : art213 at 1986-01-26 says "composed of a chairman and two members representing the public, two members representing the workers, and two members representing the employers"
cite art213_two_divisions : art213 at 1986-01-26 says "The National Labor Relations Commission shall sit in two divisions"
cite art213_now : art213 at 2019-10-01 says "composed of a Chairman and twenty-three (23) members"

/-- PD 1391 is dated 1978-05-29. Art. 213 has the same text on that day as on 1986-10-12, the day
before EO 47 replaced it. -/
theorem art213_unchanged_by_pd1391 :
    art213.at (date! 1978-05-29) = art213.at (date! 1986-10-12) ∧
    (art213.history.map (·.law)) = ["pd442", "eo47", "eo252", "ra6715", "ra7700", "ra9347", "ra10741"] := by
  decide +kernel

/-! ## 7. BP 130 repeals an Art. 266 that this text does not hold -/

cite art265_balloting : art265 at 2019-10-01 says "In an effort to settle a strike, the Department of Labor and Management shall conduct a referendum by secret balloting on the improved offer of the employer"
cite art266_arrest : art266 at 2019-10-01 says "no union members or union organizers may be arrested or detained for union activities"

/-- Id 265 first has text on 1989-03-21 (RA 6715) and none before. BP 130 (1981-08-21) inserts 263 and
264 (its printed 264 and 265) and so has no article one place after them to repeal: id 266 is PD 823's
arrest and detention article, which BP 130 does not touch. -/
theorem art265_after_bp130 :
    (art265.history.map (·.law)) = ["ra6715"] ∧ (art265.at (date! 1989-03-20)).isNone = true ∧
    (art264.history.map (·.law)).head? = some "bp130" ∧ (art263.history.map (·.law)).head? = some "bp130" ∧
    (art266.history.map (·.law)) = ["pd823"] ∧
    lastHeading art266 = some "Requirement for arrest and detention." ∧
    lastHeading art265 = some "Improved offer balloting." := by
  decide +kernel

/-! ## 8. Lower-case ids are all repealed -/

/-- The ids whose last character is a lower-case letter. -/
def lowerIds : List Article :=
  PhLaw.labor.articles.filter fun a => (a.id.toList.getLast?.map Char.isLower) == some true

/-- 72 ids carry a lower-case suffix (`19-a`, `124-a`, `208-a`, `237-a`, `259-a` and so on); none has text on
2019-10-01. `208-a` was repealed on 1975-01-01 (PD 626), before `208-A` was inserted on 1978-05-01
(PD 1368), so the two ids that read as one key are never live together. -/
theorem lower_case_ids_repealed :
    lowerIds.length = 72 ∧ lowerIds.all (fun a => (a.at (date! 2019-10-01)).isNone) = true ∧
    (art208a.at (date! 1977-12-31)).isNone = true ∧ (art208A.at (date! 1978-05-01)).isSome = true := by
  decide +kernel

/-! ## 9. "Ministry" and "Minister" are still in the text -/

cite min15 : art15 at 2019-10-01 says "The regional offices of the Ministry of Labor shall have the original and exclusive jurisdiction"
cite min38 : art38 at 2019-10-01 says "The Ministry of Labor and Employment or any law enforcement officer"
cite min61 : art61 at 2019-10-01 says "approved by the Minister of Labor and Employment. The Ministry shall develop"
cite min263 : art263 at 2019-10-01 says "a notice of lockout with the Ministry at least 30 days"
cite min264 : art264 at 2019-10-01 says "obtained and reported to the Ministry"
cite min277 : art277 at 2019-10-01 says "Labor Relations System of the Ministry"
cite min283 : art283 at 2019-10-01 says "the workers and the Ministry of Labor and Employment at least one (1) month"
cite min35 : art35 at 2019-10-01 says "The Minister of Labor shall have the power to suspend or cancel"
cite min60 : art60 at 2019-10-01 says "approved by the Minister of Labor and Employment"
cite min272 : art272 at 2019-10-01 says "Upon the recommendation of the Minister of Labor and Employment"
cite min177 : art177 at 2019-10-01 says "duly approved by the Ministry of the Budget and Management"
cite dept128 : art128 at 2019-10-01 says "the Secretary of Labor and Employment or his duly authorized representative"
cite dept129 : art129 at 2019-10-01 says "Regional Director of the Department of Labor and Employment"

/-! ## 10. Arts. 15, 17 and 20 create bodies that EO 797 abolished -/

cite bes15 : art15 at 2019-10-01 says "The Bureau of Employment Services shall be primarily responsible for developing and monitoring a comprehensive employment program"
cite oedb17 : art17 at 2019-10-01 says "An Overseas Employment Development Board is hereby created"
cite nsb20 : art20 at 2019-10-01 says "A National Seamen Board is hereby created"
cite bodies295 : art295 at 2019-10-01 says "shall initially be funded out of the unprogrammed fund of the Department of Labor and the National Manpower and Youth Council"

/-- The last version of each of Arts. 15, 17 and 20 is PD 1691's (1980-05-01), two years before EO 797
(1982-05-01), and no later law edited them. -/
theorem bodies_last_version_before_eo797 :
    (art15.history.getLast?.map (·.date)) = some (date! 1980-05-01) ∧
    (art17.history.getLast?.map (·.date)) = some (date! 1980-05-01) ∧
    (art20.history.getLast?.map (·.date)) = some (date! 1980-05-01) ∧
    (art15.history.getLast?.map (·.law)) = some "pd1691" := by
  decide +kernel

/-! ## 11. Art. 94(c) lists the holidays of 1975 -/

cite art94_list : art94 at 2019-10-01 says "the ninth of April, the first of May the twelfth of June, the fourth of July, the thirtieth of November, the twenty-fifth and the thirtieth of December, and the day designated by law for holding a general election"

/-- Art. 94 has one version, PD 850 (1975-12-16); the list was never edited. -/
theorem art94_one_version :
    (art94.history.map (·.law)) = ["pd850"] ∧ (art94.history.map (·.date)) = [date! 1975-12-16] := by
  decide +kernel

/-! ## 12. Art. 167(dd) -/

cite art167_dd : art167 at 2019-10-01 says "For a member covered prior to January 1979, nineteen hundred seventy-five minus the calendar years of coverage"
cite art167_dd_second : art167 at 2019-10-01 says "For a member covered in or after January 1975, the number of calendar years"

/-- The words are PD 1641's (1980-01-01): the text of 1979-06-06 has no such paragraph. -/
theorem art167_dd_from_pd1641 :
    (art167.at (date! 1979-06-06)).map (contains (text! "prior to January 1979")) = some false ∧
    (art167.at (date! 1980-01-01)).map (contains (text! "prior to January 1979")) = some true := by
  decide +kernel

/-! ## 13. Art. 247 repeats a clause -/

cite art247_twice : art247 at 2019-10-01 says "During the pendency of such administrative proceeding referred to in the preceding paragraph. During the pendency of such administrative proceeding, the running"

/-- The doubled clause is in BP 70's version (1980-05-01), the first of Art. 247. -/
theorem art247_doubled_from_bp70 :
    (art247.history.map (·.law)) = ["bp70", "ra6715"] ∧
    (art247.at (date! 1980-05-01)).map (contains (text! "referred to in the preceding paragraph. During the pendency")) = some true := by
  decide +kernel

/-! ## 14. Art. 41 names Arts. 289 and 290 for the penalty -/

cite art41_names : art41 at 2019-10-01 says "shall be punished in accordance with the provision of Article 289 and 290 of the Labor Code"
cite art135_names : art135 at 2019-10-01 says "shall be penalized as provided in Articles 288 and 289 of this Code"

/-- The sentence of Art. 41 is PD 1412's (1978-06-09), the last version. Art. 288 is Penalties, 289 is
Who are liable and 290 is Offenses (prescription). -/
theorem art41_numbers :
    (art41.history.getLast?.map (·.law)) = some "pd1412" ∧
    lastHeading art288 = some "Penalties." ∧
    lastHeading art289 = some "Who are liable when committed by other than natural person." ∧
    lastHeading art290 = some "Offenses." := by
  decide +kernel

/-! ## 15. Art. 248 names paragraph (o) of Art. 242 -/

cite art248_now : art248 at 2019-10-01 says "the individual authorization required under Article 242, paragraph (o) of this Code"
cite art248_base : art248 at 1974-11-01 says "individual authorization required under Article 291, paragraph (o) of this Code"
cite art241_o : art241 at 2019-10-01 says "(o) Other than for mandatory activities under the Code, no special assessment, attorney's fees, negotiation fees or any other extraordinary fees may be checked off from any amount due an employee without an individual written authorization"

/-- Art. 242 (Rights of legitimate labor organizations, last written by RA 6715) has no paragraph (o).
Art. 248's last version is BP 130's (1981-08-21). -/
theorem art248_wrong_article :
    (art242.at (date! 2019-10-01)).map (contains (text! "(o)")) = some false ∧
    (art241.at (date! 2019-10-01)).map (contains (text! "(o)")) = some true ∧
    lastHeading art242 = some "Rights of legitimate labor organizations." ∧
    lastHeading art241 = some "Rights and conditions of membership in a labor organization." ∧
    (art242.history.getLast?.map (·.law)) = some "ra6715" ∧
    (art248.history.getLast?.map (·.law)) = some "bp130" := by
  decide +kernel

end PhLaw.Findings.LaborRefs
