# family-legitime log

- Built `PhLaw/Family/Legitime.lean` on the Civil model: `legitimes s` is the Civil result for `toCivil s`, plus "FC 176" in `articles` when an illegitimate child survives.
- Civil's helper defs are private, so only `rfl` and the public theorems work from outside. `agrees_with_civil`, `total_eq_civil`, `total_le_one`, `free_eq`, `spouse_first` and `illegit_half_legit` follow from that.
- `spurious_gains` as written in the contract failed its first scan: with no legitimate child the shares are equal. Found by `#eval` over counts 0 to 3. Wrote the change request, split the theorem in two, bounded at 10.
- Tests in `PhLawTest/FamilyLegitime.lean`.
