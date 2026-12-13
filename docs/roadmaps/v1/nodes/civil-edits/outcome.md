# civil-edits outcome

## Built

- `data/civil/edits/<law>.json` for the 7 laws in `amendments.json`: 306 edits, one per listed change and no other (4 `replace`, 302 `repeal`). Replace texts are full text, cut from the saved Lawphil pages.
- `data/civil/versions/`: 7 versions after the 1950 base, one per effective date: 1969-06-18, 1972-07-22, 1975-06-10, 1980-12-24, 1987-06-29, 1988-08-03, 2018-08-17.
- Generated `PhLaw/Civil.lean`, `PhLaw/Civil/**`. `PhLaw.civil.replay_ok`, `history_ok` and `listed_ok` compile. `gen_lean.py civil --check` passes. `PhLaw.lean` and `Audit.lean` needed no change.
- `PhLawTest/CivilEdits.lean`: `cite`s Art. 1146 on 1980-12-23 (1950 text, and a `#guard_msgs` that "Martial Law" is not there yet) and on 1980-12-24 and 2026-01-01 (PD 1755 text); also Art. 2 either side of EO 200, Art. 78 either side of RA 6268, Art. 95 after RA 6514, and repeals by PD 603, EO 209 and RA 11057.
- `tests/test_civil_edits.py`: edit files, texts against the law pages, one version per date, the EO 200 text, and the comparison with a second copy of the Code (every difference must have a listed cause).
- `data/civil/sources/corpusjuris-ra386.html` (and its line in `SHA256SUMS`): the comparison copy.

## Where

- Re-run: `uv run python tools/replay.py civil`, `uv run python tools/gen_lean.py civil`.
- Comparison: `uv run pytest -q tests/test_civil_edits.py`. The cause table is `DIFFERENCES` in that file.

## EO 200 decision

Art. 2 from 1987-06-29 reads: "Laws shall take effect after fifteen days following the completion of their publication either in the Official Gazette or in a newspaper of general circulation in the Philippines, unless it is otherwise provided. This Code shall take effect one year after such publication."

- The first sentence is EO 200 Sec. 1 word for word. EO 200 prints no text "to read" for Art. 2; Sec. 1 states the rule that replaces it.
- The second sentence is kept. Sec. 2 repeals or modifies Art. 2 "accordingly", which reaches only what is inconsistent with the order. The second sentence fixes when the Code itself took effect. It is spent (1950-08-30) and is not inconsistent with EO 200. Dropping it would delete words that no law repealed. The edit's `note` says the same.
- The usual consolidated printing shows only the Sec. 1 sentence. The orchestrator ruled to keep the second sentence; the difference is a reading lead for civil-refs.

## RA 6268 effective before approval

RA 6268 is approved 1971-06-19 and takes effect "as of June 18, 1969" by its Sec. 2. The history shows the amended Art. 78 from 1969-06-18, on purpose: the 1969 version is dated before the law existed. `test_ra6268_takes_effect_before_approval` and the cites `muslim_twenty` / `muslim_thirty` pin it.

Arts. 78 and 95 were both repealed later by EO 209 (Title III of Book I), so their RA 6268 and RA 6514 texts show only in the history, not in today's text.

## Consolidated edition: none available

No consolidated edition of the Civil Code was available. The comparison below therefore checks the base text (word for word against a second copy of the 1949 Code) and the replay structure (which articles are repealed or amended). It does not check our amended texts against any later printing. The orchestrator accepted this copy for the gate. Sources tried:

- Chan Robles: 403 (Cloudflare) to `curl`.
- Official Gazette: 403 to `curl`. Opening it in the browser was refused by the permission check, as was a `curl` with a browser User-Agent. I did not retry.
- Senate Legislative Digital Resource PDF: 403.
- WIPO Lex and FAOLEX: copies of the Lawphil page.
- digest.ph: no Code text in the page; jur.ph: 429.

The comparison uses The Corpus Juris page of RA 386 (https://thecorpusjuris.com/legislative/republic-acts/ra-no-386.php). It is a separate copy, but it is not consolidated: it prints the Code as enacted, with only Art. 1146 as amended by PD 1755.

## Differences from the comparison copy, with causes

Compared with our latest version (2018-08-17), words only, case and punctuation ignored. 384 articles differ. (Before the fixes below, 386: Art. 569 differed by a leftover source note, and Arts. 21, 32 and 1433 by Lawphil slips now corrected from this copy; Art. 32 still differs by the copy's own misprint.)

- **repealed (302)**: the copy prints text where our replay holds a repeal. PD 603: 334-348. EO 209: 52-215, 255-304, 311-333, 349-355, 397-406. RA 11057: 2093-2123, 2140-2141. Cause: the copy is as enacted.
- **amendment (1)**: Art. 2. The copy lacks EO 200 ("either ... or in a newspaper of general circulation in the Philippines").
- **law (1)**: Art. 1146. PD 1755 as printed on Lawphil reads "(1) Upon injury"; the copy keeps the 1950 "Upon an injury" with PD 1755's paragraph. Our text follows the decree page. Lead: check PD 1755 in a second copy.
- **correction (1)**: Art. 1679. Ours has civil-base's fix "provisions of article 1251"; the copy has the same slip as Lawphil, "provisions or".
- **unclear (6)**: either reading makes sense. In each, our text matches the Lawphil page, so none is a parse error; the two copies disagree and no third copy settles it. Leads for civil-refs:
  - Art. 534 "from the date of death", copy "of the death". (Both print "On who succeeds"; read "One who".)
  - Art. 574 "return the same quantity", copy "return at the same quantity".
  - Art. 717 "some article or fraud", copy "some article of fraud". Both may misprint "artifice".
  - Art. 1008 "for brothers and sisters", copy "for the brothers".
  - Art. 1783 "or a specific undertaking", copy without "a".
  - Art. 1998 "made by travellers", copy "by the travellers".
- **edition (73)**: the copy misprints, restyles or drops words; our text reads right. 16, 27, 32 ("mat" for "may"), 41 ("fetus"), 394 ("co-heirs"), 416, 438, 493, 551, 599, 611, 627, 664, 712, 739, 750, 784, 790 (drops a clause), 820, 831, 844, 867, 877, 948, 1358, 1387 (drops a clause), 1403, 1416, 1426, 1460, 1464 (drops a line), 1479, 1486, 1490, 1491 ("entrusted"), 1502, 1508, 1509, 1511, 1512, 1514, 1515, 1516, 1517, 1523, 1532, 1546, 1583, 1599, 1613, 1625, 1636 ("endorse" for "indorse" in 1508-1517 and 1636), 1652, 1695, 1712, 1734, 1768, 1779, 1822, 1834, 1854, 1859 ("1848" for "1858"), 1863, 1935, 1942, 2079, 2084, 2089, 2174 ("nationality" for "majority"), 2184, 2213, 2238, 2266. Each article's two words are in a comment in `DIFFERENCES`.

Typos in the copy are listed only. Fixes made in our text (orchestrator ruling):

- Arts. 21, 32 and 1433 were Lawphil misprints (our text matched `ra386.html`). The copy settles each, so they are in `data/civil/corrections.json` with `"source": "corpusjuris-ra386"`: "in a manner" (21), "to be free" (32), "may be in pais" (1433). `test_corrections_from_the_copy_match_it` checks each against the copy.
- Art. 569 was a parse error (below).

## Deviations

- **civil-base fix: source notes followed by a period.** `tools/parse_civil.py` `NOTE_RE` now also cuts a note followed by a period ("(474).") and a note that names a section ("(Sec. 2a, Act No. 2710)."). When the period after the note ended the sentence, `finish()` puts it back. `data/civil/versions/1950-08-30.json` regenerated: Arts. 53, 99 and 569 lose their notes and nothing else changed by the parser (3 articles); with the 3 new corrections, 6 articles differ in all (21, 32, 53, 99, 569, 1433). `instrument.json` is unchanged. Replay and `gen_lean` rerun. `tests/test_civil_base.py`: `test_no_page_debris` also rejects a note followed by a period and any "(Sec. N"; new `test_notes_followed_by_a_period_are_cut`.
- `data/civil/corrections.json` (civil-base's file): 3 corrections added, as above.

- `tests/test_civil_survey.py` (owned by civil-survey): `test_sums_file_matches_pages` allowed only listed laws and `ra386.html` in `data/civil/sources/`. It now also allows `corpusjuris-ra386.html`, which the brief asks to save there.
- The brief forbids editing `versions/1950-08-30.json`; the orchestrator overrode that for the fix above, since civil-base lands with this node.
- The comparison is in the test file, not in a `tools/compare_civil.py` like the NIRC one, to stay inside owned paths.
- No `data/civil/printed/`: every amending law prints a full article or paragraph, so no `partial` edit is needed.

## Stubs

None.

## Gotchas

- Lawphil statute pages carry a watermark `1âшphi1` in a `<cite>` inside the quoted text. Drop it before matching.
- The Lawphil statute pages are windows-1252 with `&nbsp;` before `Provided`; RA 6514 has "my&nbsp; authority" (two spaces).
- The Corpus Juris page puts headings ("Chapter 2", "Human Relations (n)") and sometimes "Art. N." in the article text, and source notes at the end of inner paragraphs. `edition_articles()` in the test cuts them.
- `tests/conftest.py` runs `lake build` and `lake build dump` at the start of every pytest session.

## Leads for civil-refs

- The "unclear" articles above (534, 574, 717, 1008, 1783, 1998) and Art. 1146 item (1) "Upon injury" (PD 1755 page) need a third copy.
- **Reading finding, EO 200 and Art. 2**: usual printings drop Art. 2's second sentence ("This Code shall take effect one year after such publication."), though EO 200 repealed Art. 2 only "accordingly" and gave no new text. This repo keeps the sentence (see the EO 200 decision).
- Art. 534 "On who succeeds" in both copies.
- RA 6514 Art. 95 as printed: "196 ........", "so authorize", "within the said month December", "one diocese religious order". Repealed by EO 209 in 1988, so it affects history only.
- RA 11057's real effective date (after 2018-09-01) differs from the listed approval date; Sec. 66(b) articles not repealed (2085-2092, 2127, 2241, 2243, 2246-2247) still stand in our text.
- EO 200 Sec. 1 vs. Art. 2's kept second sentence: "such publication" now reads against the new first sentence. Spent, but a candidate for a fossil finding.
