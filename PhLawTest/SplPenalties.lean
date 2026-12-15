import PhLaw.Spl

/-
Worked examples for `PhLaw.Spl`: the examples of the contract `spl-penalty-model`, the number of
clauses of each law, and a few ranges worked out by hand from Arts. 25, 27 and 76 of the Revised
Penal Code and Act No. 4103 Sec. 1.
-/
namespace PhLawTest.SplPenalties
open PhLaw.Penalty PhLaw.Isl PhLaw.Spl

-- The contract's usage block.
example : (clauses.filter (·.law == "bp22")).map (·.prison)
    = [some (.years ⟨30⟩ ⟨360⟩), some (.years ⟨30⟩ ⟨360⟩)] := by decide +kernel
example : islRange .specialLaw (.years (days 6 1 0) (days 15 0 0))
    = some ((days 6 1 0, days 15 0 0), (days 6 1 0, days 15 0 0)) := by decide
example : barredByRa9346 (.rpc (.indivPair .reclusionPerpetua .death)) = true := by decide

-- Clauses per law.
example : Ra9165.clauses.length = 36 ∧ Ra10175.clauses.length = 14 ∧ Bp22.clauses.length = 2 ∧
    Ra3019.clauses.length = 2 ∧ Pd1612.clauses.length = 7 ∧ Ra9262.clauses.length = 13 := by
  decide +kernel
example : clauses.length = 74 := by decide +kernel
example : (clauses.filter (·.law == "pd1612")).length = 7 := by decide +kernel

-- One degree higher (Art. 71 scale 1), the inverse of `lowerDegree`.
example : higherDegree (.div .prisionMayor) = some (.div .reclusionTemporal) := by decide +kernel
example : higherDegree (.div .reclusionTemporal) = some (.indiv .reclusionPerpetua) := by decide +kernel
example : higherDegree (.indiv .reclusionPerpetua) = some (.indiv .death) := by decide +kernel
example : higherDegree (.indiv .death) = none := by decide +kernel
example : higherDegree .censure = some (.div .arrestoMenor) := by decide +kernel
example : higherDegree (.fine 0) = some .censure := by decide +kernel
example : higherDegree .suspension = some .temporaryAbsoluteDisqualification := by decide +kernel
example : higherDegree .perpetualAbsoluteDisqualification = none := by decide +kernel
example : lowerDegree (.div .reclusionTemporal) = some (.div .prisionMayor) := by decide

-- Sec. 1, rule for other laws: both ranges are the range the law fixes.
example : islRange .specialLaw (.years (days 5 0 0) (days 1 0 0)) = none := by decide
example : islRange .specialLaw .life = none := by decide
example : islRange .rpcLaw (.years (days 6 0 1) (days 12 0 0)) = none := by decide
example : islRange .specialLaw (.rpc (.div .prisionMayor))
    = some ((days 6 0 1, days 12 0 0), (days 6 0 1, days 12 0 0)) := by decide
-- Sec. 1, rule for the Code: the minimum within prision correccional, the maximum the medium period.
example : islRange .rpcLaw (.rpc (.div .prisionMayor))
    = some ((days 0 6 1, days 6 0 0), (days 8 0 1, days 10 0 0)) := by decide
example : islRange .rpcLaw (.rpc (.div .arrestoMayor)) = none := by decide

-- Sec. 2.
example : islExcluded .death = true ∧ islExcluded .life = true ∧ islExcluded .lifeToDeath = true := by decide
example : islExcluded (.years (days 0 0 30) (days 1 0 0)) = true := by decide
example : islExcluded (.years (days 0 0 30) (days 1 0 1)) = false := by decide
example : islExcluded (.rpc (.div .arrestoMayor)) = true := by decide
example : islExcluded (.rpc (.div .prisionCorreccional)) = false := by decide
example : islExcluded (.rpc (.indivPair .reclusionPerpetua .death)) = true := by decide

-- RA 9346.
example : barredByRa9346 .lifeToDeath = true ∧ barredByRa9346 .life = false := by decide
example : barredByRa9346 (.rpc (.indiv .death)) = true := by decide
example : barredByRa9346 (.years (days 12 0 1) (days 20 0 0)) = false := by decide

end PhLawTest.SplPenalties
