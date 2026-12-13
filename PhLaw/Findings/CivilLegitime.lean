import PhLaw.Civil.Legitime

/-!
# Why Art. 895 par. 3 cuts: legitimes that would exceed the estate

`PhLaw.Civil.Legitime.legitimes` applies the cut of Art. 895 par. 3. This module computes the
shares with that cut left out, from the same function's legitimate-child and spouse shares and
the ratios of Art. 895 pars. 1 and 2, and shows where they would exceed the whole estate.

The finding describes the wording of the Civil Code as printed on 2018-08-17. It does not use
the Family Code, which changed the illegitimate children's shares (Family Code Art. 176).
-/

namespace PhLaw.Findings.CivilLegitime
open PhLaw PhLaw.Civil.Legitime

cite half888 : civil.art888 at 2018-08-17 says "The legitime of legitimate children and descendants consists of one-half of the hereditary estate"
cite quarter892 : civil.art892 at 2018-08-17 says "If only one legitimate child or descendant of the deceased survives, the widow or widower shall be entitled to one-fourth of the hereditary estate."
cite natural895 : civil.art895 at 2018-08-17 says "The legitime of each of the acknowledged natural children and each of the natural children by legal fiction shall consist of one-half of the legitime of each of the legitimate children or descendants."
cite spurious895 : civil.art895 at 2018-08-17 says "shall be equal in every case to four-fifths of the legitime of an acknowledged natural child."
cite cut895 : civil.art895 at 2018-08-17 says "provided that in no case shall the total legitime of such illegitimate children exceed that free portion, and that the legitime of the surviving spouse must first be fully satisfied."

/-- The legitimes of all heirs with Art. 895 par. 3 left out, when legitimate children
survive: `legit` times each legitimate child's legitime `e`, the spouse's `sp`, `natural` times
`e / 2` (par. 1) and `spurious` times `e / 2 * 4 / 5` (par. 2), over one denominator. -/
private def uncut (s : Survivors) : Frac :=
  let e := (legitimes s).eachLegit
  let sp := (legitimes s).spouse
  ⟨sp.den * e.num * (10 * s.legit + 5 * s.natural + 4 * s.spurious) + 10 * e.den * sp.num,
   10 * e.den * sp.den⟩

/-- One legitimate child, the spouse and two acknowledged natural children. -/
def fourHeirs : Survivors := ⟨1, false, true, 2, 0⟩

/-- Without Art. 895 par. 3, the four heirs would take 1/2 + 1/4 + 2 × 1/4 = 5/4 of the
estate. -/
theorem overflow_without_cut : uncut fourHeirs ≈ ⟨5, 4⟩ ∧ ¬ uncut fourHeirs ≤ ⟨1, 1⟩ := by
  decide +kernel

/-- No combination of three or fewer heirs that includes a legitimate child goes over the
estate without the cut, with or without ascendants. So `fourHeirs` has the fewest heirs of any
combination with a legitimate child that does. One legitimate child, the spouse and one
natural child take exactly the whole estate (`exactly_whole_three`). Bound: every such
combination (at most 3 heirs, so at most 3 per class). -/
theorem no_overflow_up_to_three :
    ∀ l < 4, ∀ n < 4, ∀ p < 4, ∀ a sp : Bool, 0 < l →
      l + n + p + (if sp then 1 else 0) ≤ 3 → uncut ⟨l, a, sp, n, p⟩ ≤ ⟨1, 1⟩ := by
  decide +kernel

/-- One legitimate child, the spouse and one natural child: 1/2 + 1/4 + 1/4, exactly the whole
estate, without any cut. -/
theorem exactly_whole_three : uncut ⟨1, false, true, 1, 0⟩ ≈ ⟨1, 1⟩ := by
  decide +kernel

/-- With the cut, as `legitimes` computes it: the spouse keeps 1/4, the two natural children
share the free 1/4 at 1/8 each, and nothing is free. -/
theorem cut_four_heirs :
    (legitimes fourHeirs).reduced = true ∧ (legitimes fourHeirs).spouse ≈ ⟨1, 4⟩ ∧
    (legitimes fourHeirs).eachNatural ≈ ⟨1, 8⟩ ∧ (legitimes fourHeirs).free ≈ ⟨0, 1⟩ := by
  decide +kernel

end PhLaw.Findings.CivilLegitime
