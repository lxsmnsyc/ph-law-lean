# labor-edits-a outcome

## Built

- `data/labor/edits/<law>.json` for the 19 laws effective 1975-01-01 to 1986-01-26 (PD 626 to PD 2018): 279 edits (184 replace, 24 insert, 71 repeal). Whole articles only.
- 15 version files `data/labor/versions/1975-01-01.json` to `1986-01-26.json`, from `tools/replay.py`.
- Generated Lean (`PhLaw/Labor.lean`, `PhLaw/Labor/**`) with the replay proved by the kernel up to 1986-01-26 (`step<n>`, `history_ok`, `replay_ok`, `listed_ok`). `PhLawTest/LaborEdits.lean` (19 cites, one guarded error), `tests/test_labor_edits.py` (14 tests, including the Lean read-back of all 15 dates).
- `build_edits.py` and `update_amendments.py` (this folder) rebuild the edits and the list from the saved pages. `log.md` has the reading choices.

## Changes to `amendments.json` (41 laws now, 400 changes)

1. Dropped `pd570a`: the base folds it in (as the Family base folds in EO 227). `instrument.json`'s `base` has a fixed key set (`test_instrument`), so it says nothing about this; this file does. `dates-check.json` needed no change and its test passes. `test_laws_in_force_at_the_codes_effectivity` now expects no law on or before the base date.
2. The five ids held under another id, by repeal plus insert with the new law's own words (the format has no move): PD 626 repeals `167-b` and inserts 172; PD 850 repeals `35-a` and inserts 21, repeals `209-y` and inserts 94; BP 70 repeals `249-a` and inserts 247. 22 (base 33): PD 850 inserts 22 and replaces 33 with the Reports article (Art. 33), no repeal needed.
3. Inserts instead of amends (24 in all): PD 626 170, 172, 178 to 180, 198 to 201; PD 850 16, 21, 22, 38, 86, 94, 95, 96, 225, 261; PD 1368 208-A; BP 70 247; BP 130 263, 264; BP 227 272.
4. Repeals added (71): PD 626 59 (Titles II and III replaced as a whole: 167-a, 167-b, 168-a/b, 175-a, 187-a to e, 189-a, 190-a to d, 194-a to g, 205-a/b, 208-a to k, 209-a to x); PD 850 9 (19-a, 19-b, 23-a, 35-a, 87-a, 91-a, 209-y, 223-a, 259-b: each subject is taken over by a new article); BP 70 249-a; BP 130 Arts. 220, 228 (already listed).
5. Dropped, because the article does not exist at that date and no text is printed: PD 1412 Art. 28 (named, not printed; consolidated Art. 28 equals PD 850); BP 130 repeal of 265 (improved offer balloting, which no listed law creates) and of 272 (paragraph (b) of Art. 273, same reason; BP 227 inserts 272). RA 6715's `insert 265` in `labor-edits-b` still works.
6. BP 130's "paragraph (f) of Art. 251" is an amend of 250 (paragraph removed). Evidence text of changed laws got a `labor-edits-a:` sentence.

## Moves, legacy ids, order

- Moves: repeal plus insert (see 2). Notes on each edit say why. The repealed old id stays in the list with `text: null`.
- Legacy lower-case ids left in the text, no law removes them: `124-a` (Effectivity of the Wage Order), `237-a` (Conditions for registration of federations), `259-a` (Administration of Agreements). Leads for `labor-refs` (RA 6727 and RA 6715 likely replace them). Many plain-number ids are also position labels from the base (outcome of labor-base); not checked here. New id `208-A` (PD 1368) sits beside legacy `208-a`; Lean ids are `art208A` and `art208a` (repealed).
- Same day: PD 1367 then PD 1368 (1978-05-01); BP 70, PD 1691, PD 1692, PD 1693 (1980-05-01), by id as `replay.py` does. No two touch the same article (`test_same_day_laws_touch_different_articles`).
- RA 10396's insert of 228: base id 228 is, after BP 130, a repealed article (PD 850's Art. 227 text, repealed by BP 130 Sec. 16). `insert` fails on an existing id, so `labor-edits-b` should use `replace` on 228 (restore) or decide an id; not changed here (RA 10396 is outside this node).

## Missing text

None. PD 1412 Art. 28 is not printed in the law (see 5); PD 1412 Art. 41 is printed though not named, and is edited.

## Versions

15 new dates: 1975-01-01, 01-21, 12-16, 12-31; 1976-02-09; 1978-05-01, 06-09; 1979-06-06; 1980-01-01, 05-01; 1981-08-21; 1982-06-01; 1984-05-01, 06-01; 1986-01-26.

## Cost (`/usr/bin/time -l lake env lean <file> -o /dev/null`, warm)

| Module | RSS | user CPU |
| --- | ---: | ---: |
| Preliminary | 630 MB | 0.28 s |
| Book01 | 640 MB | 0.37 s |
| Book02 | 638 MB | 0.33 s |
| Book03 | 643 MB | 0.44 s |
| Book04/Title02 | 648 MB | 0.62 s |
| Book04/Title03 | 636 MB | 0.32 s |
| Book05 | 630 MB | 0.53 s |
| Book06 | 631 MB | 0.26 s |
| Book07 | 634 MB | 0.28 s |
| Edits (252 KB) | 647 MB | 0.58 s |
| PhLaw.Labor (replay root) | 824 MB | 3.72 s |
| LaborEdits test | 636 MB | 0.28 s |

## Gotchas for `labor-edits-b`

- `replay.py` and `gen_lean.py` need an edit file for every listed law. I generated with a driver that passes only laws that have edit files. When you add yours, run the tools normally; the versions and Lean are then regenerated for all 41 laws. Remove the `labor` skip in `tests/test_instrument.py` then. `tests/test_labor_edits.py` already limits itself to laws before 1986-10-13 and runs `replay_laws` on them.
- `lake exe dump labor` lists articles in module order (Book01 first, Preliminary last), not code order, so compare by id.
- Edit ids follow the list. The Lean root's `listed_ok` checks each listed article is touched.
- Ids to know: holiday pay is 94 (209-y repealed), foreign service 21, remittance 22, reports 33, limitation of liability 172, ULP concept 247, grievance 260, voluntary arbitration 261, strikes 263, prohibited activities 264, penalties 272, Art. 296 heading is "Termination of the workmen's compensation program".
- Edits keep punctuation as printed (for example PD 1412's Art. 12(f) repeats "It is the policy of the State:"). OCR slips fixed through `corrections` (12).
- README block regenerated (`tools/readme.py`), because it counts laws and versions. The README table row still says "Base text of 1974 only"; not edited (outside this node's paths).

## Files edited outside the brief's owned paths

- `README.md` (generated history block only), by `tools/readme.py`.
- `tests/test_labor_survey.py` is a shared path: PD 570-A left the list (no law on or before the base date; `pd570a.html` is a base copy), the PD 626 and BP 130 tests expect the new list, and the page check skips lower-case legacy ids.
