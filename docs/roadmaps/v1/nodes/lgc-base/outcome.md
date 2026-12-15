# lgc-base outcome

## Built

- `data/lgc/versions/1992-01-01.json`: RA 7160 as it took effect, 536 Sections in order, ids `1` to `536`, each with heading and text. Paragraphs and list items are lines joined by `\n`. A table row is one line.
- `data/lgc/instrument.json`: unit `Section`, base law `ra7160`, base effective 1992-01-01 (Sec. 536, the same date as lexifina), source `sources/sc-elibrary-ra7160.html`, 14 groups.
- `data/lgc/corrections.json`: 135 corrections in 75 Sections.
- `tools/parse_lgc.py`, `tests/test_lgc_base.py` (20 tests), `PhLaw/Lgc.lean` and `PhLaw/Lgc/**` (generated), `PhLawTest/LgcBase.lean` (five `cite`s, one per Book and the two most amended Sections), the README row and block, `tools/readme.py`, `PhLaw.lean`, `Audit.lean`.
- New saved page: `data/lgc/sources/chanrobles-ra7160-full.html` (third copy, in `SHA256SUMS`; `survey.py lgc verify` passes: 44 pages, 13 laws).
- Re-run: `uv run python tools/parse_lgc.py`, then the Lean step below.

## Source choice

The E-Library page is the base for wording and layout, but it is a consolidated copy, not the text as passed. It carries the changes of RA 8524 (Sec. 43(c)), RA 7808 (Sec. 532(a)), RA 8185 (Sec. 324(d)), RA 9164 (Secs. 424, 428), RA 9244 (Secs. 70, 71), RA 9640 (Sec. 140) and RA 9009 (Sec. 450), and some other wording that no listed law explains (see below). Lawphil's copy prints the 1991 wording in those places but drops sentences elsewhere (Secs. 94(b), 107, 114, 230, 263 and more) and rewords many lines. ChanRobles' full text prints the 1991 wording and keeps those sentences, with site marks and run-together words in places. A correction therefore needs Lawphil and ChanRobles to print the same words against E-Library. Spans where the three copies all differ stay as E-Library prints them. Differences in capital letters or layout only are not corrections.

The Official Gazette page and the Senate PDF (`legacy.senate.gov.ph/lisdata/3120728287!.pdf`) answered 403.

## Module groups and peak RSS

14 groups, each measured with `/usr/bin/time -l lake env lean <file>`: every module is 0.653 to 0.661 GB (`PhLaw/Lgc/Book02/Title02` is the highest at 0.661 GB; `Edits.lean` 0.640 GB). `lake build` as a whole peaked at 0.71 GB. The floor is Lean's own import cost, so no module needed a split.

| module | Sections |
|---|---|
| Book01/Title01 | 1 to 38 |
| Book01/Title02 | 39 to 75 |
| Book01/Title03 | 76 to 97 |
| Book01/Title0409 | 98 to 127 |
| Book02/Title01 | 128 to 196 |
| Book02/Title02 | 197 to 283 |
| Book02/Title0304 | 284 to 303 |
| Book02/Title05 | 304 to 354 |
| Book02/Title06 | 355 to 383 |
| Book03/Title01 | 384 to 439 |
| Book03/Title0203 | 440 to 458 |
| Book03/Title0405 | 459 to 490 |
| Book03/Title06 | 491 to 510 |
| Book04 | 511 to 536 |

The ranges follow the page's Title lines, so a Section can sit in the Title before the one its number suggests (Sec. 76 opens Title Three).

## Corrections

135 in `data/lgc/corrections.json`: 130 in text, 5 in headings (Secs. 199, 306, 235, 495, 501). Each has `source` (`sc-elibrary-ra7160`) and `copies` (`ra7160`, the Lawphil page, and `chanrobles-ra7160-full`). The test checks that the corrected words appear in both copies. The fixes fall in three groups.
- Later amendments undone (Secs. 43, 70, 71, 140, 324, 424, 428, 450, 532): the wording of the 1991 text, which both copies print. Sec. 43(c) ends "May 1994." Sec. 140(a) is thirty percent.
- Words that the E-Library page prints differently from both copies, such as `the law` for `by law` (Sec. 41), `ensuring` for `ensuing` (Sec. 100), `government as` for `governor as` (Sec. 111), `COA` for `Commission on Audit` (Secs. 334, 339, 346 to 348, 354), and the lists of Secs. 444, 455 and 465 (one item fewer).
- Wording that both copies print and E-Library does not, mostly in Book III Title Five (Secs. 468 to 490: `natural calamities and disasters`, `of at least`). These could be later editing by the E-Library page; the rule makes them corrections.

Left as E-Library prints them (no two copies agree): Sec. 143's figures (`302.00` in the second bracket, where Lawphil prints `202.00`; `19,800.00`; the last bracket starts at `6,500,000.00`), Sec. 435, Sec. 107's list, Sec. 17's last list, Sec. 471.

## Parser gotchas

- A Section line is `SECTION n. <i>Heading.</i> - text`. Sec. 389 sets the heading in `<center>`; Sec. 34 prints it in roman type. The parser handles both.
- A list set as a table has two or three cells per row (an empty first cell, the label, the text). A row with a label cell and one text cell becomes `(1) text`; the label test accepts Roman numerals up to six letters (`(xviii)`). Any other row is its filled cells joined by ` | `. A cell with a line break is one line.
- Only Secs. 143, 218 and 367 have schedule rows. Their row runs are `[21, 25, 3, 20]`, `[1, 6, 10, 7, 9, 7, 4, 6]` and 6 rows with ` | - | `. The tests keep these counts.
- Structure lines (Book, Title, Chapter, Article) are the centred lines. They are not in any Section's text. Chapter numbering is not uniform on the page (`CHAPTER 3 -`, `CHAPTER 6.-`, no Chapter 7 in Book II Title Two); the parser does not use Chapter numbers.
- The E-Library page ends at `Approved,` after Sec. 536. The signature lines are tables and are cut off there.
- Corrections are matched against the page text once and replaced together (not one after the other), so one fix never changes where another matches.
- Lawphil prints Sec. 255, 409, 436 and 499 with a different `<b>` pattern; ChanRobles misses the full stop after the number in Secs. 200, 291, 293 and 472. `lawphil_sections()` and `chanrobles_sections()` in `parse_lgc.py` handle these, for the tests only.

## Notes for lgc-edits

- Lean: `gen_lean.py lgc` stops with `ra7808: no edit file` because `amendments.json` lists 13 laws with no edits. The committed modules were generated with an empty law list. When the edits exist, run `python3 tools/gen_lean.py lgc` and `gen_root.py` to regenerate; `PhLaw/Lgc/Edits.lean` and the theorems then change. Remove `test_base_lean_modules_are_the_generated_base_text` from `tests/test_lgc_base.py` (it patches the law list to empty) and take `lgc` out of the skip in `tests/test_instrument.py` `skip_if_edits_pending`.
- The base text is the 1991 wording. The edits of RA 7808, 8185, 8553, 8524, 9009, 9164, 9244 and 9640 restate sections or paragraphs and apply to this base, not to the E-Library consolidated wording.
- RA 8553 amends Sec. 41(b); all three copies print the same Sec. 41(b) (apart from one E-Library typo, corrected). Compare it with the Act's wording before writing the edit, in case one of the copies carries the amended text.
- Sec. 143's printed figures are the E-Library figures above. A later law that restates a schedule row will differ from them; do not fix the base to match.
- The ids are the Code's own numbers `1` to `536`, with no letters. RA 10742 repeals Secs. 329 and 423 to 439; all are in the base.
- No `dates-check.json` entry was needed: RA 7160's base date matches lexifina and the survey recorded the two exceptions.
- Brief verify: `uv run python tools/gen_lean.py lgc --check` cannot pass until the edits exist (see above). `tests/test_lgc_base.py` checks the generated base text instead.
