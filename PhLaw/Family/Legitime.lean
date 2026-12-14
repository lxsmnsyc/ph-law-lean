import PhLaw.Family
import PhLaw.Civil
import PhLaw.Civil.Legitime

/-!
# Legitimes under the Family Code: Art. 176 read with Civil Code Arts. 887 to 901

The contract is `docs/roadmaps/v1/contracts/family-legitime-model.md`. The model sits beside
`PhLaw.Civil.Legitime`, which follows the Civil Code text alone. Here there is one class of
illegitimate children, because Art. 176 as in force today (RA 9255) gives "each illegitimate
child" one-half of a legitimate child's legitime and draws no line between natural and other
illegitimate children. Every illegitimate child therefore stands where the Civil Code puts a
natural child, and `legitimes` is the Civil model's result for `toCivil`.

Reading: RA 9255 dropped Art. 176's 1988 sentence that kept "all other provisions in the Civil
Code governing successional rights" in force. The Civil Code articles are unrepealed in the
repo's text, so the model keeps them. That is a reading, not something Art. 176 says.

Left out, as in the contract: dates before today's law, an illegitimate decedent (Art. 903),
intestate shares, collation, disinheritance, reserva troncal and money values.
-/

namespace PhLaw.Family.Legitime
open PhLaw
open PhLaw.Civil.Legitime (Frac)

/-! ## Types -/

/-- Who survives the testator. Art. 176 has one class of illegitimate children.
Adopted children count in `legit` (RA 8552 Sec. 18, RA 11642 Sec. 41 as read in family-refs). -/
structure Survivors where
  /-- Legitimate children and descendants. -/
  legit      : Nat
  /-- Legitimate parents or ascendants; ignored when `legit > 0`. -/
  ascendants : Bool
  spouse     : Bool
  /-- Illegitimate children, one class (Family Code Art. 176). -/
  illegit    : Nat
  deriving DecidableEq

/-- The legitime of each heir of each class and the free portion. A class with no heir has
legitime `0/1`. -/
structure Legitimes where
  eachLegit    : Frac
  ascendants   : Frac
  spouse       : Frac
  eachIllegit  : Frac
  free         : Frac
  /-- Civil Code Art. 895 par. 3 cut the illegitimate children's legitimes. -/
  reduced      : Bool
  /-- Civil Code articles as `"888"`, Family Code ones as `"FC 176"`. -/
  articles     : List String
  deriving DecidableEq, Repr

/-- The Civil Code model's survivors with every illegitimate child counted as natural. -/
def toCivil (s : Survivors) : PhLaw.Civil.Legitime.Survivors :=
  ⟨s.legit, s.ascendants, s.spouse, s.illegit, 0⟩

/-! ## The text -/

cite fc176_text : family.art176 at 2013-06-15 says "The legitime of each illegitimate child shall consist of one-half of the legitime of a legitimate child."

-- The Civil Code articles the model keeps, quoted as the Civil model quotes them.
cite c887 : civil.art887 at 2018-08-17 says "Compulsory heirs mentioned in Nos. 3, 4, and 5 are not excluded by those in Nos. 1 and 2; neither do they exclude one another."
cite c888 : civil.art888 at 2018-08-17 says "The legitime of legitimate children and descendants consists of one-half of the hereditary estate"
cite c889 : civil.art889 at 2018-08-17 says "The legitime of legitimate parents or ascendants consists of one-half of the hereditary estates of their children and descendants."
cite c892 : civil.art892 at 2018-08-17 says "If only one legitimate child or descendant of the deceased survives, the widow or widower shall be entitled to one-fourth of the hereditary estate."
cite c893 : civil.art893 at 2018-08-17 says "If the testator leaves no legitimate descendants, but leaves legitimate ascendants, the surviving spouse shall have a right to one-fourth of the hereditary estate."
cite c894 : civil.art894 at 2018-08-17 says "If the testator leaves illegitimate children, the surviving spouse shall be entitled to one-third of the hereditary estate of the deceased and the illegitimate children to another third."
cite c895 : civil.art895 at 2018-08-17 says "provided that in no case shall the total legitime of such illegitimate children exceed that free portion, and that the legitime of the surviving spouse must first be fully satisfied."
cite c896 : civil.art896 at 2018-08-17 says "Illegitimate children who may survive with legitimate parents or ascendants of the deceased shall be entitled to one-fourth of the hereditary estate"
cite c897 : civil.art897 at 2018-08-17 says "such surviving spouse shall be entitled to a portion equal to the legitime of each of the legitimate children"
cite c898 : civil.art898 at 2018-08-17 says "the share of the surviving spouse shall be the same as that provided in the preceding article."
cite c899 : civil.art899 at 2018-08-17 says "such surviving spouse shall be entitled to one-eighth of the hereditary estate of the deceased"
cite c900 : civil.art900 at 2018-08-17 says "If the only survivor is the widow or widower, she or he shall be entitled to one-half of the hereditary estate of the deceased spouse"
cite c901 : civil.art901 at 2018-08-17 says "such illegitimate children shall have a right to one-half of the hereditary estate of the deceased."

/-! ## The function -/

/-- The legitimes of a legitimate decedent's compulsory heirs: the Civil model's result for
`toCivil s`, with `eachNatural` as `eachIllegit`. `"FC 176"` is added to the articles when an
illegitimate child survives, after the Civil Code articles. -/
def legitimes (s : Survivors) : Legitimes :=
  let c := PhLaw.Civil.Legitime.legitimes (toCivil s)
  { eachLegit   := c.eachLegit
    ascendants  := c.ascendants
    spouse      := c.spouse
    eachIllegit := c.eachNatural
    free        := c.free
    reduced     := c.reduced
    articles    := c.articles ++ (if s.illegit = 0 then [] else ["FC 176"]) }

/-- The legitimes of all heirs together, with the head counts of `s`. -/
def total (s : Survivors) (l : Legitimes) : Frac :=
  PhLaw.Civil.Legitime.total (toCivil s)
    { eachLegit := l.eachLegit, ascendants := l.ascendants, spouse := l.spouse
      eachNatural := l.eachIllegit, eachSpurious := ⟨0, 1⟩, free := l.free
      reduced := l.reduced, articles := l.articles }

/-! ## Properties -/

/-- `legitimes s` matches the Civil model on `toCivil s`, field by field. For all counts. -/
theorem agrees_with_civil (s : Survivors) :
    (legitimes s).eachLegit = (PhLaw.Civil.Legitime.legitimes (toCivil s)).eachLegit ∧
    (legitimes s).ascendants = (PhLaw.Civil.Legitime.legitimes (toCivil s)).ascendants ∧
    (legitimes s).spouse = (PhLaw.Civil.Legitime.legitimes (toCivil s)).spouse ∧
    (legitimes s).eachIllegit = (PhLaw.Civil.Legitime.legitimes (toCivil s)).eachNatural ∧
    (legitimes s).free = (PhLaw.Civil.Legitime.legitimes (toCivil s)).free ∧
    (legitimes s).reduced = (PhLaw.Civil.Legitime.legitimes (toCivil s)).reduced ∧
    (legitimes s).articles = (PhLaw.Civil.Legitime.legitimes (toCivil s)).articles ++
      (if s.illegit = 0 then [] else ["FC 176"]) :=
  ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

/-- The same total as the Civil model gives for `toCivil s`: no other class is counted. -/
theorem total_eq_civil (s : Survivors) :
    total s (legitimes s) =
      PhLaw.Civil.Legitime.total (toCivil s) (PhLaw.Civil.Legitime.legitimes (toCivil s)) := rfl

/-- The legitimes of all heirs never exceed the whole estate. Bound: up to 20 legitimate and 20
illegitimate children, as in the Civil model, from which it follows. -/
theorem total_le_one (s : Survivors) (hl : s.legit ≤ 20) (hi : s.illegit ≤ 20) :
    total s (legitimes s) ≤ ⟨1, 1⟩ := by
  rw [total_eq_civil]
  exact PhLaw.Civil.Legitime.total_le_one (toCivil s) hl hi (Nat.zero_le _)

/-- `free + total = 1` exactly, by cross-multiplication. Bound: as `total_le_one`. -/
theorem free_eq (s : Survivors) (hl : s.legit ≤ 20) (hi : s.illegit ≤ 20) :
    (legitimes s).free.num * (total s (legitimes s)).den +
      (total s (legitimes s)).num * (legitimes s).free.den =
    (legitimes s).free.den * (total s (legitimes s)).den := by
  rw [total_eq_civil]
  exact PhLaw.Civil.Legitime.free_eq (toCivil s) hl hi (Nat.zero_le _)

/-- When Art. 895 par. 3 cuts, the spouse's legitime is what it would be with no illegitimate
child at all. For all counts. -/
theorem spouse_first (s : Survivors) (h : (legitimes s).reduced = true) :
    (legitimes s).spouse = (legitimes { s with illegit := 0 }).spouse :=
  PhLaw.Civil.Legitime.spouse_first (toCivil s) h

/-- With a legitimate child and no cut, each illegitimate child gets exactly one-half of a
legitimate child's legitime (Art. 176). An illegitimate child must survive, else the share is
zero. For all counts. -/
theorem illegit_half_legit (s : Survivors) (hl : s.legit ≠ 0) (hi : s.illegit ≠ 0)
    (h : (legitimes s).reduced = false) :
    (legitimes s).eachIllegit ≈
      ⟨(legitimes s).eachLegit.num, 2 * (legitimes s).eachLegit.den⟩ :=
  (PhLaw.Civil.Legitime.natural_vs_legit (toCivil s) hl h).1 hi

/-! ### What Art. 176 changes against the Civil model -/

/-- `p` for every combination of up to `n` legitimate and `n` illegitimate children, with and
without ascendants and spouse. -/
private def scan (n : Nat) (p : Survivors → Bool) : Bool :=
  (List.range (n + 1)).all fun l => (List.range (n + 1)).all fun i =>
    p ⟨l, true, true, i⟩ && p ⟨l, true, false, i⟩ &&
    p ⟨l, false, true, i⟩ && p ⟨l, false, false, i⟩

private theorem scan_spec {n : Nat} {p : Survivors → Bool} (h : scan n p = true)
    (s : Survivors) (hl : s.legit ≤ n) (hi : s.illegit ≤ n) : p s = true := by
  simp only [scan, List.all_eq_true, List.mem_range, Bool.and_eq_true] at h
  have := h s.legit (by omega) s.illegit (by omega)
  cases s with
  | mk l a sp i => cases a <;> cases sp <;> simp_all

/-- The Civil model's result when every illegitimate child is counted as an other illegitimate
child. -/
private def asSpurious (s : Survivors) : PhLaw.Civil.Legitime.Survivors :=
  ⟨s.legit, s.ascendants, s.spouse, 0, s.illegit⟩

private theorem spurious_gains_check :
    scan 10 (fun s => (legitimes s).reduced ||
      decide ((legitimes s).eachIllegit ≈
        if s.legit = 0 then (PhLaw.Civil.Legitime.legitimes (asSpurious s)).eachSpurious
        else ⟨5 * (PhLaw.Civil.Legitime.legitimes (asSpurious s)).eachSpurious.num,
              4 * (PhLaw.Civil.Legitime.legitimes (asSpurious s)).eachSpurious.den⟩)) = true := by
  decide +kernel

private theorem spurious_check (s : Survivors) (hl : s.legit ≤ 10) (hi : s.illegit ≤ 10)
    (h : (legitimes s).reduced = false) :
    (legitimes s).eachIllegit ≈
      if s.legit = 0 then (PhLaw.Civil.Legitime.legitimes (asSpurious s)).eachSpurious
      else ⟨5 * (PhLaw.Civil.Legitime.legitimes (asSpurious s)).eachSpurious.num,
            4 * (PhLaw.Civil.Legitime.legitimes (asSpurious s)).eachSpurious.den⟩ := by
  have hb := scan_spec spurious_gains_check s hl hi
  simpa only [h, Bool.false_or, decide_eq_true_eq] using hb

/-- Where a legitimate child survives, the Civil model gives an other illegitimate child a share
and Art. 176 makes no cut, Art. 176 gives that child exactly 5/4 of it: one-half of a legitimate
child's legitime in place of four-fifths of a natural child's. The smallest case is two
legitimate children and one illegitimate child, 1/8 against 1/10. Bound: up to 10 legitimate and
10 illegitimate children (`decide +kernel`). The contract says "every combination"; without a
legitimate child the gain is nil (`spurious_same_without_legit`). See the change request. -/
theorem spurious_gains (s : Survivors) (hl : s.legit ≤ 10) (hi : s.illegit ≤ 10)
    (h : (legitimes s).reduced = false) (h0 : s.legit ≠ 0) :
    (legitimes s).eachIllegit ≈
      ⟨5 * (PhLaw.Civil.Legitime.legitimes
              ⟨s.legit, s.ascendants, s.spouse, 0, s.illegit⟩).eachSpurious.num,
       4 * (PhLaw.Civil.Legitime.legitimes
              ⟨s.legit, s.ascendants, s.spouse, 0, s.illegit⟩).eachSpurious.den⟩ := by
  have := spurious_check s hl hi h
  split at this
  · exact absurd ‹_› h0
  · exact this

/-- With no legitimate child the class total of Arts. 894, 896, 899 and 901 is split equally per
head, so a child who is the only class of illegitimate child gets the same under Art. 176 as an
other illegitimate child gets in the Civil model. Bound: as `spurious_gains`. -/
theorem spurious_same_without_legit (s : Survivors) (hl : s.legit ≤ 10) (hi : s.illegit ≤ 10)
    (h : (legitimes s).reduced = false) (h0 : s.legit = 0) :
    (legitimes s).eachIllegit ≈
      (PhLaw.Civil.Legitime.legitimes
        ⟨s.legit, s.ascendants, s.spouse, 0, s.illegit⟩).eachSpurious := by
  have := spurious_check s hl hi h
  split at this
  · exact this
  · exact absurd h0 ‹_›

end PhLaw.Family.Legitime
