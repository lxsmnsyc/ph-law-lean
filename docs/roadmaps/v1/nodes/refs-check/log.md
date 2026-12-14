# refs-check log

- Read the numbering-proofs and heavy-modules outcomes. Reused `PhLaw.numbering.<id>.keys` (tied to the real ids by `keys_ok`) so no module parses a string.
- Reader first, in Python (`tools/gen_refs.py`). Printed every mention per instrument and read the odd ones by hand. Fixes that came from that: "Act 666, sections 6 and 18" (law named before the list), "Section 4 of this Book" in the Civil Code (a division, not an Article), `Section173` with no space, a loose "act" pattern that swallowed "in which case the act", and `Section 202 of the Revised Penal Code` in RA 9344 (a Section that is an Article).
- First Lean design: `live` computed by `liveAt` in every theorem, then a scan of all live keys per reference. Civil Code module: 2.2 GB, 30 s user. The scan was not the cost of `isPrefixOf`: the same module with a hand-written prefix check still took 22 s.
- Second design: a witness index per reference, found by walking `live`. 9.5 s on the Civil Code, 1.4 GB. The walk was the cost.
- Third design (kept): references that resolve are sorted by target and `merge` walks live keys and references once. Civil Code: 4 s, 0.88 GB. The scan stays for the 25 references that fail.
- `live` is a literal list of keys and `live_ok` proves it equals what the kernel computes from the real articles (1.9 s on the Civil Code). Without the literal, every theorem recomputed it.
- Failing references: 25 pairs. 19 in civil (`civil-refs-dead-references`), 1 in family (`family-art249-repealed-ref`), 2 in rpc already covered (Arts. 13 and 68 to Art. 80, `contradiction-arts13-68-101-vs-ra9344-sec6`), 2 in rpc not covered (Arts. 12 and 24 to Art. 80), 1 in ra9344 not covered (Sec. 58 to "Section 202" of the code). Two new findings.
- The NIRC has no failing reference. Its earlier findings are about paragraph labels, which this node does not read.
- Added `refs_theorems()` to `tools/audit_axioms.py`. `Audit.lean` now has 90 more names.
- Mutation tests run `lake env lean` on the code's module with a changed reference, a changed failing reference and a dropped live key.
