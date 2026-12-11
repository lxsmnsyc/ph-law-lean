# Outcome: reading-book2b

## Built

- `PhLaw/Findings/ReadingBook2b.lean`: a dated `cite` for every quote (all `at 2026-01-01`), one `is repealed` cite (Art. 335), and six theorems by `decide +kernel`. Namespace `PhLaw.Findings.ReadingBook2b`.
- `data/findings/reading-book2b.json`: 17 findings. Arts. 246 to 367 were read in full.
  - Contradiction (2): `contradiction-art321-arson-small-damage`, `contradiction-art344-pardon-vs-art266c`. Both are Read and name their reading.
  - Reference (3): `reference-art336-repealed-art335`, `reference-art271-two-preceding-articles`, `reference-art266a-this-act`. Lean (absence cites or theorems).
  - Typo (12): `typo-correctional-spelling` (Arts. 251, 258, 321, 326; Lean, both spellings in one article), `typo-art365-less-serious-felony` (Lean, Art. 9 has no such term), and ten Read typos in Arts. 274, 300, 303, 306, 320, 326-B, 361, 337, 360 and 278.
- `Audit.lean` regenerated with `python3 tools/audit_axioms.py`.

## Rejected candidates

- Arts. 342 and 343: the age twelve is in neither article ("under twelve" and "over twelve"). Ages belong to `fossils`.
- Art. 285(1) "the next preceding article" (Art. 284, the bond): Art. 284 applies to all cases in Arts. 282 and 283, so the clause is coherent.
- Art. 309 items 6 and 8, both for value up to 500 pesos: item 8 adds a circumstance (hunger, poverty) and reads as a special rule.
- Arts. 272 and 273 fines (10,000 and 500 pesos, not in the later peso style): stale, not a conflict between two rules.
- Art. 345 "offended woman" against the gender-neutral Art. 266-A: a gap, not a conflict.
- Art. 266-A(1)(c) "; and" before (d): the lead-in "any of the following" makes the items alternatives.
- Art. 321(2)(c) has no damage amount while 3(a) refers to it: kept inside the Art. 321 contradiction, not a separate finding.
- Art. 354 heading "Requirement for publicity" does not describe the text: headings are not kernel-checked.
- Art. 360 "Court of First Instance", Art. 307 "United States Army", Art. 365 "Automobile Law", Art. 347 "legitimate child": obsolete names, `fossils`.
- Arts. 246, 248, 266-B, 267, 294, 320, 326-A death penalty: `fossils`.
- Art. 351 has no text: no article in the range points to it.

## Deviations

- None. The Lean file imports Book 2 Titles 08 to 15 and Book 1 Title 01 instead of `PhLaw.Rpc`, so it does not wait for the replay theorems.

## Stubs left

- None.

## Gotchas

- `reference-art336-repealed-art335` touches Art. 335, which `history` also covers (timeline). This finding is about the dangling pointer in Art. 336 only.
- Two findings are readings (the Art. 321 amounts, the Art. 266-C list). Their statements say so. If a reader rejects the reading, the finding falls.
- The quotes and the JSON were produced from one scratch script, not committed. Edit both files together.

## Proposed learnings

- Generate the Lean `cite`s and the JSON quotes from one list | the two cannot drift | `data/findings/` | yes (the Lean build fails on a changed quote)

## Review fixes

- Origins checked against `data/rpc/versions/*.json` and `amendments.json`: "prision correctional" in Arts. 251 and 258 since 1932-01-01, in Arts. 321 and 326 since RA 5467 (1969-05-12); Art. 326-B is RA 5467 text; Art. 320 PD 1744 (1980-11-11); Art. 360 RA 4363 (1965-06-19); Art. 337 RA 11648 (2022-03-23); Art. 278 RA 10951 (2017-09-16).
- Art. 266-A "this Act" first appears on 2022-03-23 (RA 11648): new dated cite and theorem `art266A_no_this_act_before_2022` (2022-03-22 text lacks it). The "leftover" claim is dropped.
- Art. 321 finding now cites the penalty lines of items 3, 4 and 8 (`a321_pen3`, `a321_pen4`, `a321_pen8`).
- Art. 344 finding cites "rape" in Art. 344 and the marriage line of Art. 266-C, and names 266-C (RA 8353, 1997) as the later law. Art. 300, 271 and 365 statements reworded to claim only what the quotes and theorems show.
- `Audit.lean` regenerated.

## Verification

- `lake build PhLaw.Findings.ReadingBook2b`: see commit check below.

## Size

- Estimated M, actual M.
- Risk estimated low, measured low.
