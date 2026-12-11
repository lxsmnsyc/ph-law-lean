import PhLaw.Rpc
import PhLaw.Const
import PhLaw.Statutes.Act4103
import PhLaw.Statutes.Ra9344
import PhLaw.Statutes.Ra9346

/-!
# Fossils: text the outside laws and later amendments left behind

Each finding pairs the text of the Revised Penal Code on a date with the text of
another law. A `cite` fails to compile when its quote is absent on that date.
A theorem goes further than the quotes: it counts articles, or shows that no
amending law touched them.

"Today" is 2026-01-01. The latest version of the code is dated 2022-08-23.
-/

namespace PhLaw.Findings.Fossils
open PhLaw

/-! ## Helpers -/

/-- The law that made the version in force on `d`, if the article existed. -/
def lawAt (a : Article) (d : Date) : Option String :=
  a.history.foldl (fun acc (v : Version) => if v.date ≤ d then some v.law else acc) none

/-- Some version of `a` was made by `law`. -/
def editedBy (law : String) (a : Article) : Bool :=
  a.history.any (fun v => v.law == law)

/-- The text of `a` in force on `d` contains `q`. -/
def hasAt (a : Article) (d : Date) (q : Text) : Bool :=
  match a.at d with
  | none => false
  | some t => contains q t

/-! ## 1. Death in the code today, against RA 9346 Sec. 1 -/

cite ra9346_prohibits : ra9346.sec1 says "The imposition of the penalty of death is hereby prohibited"
cite ra9346_repeals_7659 : ra9346.sec1 says "Republic Act No. Seven Thousand Six Hundred Fifty-Nine (R.A. No. 7659), otherwise known as the Death Penalty Law"
cite ra9346_amended_accordingly : ra9346.sec1 says "insofar as they impose the death penalty are hereby repealed or amended accordingly"

cite art25_scale : rpc.art25 at 2026-01-01 says "Capital punishment:\nDeath."
cite art40_death : rpc.art40 at 2026-01-01 says "The death penalty, when it is not executed by reason of commutation or pardon"
cite art47_death : rpc.art47 at 2026-01-01 says "The death penalty shall be imposed in all cases in which it must be imposed under existing laws"
cite art70_scale : rpc.art70 at 2026-01-01 says "scale:\nDeath,\nReclusion perpetua"
cite art71_scale : rpc.art71 at 2026-01-01 says "1. Death,\n2. Reclusion perpetua"
cite art74_death : rpc.art74 at 2026-01-01 says "should be that of death, the same penalty"
cite art81_death : rpc.art81 at 2026-01-01 says "The death sentence shall be executed with preference to any other penalty"
cite art83_death : rpc.art83 at 2026-01-01 says "The death sentence shall not be inflicted upon a woman while she is pregnant"
cite art85_death : rpc.art85 at 2026-01-01 says "In no case shall the burial of the body of a person sentenced to death"
cite art90_death : rpc.art90 at 2026-01-01 says "Crimes punishable by death, reclusion perpetua or reclusion temporal"
cite art92_death : rpc.art92 at 2026-01-01 says "1. Death and reclusion perpetua, in twenty years"
cite art114_death : rpc.art114 at 2026-01-01 says "shall be punished by reclusion perpetua to death"
cite art120_death : rpc.art120 at 2026-01-01 says "the penalty of reclusion temporal to death"
cite art123_death : rpc.art123 at 2026-01-01 says "The penalty of reclusion perpetua to death shall be imposed"
cite art180_death : rpc.art180 at 2026-01-01 says "if the defendant in said case shall have been sentenced to death"
cite art211A_death : rpc.art211A at 2026-01-01 says "he shall suffer the penalty of death"
cite art246_death : rpc.art246 at 2026-01-01 says "shall be punished by the penalty of reclusion perpetua to death"
cite art248_death : rpc.art248 at 2026-01-01 says "shall be punished by reclusion perpetua, to death if committed"
cite art266B_death : rpc.art266B at 2026-01-01 says "homicide is committed, the penalty shall be death"
cite art267_death : rpc.art267 at 2026-01-01 says "The penalty shall be death penalty where the kidnapping or detention was committed"
cite art294_death : rpc.art294 at 2026-01-01 says "The penalty of reclusion perpetua to death, when by reason or on occasion of the robbery"
cite art320_death : rpc.art320 at 2026-01-01 says "the mandatory penalty of death shall be imposed"
cite art326A_death : rpc.art326A at 2026-01-01 says "the court shall impose the death penalty"

cite art9_capital : rpc.art9 at 2026-01-01 says "those to which the law attaches the capital punishment"
cite art82_execution : rpc.art82 at 2026-01-01 says "The court shall designate a working day for the execution"
cite art84_execution : rpc.art84 at 2026-01-01 says "The execution shall take place in the penitentiary of Bilibid"
cite art153_executed : rpc.art153 at 2026-01-01 says "the body of a person who has been legally executed"

/-- The 23 articles whose text today names death as a penalty. Each has a `cite`
above. The list came from a text search of the latest version for the phrases
"death penalty", "penalty of death", "death sentence", "to death",
"punishable by death", "penalty shall be death", "that of death" and "Death".
Lean does not prove that the search missed none.

Left out on purpose: Art. 9 ("the law attaches the capital punishment", a
definition), Arts. 82 and 84 (how a death sentence is carried out) and Art. 153
("has been legally executed"). They cite `art9_capital`, `art82_execution`,
`art84_execution` and `art153_executed` below. -/
def deathArticles : List Article := [
  rpc.art25, rpc.art40, rpc.art47, rpc.art70, rpc.art71, rpc.art74, rpc.art81,
  rpc.art83, rpc.art85, rpc.art90, rpc.art92, rpc.art114, rpc.art120, rpc.art123,
  rpc.art180, rpc.art211A, rpc.art246, rpc.art248, rpc.art266B, rpc.art267,
  rpc.art294, rpc.art320, rpc.art326A]

theorem death_in_force_count : deathArticles.length = 23 := by decide +kernel

theorem death_in_force_distinct :
    (deathArticles.map (fun a => a.id)).eraseDups.length = 23 := by decide +kernel

/-- RA 9346 edited no article. It prohibits death by its own command, so the code
still prints the penalty it no longer allows. -/
theorem ra9346_edits_no_article : rpc.articles.any (editedBy "ra9346") = false := by decide +kernel

/-! ## 2. Death from the Constitution (1987-02-02) to RA 7659 (1993-12-31) -/

cite const_takes_effect : const.art18.sec27 says "shall take effect immediately upon its ratification"
cite const_no_death : const.art3.sec19 says "Neither shall death penalty be imposed, unless, for compelling reasons involving heinous crimes, the Congress hereafter provides for it"
cite const_reduce : const.art3.sec19 says "Any death penalty already imposed shall be reduced to reclusion perpetua"

cite art25_in_1987 : rpc.art25 at 1987-02-02 says "Capital punishment:\nDeath."
cite art47_in_1987 : rpc.art47 at 1987-02-02 says "The death penalty shall be imposed in all cases in which it must be imposed under existing laws"
cite art248_in_1987 : rpc.art248 at 1987-02-02 says "shall be punished by reclusion temporal in its maximum period to death"
cite art248_in_1993 : rpc.art248 at 1993-12-30 says "shall be punished by reclusion temporal in its maximum period to death"
cite art211A_absent_1993 : rpc.art211A at 1993-12-30 is repealed
cite art47_ra7659 : rpc.art47 at 1993-12-31 says "except when the guilty person is below eighteen (18) years of age at the time of the commission of the crime"
cite art248_ra7659 : rpc.art248 at 1993-12-31 says "shall be punished by reclusion perpetua, to death if committed"

/-- The code has no amendment date strictly between the Constitution and RA 7659
other than these five. -/
theorem steps_between_const_and_ra7659 :
    (rpc.steps.filter (fun s => decide (date! 1987-02-02 ≤ s.date ∧ s.date < date! 1993-12-31))).map
      (fun s => s.date) = [date! 1987-06-10, date! 1987-06-15, date! 1987-07-28,
                           date! 1987-09-02, date! 1990-10-26] := by decide +kernel

/-- At the start, at each of those five dates and on the last day, Art. 25 still
lists death and Art. 47 still says the death penalty shall be imposed. Nothing in
the text removed the penalty between the Constitution and RA 7659. -/
theorem death_never_removed_from_text :
    [date! 1987-02-02, date! 1987-06-10, date! 1987-06-15, date! 1987-07-28,
     date! 1987-09-02, date! 1990-10-26, date! 1993-12-30].all
      (fun d => hasAt rpc.art25 d (text! "Capital punishment:\nDeath.") &&
        hasAt rpc.art47 d (text! "The death penalty shall be imposed in all cases in which it must be imposed under existing laws")) = true := by
  decide +kernel

/-- RA 7659 is the law that wrote the version of Art. 47 in force on 1993-12-31,
and not the one before it. -/
theorem ra7659_restores_death : lawAt rpc.art47 (date! 1993-12-31) = some "ra7659" ∧
    lawAt rpc.art47 (date! 1993-12-30) ≠ some "ra7659" := by decide +kernel

/-! ## 3. Age in Art. 12 against RA 9344 Sec. 6 -/

cite ra9344_fifteen_exempt : ra9344.sec6 says "A child fifteen (15) years of age or under at the time of the commission of the offense shall be exempt from criminal liability"
cite ra9344_above_fifteen : ra9344.sec6 says "A child above fifteen (15) years but below eighteen (18) years of age shall likewise be exempt from criminal liability"
cite ra9344_discernment : ra9344.sec6 says "unless he/she has acted with discernment, in which case, such child shall be subjected to the appropriate proceedings in accordance with this Act"
cite ra9344_civil_kept : ra9344.sec6 says "does not include exemption from civil liability, which shall be enforced in accordance with existing laws"
cite art12_under_nine : rpc.art12 at 2026-01-01 says "2. A person under nine years of age."
cite art12_nine_to_fifteen : rpc.art12 at 2026-01-01 says "3. A person over nine years of age and under fifteen, unless he has acted with discernment"
cite art13_mitigating : rpc.art13 at 2026-01-01 says "The following are mitigating circumstances:"
cite art13_minor : rpc.art13 at 2026-01-01 says "That the offender is under eighteen years of age or over seventy years"
cite art13_art80 : rpc.art13 at 2026-01-01 says "he shall be proceeded against in accordance with the provisions of article 80"
cite art68_art80 : rpc.art68 at 2026-01-01 says "paragraph next to the last of article 80 of this Code"
cite art80_repealed : rpc.art80 at 2026-01-01 is repealed
cite art68_fifteen_eighteen : rpc.art68 at 2026-01-01 says "Upon a person over fifteen and under eighteen years of age the penalty next lower than that prescribed by law shall be imposed"
cite art68_fifteen : rpc.art68 at 2026-01-01 says "Upon a person under fifteen but over nine years of age, who is not exempted from liability"
cite art101_nine_fifteen : rpc.art101 at 2026-01-01 says "by a person under nine years of age, or by one over nine but under fifteen years of age"

/-- Arts. 12, 13, 68 and 101 have one version each, from 1932. No law changed their ages. -/
theorem age_articles_never_amended :
    rpc.art12.history.length = 1 ∧ rpc.art13.history.length = 1 ∧
    rpc.art68.history.length = 1 ∧ rpc.art101.history.length = 1 := by
  decide +kernel

/-- None of the outside laws is a law that edits the code. -/
theorem outside_laws_edit_no_article :
    rpc.articles.any (fun a => editedBy "ra9344" a || editedBy "ra10630" a ||
      editedBy "ra9346" a || editedBy "act4103" a) = false := by decide +kernel

/-! ### Ages twelve in Arts. 342 and 343, sixteen in Art. 266-A -/

cite art342_twelve : rpc.art342 at 2026-01-01 says "if the female abducted be under twelve years of age"
cite art343_twelve : rpc.art343 at 2026-01-01 says "The abduction of a virgin over twelve and under eighteen years of age"
cite art266A_twelve_2022 : rpc.art266A at 2022-03-22 says "When the offended party is under twelve (12) years of age or is demented"
cite art266A_sixteen : rpc.art266A at 2026-01-01 says "When the offended party is under sixteen (16) years of age or is demented"

/-- Arts. 342 and 343 have one version each, from 1932. -/
theorem art342_343_never_amended : rpc.art342.history.length = 1 ∧ rpc.art343.history.length = 1 := by
  decide +kernel

/-! ## 4. Offices and places that no longer exist -/

-- "Philippine Islands": the old name of the country (a reading from outside the repo). The Constitution says "Philippine archipelago" and "the Philippines".
cite const_archipelago : const.art1.sec1 says "The national territory comprises the Philippine archipelago"
cite const_republic : const.art10.sec1 says "The territorial and political subdivisions of the Republic of the Philippines"
cite art2_islands_1932 : rpc.art2 at 1932-01-01 says "coin or currency note of the Philippine Islands"
cite art2_islands : rpc.art2 at 2026-01-01 says "coin or currency note of the Philippine Islands"
cite art116_islands : rpc.art116 at 2026-01-01 says "or the Government of the Philippine Islands"
cite art118_islands : rpc.art118 at 2026-01-01 says "liable to involve the Philippine Islands"
cite art127_islands : rpc.art127 at 2026-01-01 says "shall expel any person from the Philippine Islands"
cite art161_islands : rpc.art161 at 2026-01-01 says "forge the Great Seal of the Government of the Philippine Islands"
cite art196_islands : rpc.art196 at 2026-01-01 says "import into the Philippine Islands from any foreign place or port"
cite art203_islands : rpc.art203 at 2026-01-01 says "public functions in the Government of the Philippine Islands"

/-- Seven articles print "Philippine Islands" and none has changed since 1932. -/
theorem islands_articles_never_amended :
    [rpc.art2, rpc.art116, rpc.art118, rpc.art127, rpc.art161, rpc.art196, rpc.art203].all
      (fun a => decide (a.history.length = 1)) = true := by decide +kernel

-- "Insular": the Insular Government, an old name of the national government (a reading from outside the repo).
cite art222_insular_1932 : rpc.art222 at 1932-01-01 says "have charge of any Insular, provincial or municipal funds"
cite art222_insular : rpc.art222 at 2026-01-01 says "have charge of any Insular, provincial or municipal funds"
cite const_national_government : const.art10.sec1 says "provinces, cities, municipalities, and barangays"

theorem art222_never_amended : rpc.art222.history.length = 1 := by decide +kernel

-- "National Assembly": the phrase first appears in Art. 145 on 1938-04-22 (CA 264). The 1987 Constitution vests legislative power in Congress.
cite const_congress : const.art6.sec1 says "The legislative power shall be vested in the Congress of the Philippines"
cite art145_assembly_1938 : rpc.art145 at 1938-04-22 says "any member of the National Assembly"
cite art145_assembly : rpc.art145 at 2026-01-01 says "any member of the National Assembly"

/-- CA 264 wrote "National Assembly" into Art. 145 on 1938-04-22 and no later law
touched the article. The day before, the text did not have the words. -/
theorem art145_assembly_from_ca264 :
    lawAt rpc.art145 (date! 1938-04-22) = some "ca264" ∧
    lawAt rpc.art145 (date! 2026-01-01) = some "ca264" ∧
    hasAt rpc.art145 (date! 1938-04-21) (text! "National Assembly") = false := by decide +kernel

-- "United States": allegiance owed, a government to protect and a government whose property sedition may take. Outside the code, the Constitution speaks of "the Filipino people".
cite art116_allegiance : rpc.art116 at 2026-01-01 says "Every person owing allegiance to the United States"
cite art116_allegiance_1932 : rpc.art116 at 1932-01-01 says "Every person owing allegiance to the United States"
cite art307_army_1932 : rpc.art307 at 1932-01-01 says "forces of the United States Army"
cite art307_army : rpc.art307 at 2026-01-01 says "forces of the United States Army"
cite art139_us_1932 : rpc.art139 at 1932-01-01 says "or the Government of the United States"
cite art139_us : rpc.art139 at 2026-01-01 says "or the Government of the United States"
cite const_sovereign : const.art2.sec1 says "Sovereignty resides in the people"

-- "Court of First Instance": the trial court before the Regional Trial Courts.
cite art360_cfi : rpc.art360 at 2026-01-01 says "filed in the Court of First Instance of the City of Manila"
cite art360_cfi_1932 : rpc.art360 at 1932-01-01 says "with the Court of First Instance of the province wherein the libel was published"
/-- The wording of Art. 360 in force today is the one RA 4363 wrote. -/
theorem art360_text_is_ra4363 : lawAt rpc.art360 (date! 2026-01-01) = some "ra4363" := by decide +kernel

cite const_lower_courts : const.art8.sec1 says "in such lower courts as may be established by law"

-- "Director of Prisons": Art. 81 now says Director of the Bureau of Corrections, Arts. 84 and 85 do not.
cite art81_bucor : rpc.art81 at 2026-01-01 says "under the authority of the Director of the Bureau of Corrections"
cite art84_prisons : rpc.art84 at 2026-01-01 says "such persons as the Director of Prisons may authorized"
cite art85_prisons : rpc.art85 at 2026-01-01 says "the Director of Prisons shall order the burial of the body"

/-- RA 8177 wrote the text of Art. 81 in force today. -/
theorem art81_text_is_ra8177 : lawAt rpc.art81 (date! 2026-01-01) = some "ra8177" := by decide +kernel

/-- Arts. 84 and 85 were not touched after 1932. -/
theorem art84_85_never_amended : rpc.art84.history.length = 1 ∧ rpc.art85.history.length = 1 := by
  decide +kernel

/-! ## 5. RA 9346 Sec. 3 names the Indeterminate Sentence Law "Act No. 4180" -/

cite ra9346_wrong_number : ra9346.sec3 says "shall not be eligible for parole under Act No. 4180, otherwise known as the Indeterminate Sentence Law"
cite act4103_is_the_law : act4103.sec1 says "indeterminate sentence the maximum term of which"
cite act4103_board : act4103.sec3 says "Board of Pardons and Parole"

/-- No section of the law the repo holds as Act No. 4103 contains "4180". -/
theorem act4103_has_no_4180 :
    [act4103.sec1, act4103.sec2, act4103.sec3, act4103.sec4, act4103.sec5, act4103.sec6,
     act4103.sec7, act4103.sec8, act4103.sec9, act4103.sec10, act4103.sec11, act4103.sec12].all
      (fun p => !(contains (text! "4180") p.text)) = true := by decide +kernel

/-- RA 9346 Sec. 3 does contain "Act No. 4180". -/
theorem ra9346_sec3_has_4180 : ContainsIn ra9346.sec3 (text! "Act No. 4180") := by decide +kernel

/-! ## 6. Peso amounts older than RA 10951 -/

cite art59_pesos : rpc.art59 at 2026-01-01 says "a fine ranging from 200 to 500 pesos"
cite art195_pesos : rpc.art195 at 2026-01-01 says "a fine not exceeding two hundred pesos"
cite art196_pesos : rpc.art196 at 2026-01-01 says "a fine ranging from 200 to 2,000 pesos"
cite art198_pesos : rpc.art198 at 2026-01-01 says "a fine not exceeding 200 pesos"
cite art199_pesos : rpc.art199 at 2026-01-01 says "a fine not exceeding 200 pesos"
cite art272_pesos : rpc.art272 at 2026-01-01 says "a fine of not exceeding 10,000 pesos"
cite art273_pesos : rpc.art273 at 2026-01-01 says "a fine not exceeding 500 pesos"
cite art321_pesos : rpc.art321 at 2026-01-01 says "exceeds 6,000 pesos"
cite art322_pesos : rpc.art322 at 2026-01-01 says "when the damage caused does not exceed 50 pesos"
cite art323_pesos : rpc.art323 at 2026-01-01 says "does not exceed 25 pesos"

-- The same amounts in the 1930 text, in force from 1932-01-01. Art. 195 took its amounts from CA 235 on 1937-09-16.
cite art59_pesos_1932 : rpc.art59 at 1932-01-01 says "a fine ranging from 200 to 500 pesos"
cite art195_pesos_1937 : rpc.art195 at 1937-09-16 says "a fine not exceeding two hundred pesos"
cite art196_pesos_1932 : rpc.art196 at 1932-01-01 says "a fine ranging from 200 to 2,000 pesos"
cite art198_pesos_1932 : rpc.art198 at 1932-01-01 says "a fine not exceeding 200 pesos"
cite art199_pesos_1932 : rpc.art199 at 1932-01-01 says "a fine not exceeding 200 pesos"
cite art272_pesos_1932 : rpc.art272 at 1932-01-01 says "a fine of not exceeding 10,000 pesos"
cite art273_pesos_1932 : rpc.art273 at 1932-01-01 says "a fine not exceeding 500 pesos"
cite art321_pesos_1932 : rpc.art321 at 1932-01-01 says "exceeds 6,000 pesos"
cite art322_pesos_1932 : rpc.art322 at 1932-01-01 says "when the damage caused does not exceed 50 pesos"
cite art323_pesos_1932 : rpc.art323 at 1932-01-01 says "does not exceed 25 pesos"

def pesoArticles : List Article := [
  rpc.art59, rpc.art195, rpc.art196, rpc.art198, rpc.art199,
  rpc.art272, rpc.art273, rpc.art321, rpc.art322, rpc.art323]

/-- RA 10951 touched none of these ten articles. -/
theorem peso_articles_not_edited_by_ra10951 :
    pesoArticles.all (fun a => !(editedBy "ra10951" a)) = true := by decide +kernel

/-- Eight of them have the text of 1932 today. -/
theorem peso_articles_same_as_1932 :
    [rpc.art59, rpc.art196, rpc.art198, rpc.art199, rpc.art272, rpc.art273,
     rpc.art322, rpc.art323].all
      (fun a => decide (a.at (date! 1932-01-01) = a.at (date! 2026-01-01))) = true := by
  decide +kernel

/-- CA 235 wrote Art. 195 on 1937-09-16 and no later law touched it. -/
theorem art195_amounts_from_ca235 :
    lawAt rpc.art195 (date! 1937-09-16) = some "ca235" ∧
    lawAt rpc.art195 (date! 2026-01-01) = some "ca235" := by decide +kernel

end PhLaw.Findings.Fossils
