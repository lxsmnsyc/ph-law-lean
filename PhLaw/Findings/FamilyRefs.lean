import PhLaw.Family
import PhLaw.Civil
import PhLaw.Civil.Legitime
import PhLaw.Findings.CivilRefs

/-!
# Family Code references, conflicts and reading findings

The Family Code (EO 209, with EO 227 applied) is read as in force on 2013-06-15, the date of
its latest version (RA 10572). The Civil Code is read as in force on 2018-08-17, its latest
version. Both texts are in this repo, so a finding that sets one against the other quotes both
with a dated `cite`, and a changed text breaks the build.

A theorem is added where a finding claims more than the presence of a quote: the exact set of
Civil Code articles that no longer have text, the law that repealed each, the number of
versions of an article, or what the Civil Code model in `PhLaw.Civil.Legitime` computes.

Laws outside this repo (RA 8552, RA 9262, RA 11642, PD 603) cannot be quoted by a `cite`.
A finding names the law and its section in the statement, taken from the saved page in
`data/family/sources/`. Words of those laws in a statement are checked by hand against the
saved page, not by a `cite`; the `quotes` list holds only the Family Code and Civil Code side.

The findings describe wording only. None uses case law or says how a court would read a
provision.
-/

namespace PhLaw.Findings.FamilyRefs
open PhLaw
open PhLaw.Findings.CivilRefs (hasTextAt lawOf nth)

/-! ## Art. 249 names a repealed article -/

cite art249_names : family.art249 at 2013-06-15 says "Petitions filed under Articles 223, 225 and 235 of this Code"
cite art235_before : family.art235 at 1989-12-17 says "emancipation by recorded agreement"
cite art235_after : family.art235 at 1989-12-18 is repealed
cite art223_now : family.art223 at 2013-06-15 says "may petition the proper court of the place where the child resides"
cite art225_now : family.art225 at 2013-06-15 says "A verified petition for approval of the bond"

/-- Art. 249 was never edited, so it still names Art. 235; Art. 235 has two versions (1988
text, RA 6809's repeal) and none on 2013-06-15; Arts. 223 and 225 have text then. -/
theorem art249_names_repealed :
    family.art249.history.length = 1 ∧ family.art235.history.length = 2 ∧
    (family.art235.at (date! 2013-06-15)).isNone = true ∧
    (family.art223.at (date! 2013-06-15)).isSome = true ∧
    (family.art225.at (date! 2013-06-15)).isSome = true := by
  decide +kernel

/-! ## Art. 254 and the Civil Code titles it repeals -/

cite art254_titles : family.art254 at 2013-06-15 says "Titles III, IV, V, VI, VIII, IX, XI, and XV of Book 1 of Republic Act No. 386"
cite art254_pd603 : family.art254 at 2013-06-15 says "Articles 17, 18, 19, 27, 28, 29, 30, 31, 39, 40, 41, and 42 of Presidential Decree No. 603"
cite art254_inconsistent : family.art254 at 2013-06-15 says "all laws, decrees, executive orders, proclamations, rules and regulations, or parts thereof, inconsistent herewith are hereby repealed"

/-- Articles of the eight Titles of Book I that Art. 254 names: Title III to VI (Arts. 52 to
215), VIII and IX (255 to 304), XI (311 to 355) and XV (397 to 406), by the groups of
`data/civil/instrument.json`. -/
def inNamedTitles (n : Nat) : Bool :=
  (52 ≤ n && n ≤ 215) || (255 ≤ n && n ≤ 304) || (311 ≤ n && n ≤ 355) || (397 ≤ n && n ≤ 406)

/-- The law that took the text of Civil Code article `n` away: PD 603 for Arts. 334 to 348
(1975-06-10), EO 209 for the rest of the named Titles (1988-08-03). -/
def repealingLaw (n : Nat) : String :=
  if 334 ≤ n && n ≤ 348 then "pd603" else "eo209"

/-- Of Civil Code Arts. 1 to 413 (Book I), exactly those in the eight Titles have no text on
2018-08-17. Each of them had text on 1950-08-30 and its last version was written by
`repealingLaw`. Every other Book I article has text on 2018-08-17. -/
theorem art254_titles_match_civil :
    (List.range 413).all (fun i =>
      let n := i + 1
      (hasTextAt (date! 2018-08-17) n == !inNamedTitles n) &&
      (!inNamedTitles n || (hasTextAt (date! 1950-08-30) n &&
        lawOf n (date! 2018-08-17) == some (repealingLaw n)))) = true := by
  decide +kernel

/-! ## Titles of Book I that Art. 254 does not name -/

cite fc_family_home : family.art152 at 2013-06-15 says "The family home, constituted jointly by the husband and the wife or by an unmarried head of a family, is the dwelling house where they and their family reside"
cite fc_family_home_old : family.art162 at 2013-06-15 says "shall also govern existing family residences insofar as said provisions are applicable"
cite cc_family_home : civil.art224 at 2018-08-17 says "The family home may be established judicially or extrajudicially."
cite cc_family_home_extra : civil.art240 at 2018-08-17 says "The family home may be extrajudicially constituted by recording in the Registry of Property"
cite cc_family_council : civil.art252 at 2018-08-17 says "may, upon application of any member of the family, a relative, or a friend, appoint a family council"

/-! ## Art. 176 against Civil Code Arts. 895 and 287 -/

cite fc176_now : family.art176 at 2013-06-15 says "The legitime of each illegitimate child shall consist of one-half of the legitime of a legitimate child."
cite fc176_1988 : family.art176 at 1988-08-03 says "Except for this modification, all other provisions in the Civil Code governing successional rights shall remain in force."
cite fc176_2003 : family.art176 at 2004-03-18 says "Except for this modification, all other provisions in the Civil Code governing successional rights shall remain in force."
cite fc176_2004 : family.art176 at 2004-03-19 says "may use the surname of their father"
cite cc895_par1 : civil.art895 at 2018-08-17 says "shall consist of one-half of the legitime of each of the legitimate children or descendants."
cite cc895_par2 : civil.art895 at 2018-08-17 says "shall be equal in every case to four-fifths of the legitime of an acknowledged natural child."
cite cc287_1988 : civil.art287 at 1988-08-02 says "Illegitimate children other than natural in accordance with article 269"
cite cc287_repealed : civil.art287 at 1988-08-03 is repealed
cite cc887_5 : civil.art887 at 2018-08-17 says "(5) Other illegitimate children referred to in article 287."

open PhLaw.Civil.Legitime in
/-- The repo's Civil Code model, which follows Art. 895: with two legitimate children and one
illegitimate child who is not a natural child, the illegitimate child's legitime is 1/10 of
the estate, which is four-fifths of the 1/8 of a natural child. One-half of a legitimate
child's 1/4, as Art. 176 says, would be 1/8. -/
theorem civil_model_spurious_not_half :
    (legitimes ⟨2, false, false, 0, 1⟩).eachLegit ≈ ⟨1, 4⟩ ∧
    (legitimes ⟨2, false, false, 0, 1⟩).eachSpurious ≈ ⟨1, 10⟩ ∧
    ¬ ((legitimes ⟨2, false, false, 0, 1⟩).eachSpurious ≈ ⟨1, 8⟩) ∧
    (legitimes ⟨2, false, false, 1, 0⟩).eachNatural ≈ ⟨1, 8⟩ := by
  decide +kernel

/-- Art. 895 was never edited. Art. 176 has two versions, the 1988 text and RA 9255's, so its
history shows the sentence on the Civil Code going away. -/
theorem art895_never_edited_art176_edited :
    civil.art895.history.length = 1 ∧ family.art176.history.length = 2 := by
  decide +kernel

/-! ## Art. 176 and the Civil Code surname articles -/

cite cc366 : civil.art366 at 2018-08-17 says "If recognized by only one of the parents, a natural child shall employ the surname of the recognizing parent."
cite cc368 : civil.art368 at 2018-08-17 says "Illegitimate children referred to in article 287 shall bear the surname of the mother."
cite fc176_mother : family.art176 at 2013-06-15 says "Illegitimate children shall use the surname and shall be under the parental authority of their mother"
cite fc176_father : family.art176 at 2013-06-15 says "illegitimate children may use the surname of their father if their filiation has been expressly recognized by the father"

/-! ## Age of majority -/

cite fc234 : family.art234 at 2013-06-15 says "majority commences at the age of eighteen years"
cite fc5 : family.art5 at 2013-06-15 says "Any male or female of the age of eighteen years or upwards"
cite fc11 : family.art11 at 2013-06-15 says "is under the age of twenty-one years"
cite fc14 : family.art14 at 2013-06-15 says "are between the ages of eighteen and twenty-one"
cite fc15 : family.art15 at 2013-06-15 says "between the age of twenty-one and twenty-five"
cite fc45 : family.art45 at 2013-06-15 says "eighteen years of age or over but below twenty-one"
cite fc47 : family.art47 at 2013-06-15 says "within five years after attaining the age of twenty-one"
cite fc216 : family.art216 at 2013-06-15 says "(2) The oldest brother or sister, over twenty-one years of age"
cite fc236_consent : family.art236 at 2013-06-15 says "Contracting marriage shall require parental consent until the age of twenty-one."
cite fc236_wards : family.art236 at 2013-06-15 says "below twenty-one years of age mentioned in the second and third paragraphs of Article 2180 of the Civil Code."
cite cc2180 : civil.art2180 at 2018-08-17 says "The father and, in case of his death or incapacity, the mother, are responsible for the damages caused by the minor children who live in their company."

/-! ## Art. 26: "Filipino spouse" -/

cite fc26_now : family.art26 at 2013-06-15 says "the Filipino spouse shall have capacity to remarry under Philippine law"
cite fc26_base : family.art26 at 1988-08-03 says "36, 37 and 38."

/-! ## Art. 73: the printed conjunction -/

cite fc73_1988 : family.art73 at 2013-06-14 says "(1) The objection is proper; and"
cite fc73_now : family.art73 at 2013-06-15 says "(1) The objection is proper, and"

/-! ## Art. 103 against Art. 130 -/

cite fc103 : family.art103 at 2013-06-15 says "either judicially or extra-judicially within one year from the death of the deceased spouse"
cite fc130 : family.art130 at 2013-06-15 says "either judicially or extra-judicially within six months from the death of the deceased spouse"
cite fc103_void : family.art103 at 2013-06-15 says "If upon the lapse of the said period, no liquidation is made"
cite fc130_void : family.art130 at 2013-06-15 says "If upon the lapse of the six-month period no liquidation is made"

/-! ## Adoption: Arts. 183 to 193 -/

cite fc183 : family.art183 at 2013-06-15 says "Only minors may be adopted"
cite fc191 : family.art191 at 2013-06-15 says "the adoption may be judicially rescinded upon petition of any person authorized by the court"
cite fc192 : family.art192 at 2013-06-15 says "The adopters may petition the court for the judicial rescission of the adoption"
cite fc190 : family.art190 at 2013-06-15 says "Legal or intestate succession to the estate of the adopted shall be governed by the following rules"

/-- No law edited Arts. 183 to 193: each has the one version of 1988-08-03. -/
theorem adoption_articles_never_edited :
    [family.art183, family.art184, family.art185, family.art186, family.art187, family.art188,
     family.art189, family.art190, family.art191, family.art192, family.art193].all
      (fun a => a.history.length == 1) = true := by
  decide +kernel

/-! ## RA 9262 Sec. 19 and Art. 58 -/

cite fc58 : family.art58 at 2013-06-15 says "An action for legal separation shall in no case be tried before six months shall have elapsed since the filing of the petition."

/-! ## References from the Family Code to Civil Code articles that stand -/

cite fc41 : family.art41 at 2013-06-15 says "the provisions of Article 391 of the Civil Code"
cite cc391 : civil.art391 at 2018-08-17 says "danger of death"
cite fc174 : family.art174 at 2013-06-15 says "in conformity with the provisions of the Civil Code on Surnames"
cite fc219 : family.art219 at 2013-06-15 says "the provisions of the Civil Code on quasi-delicts"
cite fc86 : family.art86 at 2013-06-15 says "the Civil Code on donations in general"
cite fc83 : family.art83 at 2013-06-15 says "Title III of Book III of the Civil Code"

/-- The Civil Code articles the Family Code names by number have text on 2018-08-17: Art. 391
(Art. 41), Art. 2180 (Arts. 219 and 236), Arts. 364 to 380, the Title on Surnames (Art. 174),
Arts. 725 to 773, Title III of Book III on donations (Arts. 83 and 86), and Arts. 2176 to 2194
on quasi-delicts (Art. 219). -/
theorem civil_targets_have_text :
    [391, 2180].all (fun n => hasTextAt (date! 2018-08-17) n) = true ∧
    (List.range' 364 17).all (fun n => hasTextAt (date! 2018-08-17) n) = true ∧
    (List.range' 725 49).all (fun n => hasTextAt (date! 2018-08-17) n) = true ∧
    (List.range' 2176 19).all (fun n => hasTextAt (date! 2018-08-17) n) = true := by
  decide +kernel

end PhLaw.Findings.FamilyRefs
