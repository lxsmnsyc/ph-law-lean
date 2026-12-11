# Outcome: reading-book1

## Built

- `PhLaw/Findings/ReadingBook1.lean`: 29 dated `cite`s, all on 2026-01-01 except one on 1977-08-14, checking the quotes of the 14 findings below.
- `data/findings/reading-book1.json`: 14 findings. 1 contradiction, 3 reference, 10 typo. 13 are Read. `art80-repealed-still-cited` is Lean: its `cite ... is repealed` proves Art. 80 has no text, which is more than the presence of a quote.
- Findings:
  - `fine-40000-light-or-correctional` (contradiction): Art. 9 makes a fine of exactly P40,000 light, Art. 26 makes it correctional. Relies on reading Art. 26's classes as the classes Art. 9 uses for fines.
  - `art80-repealed-still-cited` (reference, Lean): Arts. 12, 13, 24 and 68 cite Art. 80, which has no text since PD 1179 (1977-08-15).
  - `habitual-criminal-not-defined` (reference): Art. 22 sends "habitual criminal" to rule 5 of Art. 62, which defines "habitual delinquent".
  - `art29-this-act` (reference): Art. 29 says "this Act", the Code says "this Code".
  - `art58-or-for-of`, `art3-means-of-fault`, `art14-wrong-capital`, `art19-whenever-capital`, `art29-lestierro`, `art39-fight-felony`, `art70-correctional-spelling`, `art84-may-authorized`, `art88a-in-the-discretion` (typo).
  - `disqualification-word-order` (typo): Arts. 58 and 76 order the adjectives differently from Art. 25.

## Rejected candidates

- Art. 62 rule 5 caps the habitual delinquency penalties at 30 years, Art. 70 caps the sentence at 40 years: they apply to different sums (the two penalties of Art. 62, the served sentence of Art. 70).
- Art. 90 gives light offenses 2 months, Art. 92 gives light penalties 1 year: one limits the crime, the other the penalty.
- Art. 90 gives reclusion temporal crimes 20 years, Art. 92 gives other afflictive penalties 15 years: same reason.
- Art. 79 says "this section": Title Three has sections, so the word points at a real unit.
- Art. 30 puts the temporary-disqualification paragraph before item 4: a layout artifact of the source, not a rule conflict.
- Art. 89(7) and Art. 23 cite Art. 344: Art. 344 exists and still has the marriage paragraph. Whether Art. 266-C conflicts is Book Two.
- Art. 97 says "reduction" in item 2 and "deduction" elsewhere: same meaning.
- Art. 2 item 4 ends with "; or": correct position for the "or".
- Death penalty, ages 9, 15, 18 and 70, Director of Prisons, Chief Executive: left to `fossils`.

## Deviations

- Quote date is 2026-01-01 although the latest version is dated 2022-08-23; the contract allows any date after the last change.
- Findings and Lean are written from one table, so the quotes cannot drift apart. The table script is not kept in the repo.

## Stubs left

- None.

## Gotchas

- Findings that cite Art. 80 break if a later law restores Art. 80; the `is repealed` cite fails at that point, which is the intent.

## Proposed learnings

- Generate the finding JSON and the `cite` file from one table | quotes then match in both files | `data/findings/`, `PhLaw/Findings/` | no

## Verification

- `lake build`: passes, 139 jobs.
- `bash tools/audit.sh`: ok, 102 names use only `Classical.choice`, `Quot.sound` and `propext`.
- `uv run pytest -q --ignore=tests/test_roundtrip.py`: 408 passed.
- Round-trip tests not run: this node changes no generated RPC data.

## Size

- Estimated M, actual S. Book One had few real conflicts, and most findings are typos.
- Risk estimated low, measured low.
