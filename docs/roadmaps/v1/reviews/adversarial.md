# Adversarial review, 2026-12-11

A fresh agent reviewed contracts, shared files and dependency edges. All eight findings held up when checked. What changed:

1. **Generated form missing from `lean-text-api`.** Accepted. Added a Generated form section: generators emit `article`, `provision`, `text!`, `date!` and `register_instrument`, so they do not depend on the encoding.
2. **`lake exe dump` owned by the wrong node.** Accepted. `kernel` owns `PhLaw/Dump.lean`. The contract defines `lake exe dump <instrument> [--at <date>]` and its JSON output. Kept internal: the README tells users to run `lake build`, not `dump`.
3. **No findings format.** Accepted. New `finding-format` contract, frozen by `scaffold` with `tests/test_findings.py`.
4. **Lake targets, root imports, stub collision.** Accepted. `scaffold` sets glob targets, `PhLawTest`, and the `dump` exe, and writes `tools/gen_root.py`. The stub moved to `PhLawTest/Stub.lean`. All finding modules are under `PhLaw/Findings/`.
5. **Path overlaps.** Accepted. Edits split into `data/rpc/edits/pre/` and `post/`. `replay` owns the upstream files it fixes. OCR fixes go in a `corrections` field. `audit` owns `tools/audit_axioms.py`, and `scaffold` owns `tools/audit.sh`.
6. **Nodes writing the contract.** Accepted. `kernel` records the time in `outcome.md`. The orchestrator copies it into the contract at freeze. The Design section the user approved did not change, so no new approval is needed unless the freeze changes it.
7. **`Penalty` undefined.** Accepted. Added the `Penalty` sum type, Art. 71 scales as data, Art. 63 for indivisible penalties. Accessory penalties are out of scope for v1. Kept internal: the README describes results, not the API.
8. **Edge kinds.** Accepted. `isl` is `hard` on `penalty-model`. `edit-format` is frozen by `scaffold`, so `corpus-base` runs beside the survey. `audit` only needs `finding-format` and runs on whatever findings exist. `readme` depends on every must finding node. `history` is picked up by running `tools/readme.py` again.

Smaller points, all accepted: restoring a repealed article is `replace` on a `null` text, `amendment-list` uses `changes` objects, `replace` takes an optional `heading`.
