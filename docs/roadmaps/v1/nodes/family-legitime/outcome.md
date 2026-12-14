# family-legitime outcome

## Built

- `PhLaw/Family/Legitime.lean`: the contract's Interface (`Survivors`, `Legitimes`, `legitimes`, `total`, `toCivil`). `legitimes s` is the Civil model's result for `toCivil s` with `eachNatural` as `eachIllegit`. "FC 176" is appended to `articles` when an illegitimate child survives, after the Civil Code articles.
- `cite` on Art. 176's sentence at 2013-06-15 and on Civil Code Arts. 887 to 901 (one quote per article the Civil model uses, at 2018-08-17).
- Theorems: `agrees_with_civil`, `total_eq_civil` (both by `rfl`, all counts), `total_le_one` and `free_eq` (up to 20 per class, carried from the Civil model), `spouse_first` (all counts), `illegit_half_legit` (all counts), `spurious_gains` and `spurious_same_without_legit` (bounded, see below).
- `PhLawTest/FamilyLegitime.lean`: the Design example, the empty case, the cut case, each class total without a legitimate child, Art. 897, and the half-of-legitimate theorem on a concrete case.
- README: the legitime bullet and the Limits bullet name the Family Code model.

## Deviation from the contract

Change request: `contracts/family-legitime-model.change-request.md`. The contract's `spurious_gains` ("every combination") is false with no legitimate child: Art. 176 then gives the same share as the Civil model's spurious child, not 5/4. So `spurious_gains` needs `s.legit ≠ 0` and "Art. 176 makes no cut", and `spurious_same_without_legit` covers the other case. `illegit_half_legit` also needs `s.illegit ≠ 0`. The contract text is untouched.

## Decide bound and memory

`spurious_gains_check` scans up to 10 legitimate and 10 illegitimate children, with and without ascendants and spouse (484 cases, `decide +kernel`). Peak RSS of `/usr/bin/time -l lake env lean PhLaw/Family/Legitime.lean -o /dev/null`: 0.73 GB, 2.7 s user. A bound was needed because the Civil model's helpers are private, so a proof for all counts cannot unfold them.

## Gotchas

- Private defs of `Civil/Legitime` cannot be named or unfolded from another module. `rfl` still sees through them.
- `if_pos` and `if_neg` give deprecation warnings in this Lean; the proofs use `split`.
