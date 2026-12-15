# labor-pay log

- Built `PhLaw/Labor/Pay.lean` to the contract. `omega` does not see through `Centavos` and `Months` (abbrevs): theorems use `Nat`, and proofs about `halfMonth` need `dsimp only [Centavos]`.
- `yearsCounted m = (m + 6) / 12` is proved (`yearsCounted_eq`) and used for every bound.
- Reading choices: jockey (287-A) has no service rule and no small-establishment exemption; "served at least five years" is 60 months (finding); Art. 87 overtime on a rest day or holiday uses `dayRate93`.
- `halfMonth` with the usual inputs is 22.5 days only when the daily wage in centavos is even (the 1/12 of the 13th month pay rounds up). Odd wage: one centavo more in the doubled value. Theorems `halfMonth_usual_bounds`, `halfMonth_usual`.
- Added `pay_theorems()` to `tools/audit_axioms.py` so every theorem of `Pay.lean` is audited.
