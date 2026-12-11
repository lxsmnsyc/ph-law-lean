# Outcome: reading-book2a

## Built

- `PhLaw/Findings/ReadingBook2a.lean`: a dated `cite` for every quote (current text at `2026-01-01`, earlier text at an earlier date where a finding names the amending law) and four theorems by `decide +kernel`. Namespace `PhLaw.Findings.ReadingBook2a`. It imports Book 1 Title 03 and Book 2 Titles 01 to 07, not `PhLaw.Rpc`.
- `data/findings/reading-book2a.json`: 14 findings. Arts. 114 to 245 were read in full from `data/rpc/versions/2022-08-23.json`.
  - Contradiction (0): none survived. See the rejected list.
  - Reference (3): `book2a-special-temporary-disqualification` (Lean), `book2a-art226-perpetual-disqualification` (Lean), `book2a-art160-habitual-criminal` (Lean). Each names its reading in the statement.
  - Typo (11): `book2a-correctional-spelling` (Lean, both spellings in Art. 128), and ten Read typos: `book2a-art195-degree-for-period`, `book2a-art183-that-is`, `book2a-art174-merit-of-service`, `book2a-art179-capital-which`, `book2a-art201-prescribed`, `book2a-art223-prisoner-custody`, `book2a-coup-detat-spelling`, `book2a-art123-or-semicolon`, `book2a-art217-double-verb`, `book2a-art245-any-warden`.
- `Audit.lean` regenerated with `python3 tools/audit_axioms.py`; `PhLaw.lean` regenerated with `python3 tools/gen_root.py`.

## Origins

Each first version was found in `data/rpc/versions/*.json` and named from `data/rpc/amendments.json`.

- 1932 original text: "Which" (Art. 179), "prisoner custody" (Art. 223), "Any warden" (Art. 245), "special temporary disqualification" (Arts. 76, 210, 237), "habitual criminal" (Art. 160), "prision correctional" in Art. 128.
- CA 235 (1937-09-16): "degree" and "correctional" in Art. 195. CA 264 (1938-04-22): "correctional" in Art. 145. RA 379 (1949-06-14): "correctional" in Art. 177.
- PD 969 (1976-07-24): "prescribed by virtue hereof" in Art. 201.
- RA 6968 (1990-10-26): "coup D′ÉTAT" in Arts. 134-A, 135 (and Art. 136).
- RA 7659 (1993-12-31): "themselves or;" in Art. 123.
- RA 10951 (2017-09-16): "merit of service" (Art. 174), the present garble in Art. 217, "perpetual disqualification" (Art. 226), "coup d’etat" in Art. 136.
- RA 11594 (2021-10-29): "That is the person" in Art. 183.

## Rejected candidates

- Art. 153 refers to "the last clause of Article 85" (burial with pomp): Art. 85 ends with that rule. The reference works.
- Art. 158 refers to "article 98" for the deduction: Art. 98 grants it and names Art. 158 back. The reference works.
- Art. 160 "rule 5 of article 62": rule 5 exists. Only the words "habitual criminal" are a finding.
- Art. 214 "Chapter Six, Title Ten, Book Two": the chapter exists.
- Art. 225 heading ("... of a under custody of a person not a public person not a public officer"): headings are not kernel-checked and the article text is clean.
- Peso sign variants (Art. 155 "P40,000", Art. 183 "P1,000,000.00", others "₱"): a symbol difference that changes no meaning.
- "prisión" with accent against "prision" (Arts. 129, 140, 147 and others): one word in two spellings, no change of meaning.
- "per cent" (Art. 220) against "percent" (Art. 221): spelling variants only.
- Art. 117 "any person who: enter ... discloses": verb agreement in a list; the sense is clear.
- Art. 165 "lower by one degree" against Arts. 168 and 176 "next lower in degree": the same rule in two wordings.
- Art. 172 (3) puts its penalty ("next lower in degree") inside the item under a lead-in that already sets a penalty: a drafting choice, no conflict between two rules.
- Art. 217 amount bands (items 1 to 5): the bands join without gaps or overlaps.
- Arts. 142-A, 142-B, 186, 188 to 194, 197 and 202 have no text: repealed articles belong to `history`. No article in the range points to them.
- Art. 116 "United States" and "Philippine Islands", Art. 145 "National Assembly", Art. 213 "Administrative Code", Art. 222 "Insular": obsolete names (`fossils`).
- Art. 114, 120, 123, 211-A death penalty, Art. 160 age seventy: `fossils`. The Art. 160 finding quotes only "who is not a habitual criminal".

## Deviations

- None.

## Stubs left

- None.

## Gotchas

- Four findings are readings (Art. 195 "degree", Art. 201 "proscribed", Art. 160 "habitual criminal", Arts. 76/210/237 and Art. 226 disqualification names). Each statement names its reading. If a reader rejects the reading, the finding falls.
- The quotes and the JSON were produced from one scratch script, not committed. Edit the Lean file and the JSON together.
- Earlier-date cites (for example `merit_or_service_174_2015`) pin the pre-amendment text. They fail if the version history changes.

## Proposed learnings

- None new beyond the sibling's note to generate cites and JSON quotes from one list.

## Verification

- `lake build PhLaw.Findings.ReadingBook2a`: pass.
- Tamper test: "swift attack" changed to "swift attacks" in the Art. 134-A cite failed the build; restored by hand (the file was untracked, so `git checkout` did not apply).
- `lake env lean Audit.lean`, `bash tools/audit.sh`, `uv run pytest -q tests/test_findings.py`: pass.

## Size

- Estimated M, actual M.
- Risk estimated low, measured low.
