# Outcome: nirc-edits-a

## Built

- `data/nirc/edits/a/<law>.json`, 16 files, 74 edits, 25 corrections (4 dropped under rule R1; 1 has a second-copy source). Contract `edit-format`, plus the optional edit fields `partial` and `note` (orchestrator convention).
- `tools/extract_nirc_a.py`: writes them (`uv run python tools/extract_nirc_a.py`; `check` fails when a file would change; `survey LAW` prints the clauses of a page).
- `tests/test_nirc_edits_a.py` (133 tests).
- `data/nirc/edits/a/sources/elibrary-ra9334.html` (E-Library copy of RA 9334, sha256 in `SHA256SUMS`), the second copy for one correction.

| Law | Edits | Partial | Corrections |
| --- | --- | --- | --- |
| RA 9224 | 1 | 0 | 1 |
| RA 9238 | 4 | 0 | 1 |
| RA 9243 | 10 | 0 | 0 |
| RA 9294 | 2 | 1 (27) | 2 |
| RA 9334 | 7 | 0 | 4 (1 with source `elibrary-ra9334`) |
| RA 9337 | 21 | 1 (34) | 11 |
| RA 9361 | 1 | 1 (110) | 0 |
| RA 9504 | 6 | 6 (22, 24, 34, 35, 51, 79) | 0 |
| RA 9648 | 1 | 1 (199) | 0 |
| RA 10001 | 2 | 0 | 0 |
| RA 10021 | 3 | 1 (6) | 0 |
| RA 10026 | 2 (one insert, 289-A) | 1 (27) | 0 |
| RA 10351 | 8 | 3 (8, 131, 288) | 5 |
| RA 10378 | 4 | 3 (28, 109, 236) | 1 |
| RA 10653 | 1 | 1 (32) | 0 |
| RA 10864 | 1 | 1 (109) | 0 |

Partial edits keep the printed text, each elision on one line with the label and punctuation the law prints (`(A) x x x.`, `(c) x x x; and`, edit-format v2.2), and are not merged with the text in force. Partials with no `x x x` mark carry a `note`: RA 9294 Sec. 27, RA 9337 Sec. 34, RA 9361 Sec. 110, RA 10351 Secs. 8 and 288.

### RA 9243 renumbering

Ids 174 to 180 are each a `replace` (id 180 existed). 174 and 175 hold old Secs. 175 and 176 as the law prints them; 176 to 178 hold the old Secs. 177 to 179 text and heading unchanged (copied from the base, since the law only renumbers them); 179 holds old Sec. 180 as printed; 180 holds the new Sec. 180. Old Sec. 174 has no edit: its id now holds old 175. A test checks this (`test_ra9243_renumbering`).

### RA 9238

Secs. 121 and 122 are `replace`.

### Other

- RA 10026 inserts 289-A after 289.
- Nothing is repealed in this era.
- 52 sections are touched by these laws; 44 of them are also touched by laws of the other eras. Touched only here: 8, 71, 111, 121, 122, 123, 131, 289-A. The solo apply test reports no error. It cannot check partial text, which `nirc-replay` must merge in date order across the eras.

## Leads for nirc-findings

Printed forms kept because a second copy (E-Library, `elibrary.judiciary.gov.ph`) prints the same:

- RA 9504 Sec. 24: `Over P5000,000` in the rate table (the formula beside it reads `excess over P500,000`).
- RA 10378 Sec. 28: `(3). International – Carrier. —` (stray dot and dash).
- RA 10351 Sec. 143: `(] 80) days`.
- RA 10351 Sec. 141: `(B1R)` for `(BIR)`.

Corrections that changed digits or words were checked: only RA 9334 Sec. 145 `Pl0.00` to `P10.00` (and `doesnot` to `does not`) is confirmed by the E-Library copy. RA 9337 `8ubsection (F)` to `Subsection (F)` is a letter-for-digit fix inside a word and was not checked against a second copy.

## Deviations

- The brief says "full new text as the law prints it". Where the law prints only part of a section, the edit holds the printed part and is marked `partial`, as the orchestrator directed.
- Typography of the laws (curly quotes, dashes) is kept, so edits differ from the base typography.

## Stubs left

- Partial edits are not merged. `nirc-replay` (or the ordered merge pass) must do it.

## Gotchas

- RA 9238 Sec. 108 prints a bracketed `[services of banks, ...]` inside the text; kept as printed, so the replay text still holds it.
- RA 9337 Secs. 111 and 117 drop paragraphs the base had (as the law prints).
- RA 10378 Sec. 109 prints a chapeau different from the Code's; the later merge must decide.
- RA 10021 Sec. 6 first (F) paragraph is joined from three page lines.
- Corrections fix non-word misprints only; the laws' own misspellings stay (see `log.md`).

## Proposed learnings

- Test that each edit equals the law's quoted block line by line, in order, none missing or added | caught wrong line indexes and, with a broken copy, dropped, swapped and added lines | `tests/` | yes (`test_edit_is_the_quoted_block`)

## Verification

- `uv run pytest -q tests/test_nirc_edits_a.py`: 133 passed.
- `uv run pytest -q --ignore=tests/test_roundtrip.py`: 710 passed, 4 failed. All four are `tests/test_instrument.py` for nirc (`test_every_article_is_in_a_group`, `test_gen_lean_check_passes`, `test_committed_versions_equal_replay`, `test_every_listed_change_is_edited`): `ra10963: no edit file`, expected until the other eras and `nirc-replay` land.
- `tests/test_roundtrip.py` and `lake build` not run (no Lean change).

## Size

- Estimated M, actual L: partial prints and renumbering needed per-law recipes.
- Risk estimated medium, measured medium.
