# labor-base outcome

## Built

- `data/labor/versions/1974-11-01.json`: the Labor Code (PD 442) as in force on 1974-11-01, 342 articles in order, with heading and text. Paragraphs are joined by `\n`; list items print their letters or numbers.
- `data/labor/instrument.json`: unit `Article`, base law `pd442`, effective 1974-11-01, source `sources/sc-elibrary-pd442.html`, 10 groups.
- `data/labor/corrections.json`: 17 fixes, each with two confirming copies.
- `tools/parse_labor.py`, `tests/test_labor_base.py` (16 tests), `PhLawTest/LaborBase.lean` (two `cite`s, Arts. 2 and 3), generated `PhLaw/Labor.lean` and `PhLaw/Labor/**`, `PhLaw.lean`, `Audit.lean`, a README row and block, `tools/readme.py`.
- Saved pages (SHA-256 in `data/labor/sources/SHA256SUMS`, `survey.py labor verify` passes): `sc-elibrary-pd442.html`, `sc-elibrary-pd570a.html`, `phlaws-pd442.html`, `legaldex-pd442.html`, `chanrobles-pd570a.html`, `pd442.html` (Lawphil consolidated).
- Re-run: `uv run python tools/parse_labor.py`, then `python3 tools/gen_lean.py labor` (see Gotchas).

## Source and method

An as-promulgated copy exists, so nothing was undone from the consolidated text. The Supreme Court E-Library page `https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/26/25306` is "PRESIDENTIAL DECREE NO. 442, May 01, 1974": 341 articles, numbered 1 to 341 in order, the repealing clause is Art. 341, no amendment notes, headings in italics. The parser reads it, then applies the 71 sections of PD 570-A from the E-Library page `showdocs/26/59402` (full replacements, renumberings by old number, paragraph replacements and additions, new Arts. 20 and 258, repeal of the old Art. 81, the transfers into Chapter III of Book V Title II). Every article of the base is therefore known text: none has an unknown 1974 wording.

Base date evidence: Art. 2 says the Code takes effect six months after promulgation (1974-05-01), so 1974-11-01. PD 570-A's Sec. 71 sets the same day. Per the `labor-survey` outcome no other law took effect on or before that day, so the Code was in force with PD 570-A's wording from its first day, and the base folds it in (as the Family base folds in EO 227).

Counts: 341 promulgated, plus Arts. 20 and 258 from PD 570-A, minus old Art. 81 = 342 (the post-570-A numbers run 1 to 342 with no gap).

Reading choices for PD 570-A (also in `log.md`): old Art. 262 (Headquarters and Regional Branches) is named by no section but number 263 is left free, so it is read as renumbered to 263 (`IMPLIED` in the parser). The text of the partial sections (16, 31 and 32, 37 and 38, 47, 53) replaces only the paragraphs it prints.

The list items of the E-Library page carry no letters (`<ol type="a">`). The parser adds `(a)`, `(b)` and so on from the list type and `(1)`, `(2)` for a plain list; the legaldex copy prints the same labels. The Code's headings keep the case the page prints (Title Case for promulgated articles, sentence case for articles PD 570-A prints), with a final period.

## Ids (read this first, `labor-edits` and `labor-renumber` depend on it)

Ids are the pre-2015 numbers used by `amendments.json`, found by heading against the Lawphil consolidated page (`IDS` in the parser, a frozen table checked by `check_ids`):

1. 229 articles match a consolidated heading (token overlap at least 0.6, increasing). They take that article's number.
2. 41 more are paired by position with the left-over numbers between two matches. These ids are labels, not claims: the Code was rewritten after 1974 (Book IV Titles II and III by PD 626, most of Book V by RA 6715).
3. 72 have no number left. Their id is the number of the article before it and a lower-case letter (`209-a` to `209-y`, `208-a` to `208-k`). No amending law inserts a lower-case id.
4. Order is the post-570-A order, and ids never go down in number (`test_instrument.py` wants group ranges to rise). Articles that PD 570-A moved (old 302, 268, 316 to Arts. 272 to 274) keep their new place.

Consequences for `labor-edits`:
- `amendments.json` lists PD 570-A (effective 1974-11-01, the base date). `replay.py` rejects a law that is not after the base date, and the base already holds PD 570-A. The list must drop PD 570-A (or `labor-edits` must say otherwise).
- 25 ids that later laws amend or repeal first are not in the base (42 changes): 16, 21, 22, 38, 86, 94, 95, 122, 170, 172, 178, 179, 180, 198, 199, 200, 201, 225, 247, 261, 263, 264, 265, 269, 272. They are articles that did not exist in 1974 under any heading that matches (night shift differential 86, holiday pay 94, service incentive leave 95, the Book V articles that RA 6715 rewrote, and so on). Those changes are inserts in effect. The worst laws: PD 626 (9), PD 850 (9), BP 130 (5), RA 6715 (5), BP 227 (3). Five of them do have a 1974 article with the same heading, held under another id because ids must rise in post-570-A order: 21 (`35-a`), 22 (`33`), 94 (`209-y`, PD 570-A's Art. 258 holiday pay), 172 (`167-b`) and 247 (`249-a`). `labor-edits` must map those changes onto the base ids; an edit on the listed id would find no article.
- RA 10396 inserts 228, which the base already holds (a position-paired id).
- The 72 legacy articles (old Medicare, Employees' Compensation and similar articles that PD 626 and later laws replaced) stay in the text until some edit repeals them. The amendment list has no repeal for them.
- `survey.py` notes on PD 570-A's survey ids (`insert 19`, `amend 97` for statutory minimum wages) do not carry over: the base id for PD 570-A's new Art. 20 (immigrant workers) is `19-b`, and for its Art. 97 (statutory minimum wages) is `99`.

## Corrections

`data/labor/corrections.json` has 17 fixes. Each carries `copies` (two saved pages that print the corrected words) and `context` (the corrected words with two words each side, which `test_corrections_apply_once_and_are_confirmed_by_two_copies` finds in both copies). PD 442 text, by `legaldex-pd442` and `pd442` (Lawphil consolidated): `£or`, `lie`/`he` (Art. 93), `arc`/`are` (Art. 103 and twice in Art. 105), `lo`/`Lo` to `to` (Arts. 112, 128), `necessary'` (Art. 131), `he` to `be` (Art. 155, Art. 284), `safely` to `safety` (Art. 163), and the Council's (Art. 54). PD 570-A text, by `pd570a` (Lawphil) and `chanrobles-pd570a`: `tries` to `tried`, `mete` to `meet`, the page header "page eight" in Art. 37, `(1) "Strike"` to `(l)` in Art. 212 and the two soft hyphens `¬` (Arts. 165, 292).

Left as printed, with only one confirming copy (legaldex): about 25 more OCR garbles in the promulgated text, for example `arc` (7), `lo` (2), `lie`, `us`, `aye`, `die` (2), `docs`, `hanks`, `testily`, `am`, `mid`, `Genera`, `PI2`, `GS1S`. `phlaws-pd442.html` has the same words as the E-Library page, so it confirms nothing. Another copy that is not consolidated would fix them.

Legaldex differs from the E-Library page in about 750 places that are not OCR errors (spelling, punctuation, plurals, `Placing` for `Placement`). It is not used as a source of words.

## Module groups

10 groups; text sizes in characters, Lean files in bytes. Peak RSS and user CPU from `/usr/bin/time -l lake env lean <file> -o /dev/null` on the warm build:

| Module | ids | text (chars) | Lean (bytes) | RSS | user CPU |
| --- | --- | ---: | ---: | ---: | ---: |
| Preliminary | 1 to 11 | 3,297 | 4,944 | 623 MB | 0.27 s |
| Book01 | 12 to 42 | 21,342 | 25,935 | 633 MB | 0.31 s |
| Book02 | 43 to 81 | 19,009 | 24,709 | 635 MB | 0.32 s |
| Book03 | 82 to 155 | 34,629 | 44,808 | 641 MB | 0.40 s |
| Book04/Title01 | 156 to 165 | 5,418 | 7,026 | 631 MB | 0.26 s |
| Book04/Title02 | 166 to 208-k | 45,783 | 56,188 | 640 MB | 0.40 s |
| Book04/Title03 | 209 to 210 | 18,611 | 22,829 | 632 MB | 0.29 s |
| Book05 | 211 to 277 | 48,801 | 57,737 | 639 MB | 0.38 s |
| Book06 | 278 to 287 | 5,130 | 6,704 | 631 MB | 0.23 s |
| Book07 | 288 to 302 | 6,708 | 9,254 | 633 MB | 0.25 s |
| Edits, PhLaw.Labor, LaborBase | | | | 621 to 645 MB | 0.23 to 0.28 s |

All are near the 620 MB floor of a bare `lean` start; no module is a concern. The largest Lean file (57,737 bytes) is smaller than the largest civil one (73,634). `lake build`: 505 jobs, passes.

Book04/Title02 holds the first Medicare articles (ids `208-a` to `208-k`): they share the number 208 with the article before them, and groups cannot split a run of one number. Book04/Title03 holds Medicare from id 209 and the one article of Title IV (Adult Education).

## Gotchas

- `gen_lean.py labor` fails while `amendments.json` lists PD 570-A and no edits exist. To regenerate before `labor-edits`: put `{ "laws": [] }` in `data/labor/amendments.json`, run `uv run python tools/gen_lean.py labor`, then restore the file with `git checkout data/labor/amendments.json`. `PhLaw/Labor/Edits.lean` is empty until edits land; then run `gen_lean.py labor` and `python3 tools/gen_root.py`.
- I edited two test files outside the brief's paths: `tests/test_instrument.py` (`skip_if_edits_pending` also skips `labor`, as it skips `family`, until the edits exist) and `tests/test_labor_survey.py` (`test_sums_file_matches_pages` allows the four base-copy pages). Remove the `labor` skip when `labor-edits` lands.
- The README row and block say "Base text of 1974 only". `labor-edits` should change the row.
- `tools/readme.py` renders `labor-history` from `amendments.json`, so its first line already counts the 42 listed laws.
- Lean ids are `art<number><letter>`: the legacy ones are `art209a` and so on; real inserts are upper case (`art155A`).
- Labor dates and the survey's number-mapping notes use PD 626's and later numbering. A replay that starts from this base uses the ids above, not the printed numbers of the laws.
- Book V and VI headings in the base are in the 1974 text's own words. Many differ from the consolidated headings even where the id matches.
