import PhLaw.Family.Legitime

/-
Legitimes under the Family Code (Art. 176 with Civil Code Arts. 887 to 901).
Shares compare by cross-multiplication (`≈`).
-/
namespace PhLawTest.FamilyLegitime
open PhLaw.Family.Legitime

/-- A test case: legitimate, ascendants, spouse, illegitimate. -/
abbrev sv (l : Nat) (a s : Bool) (i : Nat) : Survivors := ⟨l, a, s, i⟩

-- The contract's example: two legitimate children and one illegitimate child.
-- Each legitimate child 1/4, the illegitimate child 1/8 (the Civil model gives a spurious
-- child 1/10), free 1/2 - 1/8 = 3/8.
example : (legitimes (sv 2 false false 1)).eachLegit ≈ ⟨1, 4⟩ := by decide +kernel
example : (legitimes (sv 2 false false 1)).eachIllegit ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 2 false false 1)).free ≈ ⟨3, 8⟩ := by decide +kernel
example : (legitimes (sv 2 false false 1)).reduced = false := by decide +kernel
example : (legitimes (sv 2 false false 1)).articles = ["888", "895", "FC 176"] := by
  decide +kernel

-- Empty case: no compulsory heir. Everything is free, every legitime is nil.
example : (legitimes (sv 0 false false 0)).free ≈ ⟨1, 1⟩ := by decide +kernel
example : (legitimes (sv 0 false false 0)).eachLegit ≈ ⟨0, 1⟩ := by decide +kernel
example : (legitimes (sv 0 false false 0)).ascendants ≈ ⟨0, 1⟩ := by decide +kernel
example : (legitimes (sv 0 false false 0)).spouse ≈ ⟨0, 1⟩ := by decide +kernel
example : (legitimes (sv 0 false false 0)).eachIllegit ≈ ⟨0, 1⟩ := by decide +kernel
example : (legitimes (sv 0 false false 0)).reduced = false := by decide +kernel
example : (legitimes (sv 0 false false 0)).articles = [] := by decide +kernel

-- Legitimate children only, no Art. 176 article.
example : (legitimes (sv 4 false false 0)).eachLegit ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 4 false false 0)).articles = ["888"] := by decide +kernel

-- Cut (Art. 895 par. 3): one legitimate child, the spouse and two illegitimate children.
-- Each would take 1/4; only 1/4 is free after the spouse, so each gets 1/8 and nothing is free.
example : (legitimes (sv 1 false true 2)).eachIllegit ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 1 false true 2)).spouse ≈ ⟨1, 4⟩ := by decide +kernel
example : (legitimes (sv 1 false true 2)).free ≈ ⟨0, 1⟩ := by decide +kernel
example : (legitimes (sv 1 false true 2)).reduced = true := by decide +kernel
example : (legitimes (sv 1 false true 2)).articles = ["888", "892", "895", "FC 176"] := by
  decide +kernel

-- Without legitimate children the class totals stay: illegitimate children alone 1/2 (Art. 901),
-- with the spouse 1/3 and 1/3 (Art. 894), with ascendants 1/4 (Art. 896), with both 1/4 (899).
example : (legitimes (sv 0 false false 3)).eachIllegit ≈ ⟨1, 6⟩ := by decide +kernel
example : (legitimes (sv 0 false false 3)).articles = ["901", "FC 176"] := by decide +kernel
example : (legitimes (sv 0 false true 2)).eachIllegit ≈ ⟨1, 6⟩ := by decide +kernel
example : (legitimes (sv 0 false true 2)).spouse ≈ ⟨1, 3⟩ := by decide +kernel
example : (legitimes (sv 0 true false 2)).eachIllegit ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 0 true false 2)).ascendants ≈ ⟨1, 2⟩ := by decide +kernel
example : (legitimes (sv 0 true true 1)).eachIllegit ≈ ⟨1, 4⟩ := by decide +kernel
example : (legitimes (sv 0 true true 1)).spouse ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 0 true true 1)).free ≈ ⟨1, 8⟩ := by decide +kernel

-- Spouse with two legitimate children and an illegitimate child: spouse = each child (Art. 897).
example : (legitimes (sv 2 false true 1)).spouse ≈ ⟨1, 4⟩ := by decide +kernel
example : (legitimes (sv 2 false true 1)).eachIllegit ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 2 false true 1)).free ≈ ⟨1, 8⟩ := by decide +kernel

-- Ascendants are ignored when a legitimate child survives.
example : (legitimes (sv 2 true false 1)).ascendants ≈ ⟨0, 1⟩ := by decide +kernel

-- Art. 176 gives a child more than the Civil model's spurious child, 5/4 of it, only with a
-- legitimate child.
example : (PhLaw.Civil.Legitime.legitimes (toCivil (sv 2 false false 1))).eachNatural ≈ ⟨1, 8⟩ := by
  decide +kernel
example : (PhLaw.Civil.Legitime.legitimes ⟨2, false, false, 0, 1⟩).eachSpurious ≈ ⟨1, 10⟩ := by
  decide +kernel

-- The theorems apply to concrete survivors.
example : (legitimes (sv 3 false true 2)).eachIllegit ≈
    ⟨(legitimes (sv 3 false true 2)).eachLegit.num,
     2 * (legitimes (sv 3 false true 2)).eachLegit.den⟩ :=
  illegit_half_legit _ (by decide) (by decide) (by decide +kernel)

end PhLawTest.FamilyLegitime
