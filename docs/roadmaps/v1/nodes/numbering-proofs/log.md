# numbering-proofs log

- First version parsed id strings in the kernel for every dated version. A string literal costs about 6 ms of kernel time per short id (the kernel builds each `Char`), so Civil would take minutes. Changed to parse each unit once and prove the generated keys equal the keys of the real ids (`keysMatch`), then run every date on `Nat` keys.
- `keysMatch` over a long list goes in slices of 100 (`keysMatch_split`, one theorem per slice). Const fell from 1.5 GB to 1.0 GB, Civil from 2.2 GB to 0.96 GB (the 2.2 GB was an unsliced `keys_ok`).
- Python found one structural case in the data: Constitution Article IX is IX-A to IX-D with no bare IX. It is a listed jump.
- No gap and no duplicate found in any instrument version.
- `tools/audit_axioms.py` is outside the owned paths, so the numbering theorems are not in `Audit.lean`'s `#print axioms` list. Checked by hand: only `propext`, `Classical.choice`, `Quot.sound`.
