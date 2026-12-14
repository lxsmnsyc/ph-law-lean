# labor-edits-b outcome

## Built

- `data/labor/edits/<law>.json` for the 22 laws from EO 47 (1986-10-13) to RA 11360 (2019-10-01) and EO 126: 125 edits (86 replace, 22 insert, 17 repeal; the 86 include RA 10396's restore of 228). Whole articles only.
- 23 version files `data/labor/versions/1986-10-13.json` to `2019-10-01.json`, written by `tools/replay.py labor` on the full list of 42 laws (the first 19 are unchanged). 39 versions in all, 388 articles at the end, 87 without text (repealed).
- `tools/gen_lean.py labor` on the full list: the kernel proves the replay from the 1974 base to 2019-10-01 (`step1` to `step38`, `history_ok`, `replay_ok`, `listed_ok` in `PhLaw/Labor.lean`). No driver trims the list; `labor-edits-a`'s driver is history only.
- `PhLawTest/LaborEdits.lean`: 19 earlier cites and 20 new ones (EO 47, EO 126, EO 111, RA 6715, RA 6727, RA 10151, RA 10361, RA 10396, RA 10789, RA 11360, each on both sides of the change), one guarded error. `tests/test_labor_edits.py` (17 tests) reads back every one of the 39 dates from Lean (`lake exe dump labor --at <date>`) and compares it with the version file, byte for byte in text and heading.
- `README.md`: the Labor Code row says "Full history from 1974"; the `labor-history` block (rendered by `tools/readme.py`) counts 42 laws, 39 versions, 388 articles.
- `build_edits.py` and `update_amendments.py` (this folder) rebuild the edits and the list. `log.md` has the reading choices.

## Edits per law

| Law | Effective | Edits | Replace | Insert | Repeal | Ids |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| EO 47 | 1986-10-13 | 4 | 4 | 0 | 0 | 213, 214, 215, 216 |
| EO 126 | 1987-01-31 | 1 | 1 | 0 | 0 | 176 |
| EO 111 | 1987-03-03 | 13 | 12 | 0 | 1 | 60, 61, 128, 211, 234, 238, 240, 244, 256, 257, 263, 264; repeal 237-a |
| EO 179 | 1987-06-08 | 3 | 3 | 0 | 0 | 167, 191, 194 |
| EO 252 | 1987-08-03 | 3 | 3 | 0 | 0 | 213, 214, 215 |
| RA 6715 | 1989-03-21 | 41 | 34 | 6 | 1 | 110, 129, 211 to 218, 221, 223, 224, 226, 230 to 232, 241, 242, 245, 247, 250, 255 to 257, 259, 260, 261, 263, 272, 274, 275, 277, 279; insert 253-A, 262, 262-A, 262-B, 265, 269; repeal 259-a |
| RA 6725 | 1989-06-01 | 1 | 1 | 0 | 0 | 135 |
| RA 6727 | 1989-06-30 | 9 | 7 | 1 | 1 | 99, 120, 121, 123, 124, 126, 127; insert 122; repeal 124-a |
| RA 7641 | 1992-12-29 | 1 | 1 | 0 | 0 | 287 |
| RA 7655 | 1994-01-25 | 1 | 1 | 0 | 0 | 143 |
| RA 7730 | 1994-07-14 | 1 | 1 | 0 | 0 | 128 |
| RA 7700 | 1994-08-09 | 1 | 1 | 0 | 0 | 213 |
| RA 8558 | 1998-03-22 | 1 | 1 | 0 | 0 | 287 |
| RA 9347 | 2006-10-10 | 4 | 4 | 0 | 0 | 213 to 216 |
| RA 9481 | 2007-06-14 | 12 | 6 | 6 | 0 | 234, 238, 239, 245, 256, 257; insert 234-A, 238-A, 239-A, 242-A, 245-A, 258-A |
| RA 10151 | 2011-08-16 | 10 | 0 | 8 | 2 | insert 155-A to 155-H; repeal 130, 131 |
| RA 10361 | 2013-02-09 | 12 | 0 | 0 | 12 | repeal 141 to 152 |
| RA 10396 | 2013-04-06 | 1 | 1 | 0 | 0 | 228 (restore) |
| RA 10395 | 2013-04-11 | 1 | 1 | 0 | 0 | 275 |
| RA 10741 | 2016-03-08 | 2 | 2 | 0 | 0 | 213, 215 |
| RA 10757 | 2016-04-27 | 1 | 1 | 0 | 0 | 287 |
| RA 10789 | 2016-06-28 | 1 | 0 | 1 | 0 | 287-A |
| RA 11360 | 2019-10-01 | 1 | 1 | 0 | 0 | 96 |

Partial amendments (the law prints some paragraphs; the rest stay): EO 111 Secs. 2, 3, 4, 8, 9; EO 126; EO 179; RA 6715 Secs. 10, 14, 16, 19, 27, 30, 33; RA 7655; RA 7730; RA 7700.

## Changes to `amendments.json` (42 laws now, 404 changes)

1. Added `eo126` (`176 amend`, effective 1987-01-31, the approval date), as the brief says. `data/dates-check.json` has an `unsettled` entry (lexifina 1987-03-30). `tests/test_labor_survey.py` took it out of the left-out set and has `test_eo126_names_no_article`.
2. EO 111: the amend entries 239 and 241 become repeal 237-a and amend 238 and 240 (Sec. 5 read by subject; see below).
3. RA 6715: 269 is an insert (the base has no id 269); 259-a is a repeal (the new Art. 260 takes over its subject).
4. RA 6727: 122 is an insert; 124-a is a repeal (the new Art. 123 carries a Wage Order's effectivity).
5. RA 10396: 228 is `restore` (BP 130 repealed it).
6. Evidence text of changed laws got a `labor-edits-b:` sentence.

The three legacy lower-case ids that `labor-edits-a` left (124-a, 237-a, 259-a) are all repealed, so no lower-case id has text at the end.

## Id map, 2015 numbers

| Law | Prints | Id | By |
| --- | --- | --- | --- |
| EO 111 | 245, 257, 258, 264, 265 | 244, 256, 257, 263, 264 | heading; one higher from Art. 244 on (labor-survey) |
| EO 111 Sec. 5 | Art. 258; 2nd paragraphs of 239 and 241 | 237-a; 238 and 240 | subject (see differences) |
| RA 10151 | 154 to 161 (new chapter) | 155-A to 155-H | after 155, Distribution of Homework |
| RA 10741 | 220, 222 | 213, 215 | heading; Sec. 3 names the renumbering |
| RA 10757 | 302 | 287 | heading (Retirement) |
| RA 10789 | 302-A | 287-A | follows Retirement |
| RA 10361 | Chapter III (Employment of Househelpers), "as renumbered by RA 10151" | 141 to 152 | heading of each article |
| RA 11360 | 96 | 96 | same in both numberings |

RA 6715 to RA 9481 print the final pre-2015 numbers.

## Differences from Lawphil's consolidated text (`pd442.html`)

The text of every live article at 2019-10-01 was compared word by word with the consolidated page (labels and the trivial classes below left out). Lawphil's copy carries amendment notes only for laws to RA 7730 (1994); all of them are in the list now (EO 126 was the one missing).

1. Missed law, not added (lead): PD 823 (1975, left out by `labor-survey`). Sec. 14: "This Decree shall form part of the Labor Code". Its Secs. 4 to 9 and 12 are the text of Lawphil's Arts. 266 (arrest and detention), 267 (assistance by the Department), 268 (Institute of Labor and Manpower Studies), 269 (aliens), 270 (foreign assistance), 271 (farm tenants) and of 272(b). Our base has none of 266 to 268, 270, 271, and no list law prints them, so five articles live in Lawphil are missing here; 269 enters with RA 6715 (insert) and carries RA 6715's words only. The decree names no Code article, which is why `labor-survey` left it out; with Sec. 14 it should be listed (its effective date is 1975-11-03) and the five articles inserted. It needs a decision from the orchestrator.
2. Lawphil copy not updated (laws after 1994): 96 (RA 11360), 130, 131 (RA 10151; Lawphil still prints them), 141 to 152 (RA 10361), 155-A to 155-H, 234-A, 238-A, 239-A, 242-A, 245-A, 258-A (new; Lawphil has none), 213 to 216 (RA 9347, RA 10741; Lawphil has RA 6715's 14 members and five divisions), 228 (RA 10396; Lawphil prints BP 130's old text, ours is the restored article), 234, 238, 239, 245, 256, 257 (RA 9481), 275 (RA 10395), 287 (RA 8558, RA 10757), 287-A (RA 10789). Also 220: both repealed.
3. Lawphil copy not updated, laws it does cite: Art. 167(w) (EO 179 Sec. 1 is not applied there).
4. Lawphil's page prints the Act, ours follows the Act's own page and the E-Library copy: RA 6715 Art. 224 (Lawphil drops "or panel of voluntary arbitrators" and the two fines), 241(c), 263(g), 231, 260, 261 ("Voluntary Arbitrator" singular, words moved), 212 (words dropped or added), 277(h) ("Department of Labor and Management" is on the Act's page, Lawphil prints "Employment"), 265 (same), 124 ("with" for "within"). Each is a difference of Lawphil's copy from the Act's page. RA 6715's "Management" for "Employment" is on the Lawphil Act page and not in the E-Library copy; kept as printed on the Act's page (lead for `labor-typos`).
5. Lawphil corrects a misprint of the law: EO 111 Art. 244 ("employees" for "employers"), EO 47 Art. 215 ("there for two"), RA 9347 (eight for eighth; "Chairmans"; "extent"). Kept as printed.
6. Reading choice (EO 111 Sec. 5): the consolidated page shows the repealed provisions, ours follows it. The order's own numbers (258, 239, 241) match no article of that subject in the Code's numbering; see `log.md`. A lead for `labor-refs`.
7. EO 126 Art. 176: ours adds "the Executive Director of the ECC" in the order's words; Lawphil's sentence reads "namely" and "Executive Director of the ECC Secretariat". Words not in EO 126 are not added.
8. Base differences that no law of this node touches (OCR, spelling, plurals, "Minister" for "Secretary", "and employment" added by Lawphil after 1987, labels such as "B."): 30 articles with only the base's own wording (14, 29, 34, 40, 51, 55, 59, 63, 71, 80, 97, 103, 105, 108, 112, 114, 116, 132, 153, 154, 155, 157, 210, 227, 253, 284, 290, 292, 295, 301) and 48 that `labor-edits-a`'s laws set (12, 13, 15, 16, 18, 21, 23, 32, 33, 35, 38, 39, 41, 45, 52, 54, 68, 82, 83, 91, 92, 93, 139, 168, 173, 174, 177, 178, 180, 181, 189, 190, 192, 193, 198, 199, 200, 205, 222, 243, 248, 249, 280, 282, 288, 291, 296, 299). Most are the base copy's OCR slips (`labor-base` kept about 25 on one confirming copy), plurals, hyphenation, and the 1987 renaming (Ministry to Department) that Lawphil applies silently. I did not read each one. Some differ by whole clauses and may hide an amendment that no listed law makes or an earlier misreading: 16, 21, 35, 41, 45 (composition of the Manpower Council), 83, 93, 139, 168, 193, 296. They are leads for `labor-typos` and `labor-refs`, not edits of this node. One suspect word in a touched law's base: Art. 263(b) ("lifetime labor organizations", Lawphil "legitimate"), BP 130's own print.
9. Article 253: base text from BP 130 ("exists", "or"); Lawphil reads "is", "nor". Lead.

No difference is a missed amendment inside the list, apart from PD 823 (item 1).

## Missing text

None. EO 126 prints no article text (see the reading choice); the Art. 176 edit adds one phrase in the order's own words and is the only edit whose paragraph is not on its law's page (the test checks it separately).

## Cost (`/usr/bin/time -l lake env lean <file> -o /dev/null`, warm, one process)

| Module | RSS | user CPU |
| --- | ---: | ---: |
| Book02 | 667 MB | 0.33 s |
| Book03 | 679 MB | 0.51 s |
| Book04/Title02 | 683 MB | 0.61 s |
| Book05 | 668 MB | 0.74 s |
| Book06 | 664 MB | 0.27 s |
| Edits (418 KB) | 684 MB | 0.82 s |
| PhLaw.Labor (replay root) | 901 MB | 7.63 s |
| PhLawTest.LaborEdits | 668 MB | 0.29 s |

`lake build` (full, 507 jobs, warm): 22 s wall, 17 s user, 806 MB peak.

## Checks

`lake build`, `uv run pytest -q`, `bash tools/audit.sh` (1122 names use only Classical.choice, Quot.sound, propext) and `uv run python tools/readme.py --check` pass; no labor test skips.

## Leads for `labor-refs`

- Text that still names numbers of an older numbering: Art. 237 "Subject to Article 284" (the federation conditions it points to are repealed); Art. 247 names "Articles 263 and 264" (RA 6715's numbers; the strike articles are ids 263 and 264); Art. 254 "Articles 218 and 264"; Art. 217 and 272 "Article 264" (prohibited activities).
- RA 10757 and RA 10789 print "Article 302" (2015 numbering of Retirement) inside the text of 287 and 287-A. The edits keep it as printed; `labor-renumber` maps it to 287.
- PD 1391 (NLRC from seven to ten members) names no article: the text of 213 to 215, 223, 232 was later replaced by EO 47 and EO 252 anyway.
- EO 247, EO 797 (POEA, Ministry reorganization), RA 7796 and RA 11641 supersede parts of Books I and II by implication; not edited.
- RA 6727 Sec. 4 and later wage laws change the wage rates; Art. 99's text points to the Boards only.
- Lawphil Art. 125 is "Freedom to bargain"; RA 6727's Sec. 3 does not print it; it stays.

## Leads for `labor-renumber`

The final ids are the pre-2015 numbers. DOLE's 2015 numbering (Department Advisory No. 01, s. 2015) shifts Book III from Art. 130 on (RA 10151 removes 130 and 131 and adds the night chapter) and Book IV and later. The map between the two numberings is the 2015 advisory's table, not edits. Known 2015 numbers used by laws of this node: 220 and 222 (213 and 215), 302 and 302-A (287, 287-A).

## Files edited outside the brief's owned paths

None. Shared paths touched: `data/labor/amendments.json`, `data/labor/versions/**`, `data/dates-check.json`, `tests/test_labor_edits.py`, `tests/test_labor_survey.py`, `tests/test_instrument.py`, `PhLawTest/LaborEdits.lean`, `PhLaw.lean`, `Audit.lean`, `PhLaw/Labor.lean`, `PhLaw/Labor/**`, `README.md`.
