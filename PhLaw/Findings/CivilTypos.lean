import PhLaw.Civil

/-!
# Typos in the Civil Code and the date it took effect

Three public copies of the Code were compared word by word: Lawphil, The Corpus Juris and
the Supreme Court E-Library. A word is fixed in `data/civil/corrections.json` only when two
other copies print it. Each typo below is printed by two copies and corrected by one, or
by none, so each is a finding about the printed text. Each statement says which copy
prints which word.

A `cite` proves the quote is in the article on a date. Every typo finding quotes the 1950
text and the text of 2018-08-17, and the Code's edits since 1950 touch only Arts. 2 and
1146 (see `PhLaw.Findings.CivilRefs.only_2_and_1146_edited`).

The findings describe wording only. None uses case law.
-/

namespace PhLaw.Findings.CivilTypos
open PhLaw

/-! ## Art. 534: "On who" -/

cite art534_1950 : civil.art534 at 1950-08-30 says "On who succeeds by hereditary title"
cite art534_now : civil.art534 at 2018-08-17 says "On who succeeds by hereditary title"

/-! ## Art. 717: "article" for "artifice" -/

cite art717_1950 : civil.art717 at 1950-08-30 says "enticed by some article or fraud"
cite art717_now : civil.art717 at 2018-08-17 says "enticed by some article or fraud"

/-! ## Art. 1460: "physical segregated" -/

cite art1460_1950 : civil.art1460 at 1950-08-30 says "particularly designated or physical segregated from all others of the same class"
cite art1460_now : civil.art1460 at 2018-08-17 says "particularly designated or physical segregated from all others of the same class"

/-! ## Art. 1841: "as provided article 1840" -/

cite art1841_1950 : civil.art1841 at 1950-08-30 says "as provided article 1840, third paragraph."
cite art1841_now : civil.art1841 at 2018-08-17 says "as provided article 1840, third paragraph."

/-! ## Art. 1865(3): "amended certified" -/

cite art1865_1950 : civil.art1865 at 1950-08-30 says "the amended certified shall thereafter be for all purposes the certificate"
cite art1865_now : civil.art1865 at 2018-08-17 says "the amended certified shall thereafter be for all purposes the certificate"

/-! ## Art. 1146(1): "Upon injury" -/

cite art1146_before : civil.art1146 at 1980-12-23 says "(1) Upon an injury to the rights of the plaintiff;"
cite art1146_after : civil.art1146 at 1980-12-24 says "(1) Upon injury to the rights of the plaintiff;"
cite art1146_now : civil.art1146 at 2018-08-17 says "(1) Upon injury to the rights of the plaintiff;"

/-! ## Art. 1810(3): no final period -/

cite art1810_1950 : civil.art1810 at 1950-08-30 says "(3) His right to participate in the management"
cite art1810_now : civil.art1810 at 2018-08-17 says "(3) His right to participate in the management"

/-- Item (3) of Art. 1810 has no period on either date. -/
theorem art1810_no_period :
    ¬ ContainsAt civil.art1810 (date! 1950-08-30) (text! "participate in the management.") ∧
    ¬ ContainsAt civil.art1810 (date! 2018-08-17) (text! "participate in the management.") := by
  decide +kernel

/-! ## Art. 2: the date the Code took effect -/

cite art2_1950 : civil.art2 at 1950-08-30 says "This Code shall take effect one year after such publication."
cite art2_1950_first : civil.art2 at 1950-08-30 says "Laws shall take effect after fifteen days following the completion of their publication in the Official Gazette"
cite art2_now : civil.art2 at 2018-08-17 says "This Code shall take effect one year after such publication."

end PhLaw.Findings.CivilTypos
