import PhLaw.Civil.Legitime

/-
Known legitimes, at least one case per article 888 to 901 (and 887's exclusion rule).
Shares compare by cross-multiplication (`≈`), so `⟨1, 8⟩` matches any fraction equal to 1/8.
-/
namespace PhLawTest.CivilLegitime
open PhLaw.Civil.Legitime

/-- A test case: legitimate, ascendants, spouse, natural, other illegitimate. -/
abbrev sv (l : Nat) (a s : Bool) (n p : Nat) : Survivors := ⟨l, a, s, n, p⟩

-- No compulsory heir: everything is free.
example : (legitimes (sv 0 false false 0 0)).free ≈ ⟨1, 1⟩ := by decide +kernel
example : (legitimes (sv 0 false false 0 0)).spouse ≈ ⟨0, 1⟩ := by decide +kernel
example : (legitimes (sv 0 false false 0 0)).articles = [] := by decide +kernel

-- Art. 887 (2): ascendants take only in default of legitimate children.
example : (legitimes (sv 2 true false 0 0)).ascendants ≈ ⟨0, 1⟩ := by decide +kernel
example : (legitimes (sv 2 true false 0 0)).articles = ["887", "888"] := by decide +kernel

-- Art. 888: legitimate children, one-half, split equally.
example : (legitimes (sv 1 false false 0 0)).eachLegit ≈ ⟨1, 2⟩ := by decide +kernel
example : (legitimes (sv 4 false false 0 0)).eachLegit ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 4 false false 0 0)).free ≈ ⟨1, 2⟩ := by decide +kernel
example : (legitimes (sv 4 false false 0 0)).articles = ["888"] := by decide +kernel

-- Art. 889: ascendants, one-half.
example : (legitimes (sv 0 true false 0 0)).ascendants ≈ ⟨1, 2⟩ := by decide +kernel
example : (legitimes (sv 0 true false 0 0)).free ≈ ⟨1, 2⟩ := by decide +kernel
example : (legitimes (sv 0 true false 0 0)).articles = ["889"] := by decide +kernel

-- Art. 890 divides the ascendants' half and Art. 891 is reserva troncal: neither changes a
-- share here, and neither is listed.
example : (legitimes (sv 0 true true 0 0)).articles = ["889", "893"] := by decide +kernel

-- Art. 892 par. 1: one legitimate child and the spouse: child 1/2, spouse 1/4, free 1/4.
example : (legitimes (sv 1 false true 0 0)).eachLegit ≈ ⟨1, 2⟩ := by decide +kernel
example : (legitimes (sv 1 false true 0 0)).spouse ≈ ⟨1, 4⟩ := by decide +kernel
example : (legitimes (sv 1 false true 0 0)).free ≈ ⟨1, 4⟩ := by decide +kernel
example : (legitimes (sv 1 false true 0 0)).articles = ["888", "892"] := by decide +kernel

-- Art. 892 par. 2: three legitimate children and the spouse: each 1/6.
example : (legitimes (sv 3 false true 0 0)).spouse ≈ ⟨1, 6⟩ := by decide +kernel
example : (legitimes (sv 3 false true 0 0)).free ≈ ⟨1, 3⟩ := by decide +kernel

-- Art. 893: ascendants and the spouse: 1/2 and 1/4.
example : (legitimes (sv 0 true true 0 0)).spouse ≈ ⟨1, 4⟩ := by decide +kernel
example : (legitimes (sv 0 true true 0 0)).free ≈ ⟨1, 4⟩ := by decide +kernel

-- Art. 894: the spouse and illegitimate children: 1/3 and another 1/3.
example : (legitimes (sv 0 false true 2 0)).spouse ≈ ⟨1, 3⟩ := by decide +kernel
example : (legitimes (sv 0 false true 2 0)).eachNatural ≈ ⟨1, 6⟩ := by decide +kernel
example : (legitimes (sv 0 false true 2 0)).free ≈ ⟨1, 3⟩ := by decide +kernel
example : (legitimes (sv 0 false true 2 0)).articles = ["894"] := by decide +kernel

-- Art. 895 pars. 1 and 2, no cut: two legitimate children, one natural, one other.
-- Each legitimate child 1/4, natural 1/8, other 4/5 of 1/8 = 1/10. Free 1/2 - 9/40 = 11/40.
example : (legitimes (sv 2 false false 1 1)).eachNatural ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 2 false false 1 1)).eachSpurious ≈ ⟨1, 10⟩ := by decide +kernel
example : (legitimes (sv 2 false false 1 1)).free ≈ ⟨11, 40⟩ := by decide +kernel
example : (legitimes (sv 2 false false 1 1)).reduced = false := by decide +kernel
example : (legitimes (sv 2 false false 1 1)).articles = ["888", "895"] := by decide +kernel

-- Art. 895 par. 3, the contract's example: one legitimate child, the spouse and two natural
-- children. Each natural child would take 1/4; only 1/4 is free after the spouse, so the two
-- are cut to 1/8 each and nothing is free.
example : (legitimes (sv 1 false true 2 0)).eachNatural ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 1 false true 2 0)).spouse ≈ ⟨1, 4⟩ := by decide +kernel
example : (legitimes (sv 1 false true 2 0)).free ≈ ⟨0, 1⟩ := by decide +kernel
example : (legitimes (sv 1 false true 2 0)).reduced = true := by decide +kernel
example : (legitimes (sv 1 false true 2 0)).articles = ["888", "892", "895"] := by
  decide +kernel

-- Art. 895 par. 3, pro rata: one natural and one other child share the free 1/4 as 5 to 4.
example : (legitimes (sv 1 false true 1 1)).eachNatural ≈ ⟨5, 36⟩ := by decide +kernel
example : (legitimes (sv 1 false true 1 1)).eachSpurious ≈ ⟨4, 36⟩ := by decide +kernel

-- Art. 896: ascendants and illegitimate children: 1/2 and 1/4, free 1/4.
example : (legitimes (sv 0 true false 0 2)).eachSpurious ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 0 true false 0 2)).free ≈ ⟨1, 4⟩ := by decide +kernel
example : (legitimes (sv 0 true false 0 2)).articles = ["889", "896"] := by decide +kernel

-- Art. 897: the spouse with two legitimate children and a natural child: spouse = each child.
example : (legitimes (sv 2 false true 1 0)).spouse ≈ ⟨1, 4⟩ := by decide +kernel
example : (legitimes (sv 2 false true 1 0)).eachNatural ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 2 false true 1 0)).free ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 2 false true 1 0)).articles = ["888", "892", "895", "897"] := by
  decide +kernel

-- Art. 898: the same with an other illegitimate child; three of them are cut.
example : (legitimes (sv 2 false true 0 1)).spouse ≈ ⟨1, 4⟩ := by decide +kernel
example : (legitimes (sv 2 false true 0 1)).eachSpurious ≈ ⟨1, 10⟩ := by decide +kernel
example : (legitimes (sv 2 false true 0 3)).eachSpurious ≈ ⟨1, 12⟩ := by decide +kernel
example : (legitimes (sv 2 false true 0 3)).reduced = true := by decide +kernel
example : (legitimes (sv 2 false true 0 1)).articles = ["888", "892", "895", "898"] := by
  decide +kernel

-- Art. 899: ascendants, the spouse and illegitimate children: 1/2, 1/8, 1/4, free 1/8.
example : (legitimes (sv 0 true true 1 1)).spouse ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 0 true true 1 1)).eachNatural ≈ ⟨5, 36⟩ := by decide +kernel
example : (legitimes (sv 0 true true 1 1)).eachSpurious ≈ ⟨4, 36⟩ := by decide +kernel
example : (legitimes (sv 0 true true 1 1)).free ≈ ⟨1, 8⟩ := by decide +kernel
example : (legitimes (sv 0 true true 1 1)).articles = ["889", "895", "899"] := by
  decide +kernel

-- Art. 900 par. 1: the spouse alone: 1/2.
example : (legitimes (sv 0 false true 0 0)).spouse ≈ ⟨1, 2⟩ := by decide +kernel
example : (legitimes (sv 0 false true 0 0)).free ≈ ⟨1, 2⟩ := by decide +kernel
example : (legitimes (sv 0 false true 0 0)).articles = ["900"] := by decide +kernel

-- Art. 901: illegitimate children alone: 1/2 between them.
example : (legitimes (sv 0 false false 3 0)).eachNatural ≈ ⟨1, 6⟩ := by decide +kernel
example : (legitimes (sv 0 false false 3 0)).free ≈ ⟨1, 2⟩ := by decide +kernel
example : (legitimes (sv 0 false false 3 0)).articles = ["901"] := by decide +kernel

end PhLawTest.CivilLegitime
