import PhLaw.Renumbering.Labor

/-
Spot checks of the Labor Code renumbering map against the advisory's matrix and the laws
that print the new numbers. The proofs of one-to-one and completeness are in
PhLaw/Renumbering/Labor.lean.
-/
open PhLaw.renumbering.labor

-- Books I and II keep their numbers up to Art. 129.
example : newOf "1" = some "1" ∧ newOf "129" = some "129" := by decide +kernel
-- RA 10151 repeals Arts. 130 and 131: no new number, and the next ones move down by two.
example : newOf "130" = none ∧ newOf "131" = none ∧ newOf "132" = some "130" ∧ newOf "141" = some "139" := by
  decide +kernel
-- The night workers chapter (RA 10151) takes the new numbers 154 to 161.
example : newOf "155" = some "153" ∧ newOf "155-A" = some "154" ∧ newOf "155-H" = some "161" ∧ newOf "156" = some "162" := by
  decide +kernel
-- Letter ids get plain new numbers, and one letter id appears in the new numbering.
example : newOf "208-A" = some "215" ∧ newOf "253-A" = some "265" ∧ newOf "262-B" = some "277" := by
  decide +kernel
-- RA 10741 Sec. 3, RA 10757 and RA 10789.
example : newOf "213" = some "220" ∧ newOf "215" = some "222" ∧ newOf "287" = some "302" ∧ newOf "287-A" = some "302-A" := by
  decide +kernel
-- The old Repealing clause is the last article.
example : newOf "302" = some "317" ∧ oldOf "317" = some "302" := by decide +kernel
-- RA 11360 prints Art. 96, the same in both numberings.
example : newOf "96" = some "96" := by decide +kernel
-- An id that is not an article has no new number, and a new number that does not exist has no old id.
example : newOf "999" = none ∧ oldOf "318" = none := by decide +kernel
