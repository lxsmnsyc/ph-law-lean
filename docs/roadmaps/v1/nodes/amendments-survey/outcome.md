# Outcome: amendments-survey

## Open questions for the gate

The `amendment-list` contract (v3) settles most earlier questions. These remain.

1. **Effective dates that rest on weak sources.** See "Effective dates" below. The weakest are these:
   - RA 6968: a secondary source.
   - RA 10655: one newspaper of the two the law requires.
   - RA 10667: the date is stated by the Commission it created. Its publication date was not found.
   - The EO dates: the Official Gazette issue date is taken as the publication date.
2. **PD 970 (1976)** raises the penalties of Arts. 138 and 142 and lists four acts, but gives no full new text of either article. `edits-pre1986` must decide what text to write. EO 187 restores both articles in 1987.
3. **RA 4363 (1965)** took effect only if newspapermen organized a Philippine Press Council within 30 days of approval. No page says whether they did. ChanRobles prints Art. 360 as amended by RA 4363, so it is listed.

## Settled by contract v2 and v3

- **Express repeal.** A repealing clause that names an article as its own item is a `repeal`. Added PD 483 (Art. 197), PD 1179 (Art. 80) and RA 10667 (Art. 186). RA 8293 (Arts. 188, 189), RA 6425 (Arts. 190 to 194), RA 10655 (Art. 351) and RA 11862 (Art. 202) were already listed.
- **Implied repeal.** Clauses that repeal only "the provisions of" named articles "inconsistent with this Decree" stay out. These are PD 1602 Sec. 3 (Arts. 195 to 199), PD 1613 Sec. 9 (Arts. 320 to 326-B), PD 533 Sec. 10 (Arts. 309, 310), PD 1744 Sec. 2 (Arts. 320 to 322) and RA 9208 Sec. 32 as amended by RA 10364 (Art. 202). The test for the line: PD 483 names "Article 197 of Act No. 3815" as an item, while these name "the provisions of" articles. They are candidates for findings.
- **Restore (v3, user decision 2026-12-11).** `restore` is listed only when the law's own words restore or revive an article's earlier text, and `evidence` quotes those words. Repealing an amending law or a repealing law does not by itself revive the earlier text (Administrative Code of 1987, Book I, Sec. 14). Two laws keep restores:
  - EO 187 Sec. 2: "are hereby restored to full force and effect as they existed before the said amendatory decrees".
  - EO 191: "Article 125 of the Revised Penal Code is hereby expressly revived".
  - EO 59 and RA 9346 are dropped from the list. See "Repeal without revival".
- **Headings.** Act No. 4116 (1933) changes only Book One, Title Four headings and is not listed. RA 6968 Sec. 1 and RA 7659 Sec. 3 also rewrite headings. Only their article changes are listed.
- **RA 8353, Art. 335.** The official text of Sec. 4 names Art. 335 (ADB Legal Policy Repository copy, saved as `ra8353-adb.pdf`). The Lawphil page's "Article 336" is a transcription error. Listed as `repeal 335`.
- **EO 187.** The title restores Art. 147 and not Art. 142, and Sec. 2 restores Art. 142 and not Art. 147. Both are listed as `restore`, and `evidence` notes the mismatch.
- **RA 11362** numbers its new article "88a". Listed as `88-a`, which fits the `edit-format` article id rule.

## Built

- `data/rpc/amendments.json`: 83 laws, 287 article changes over 174 article ids. Sorted by `effective`, then `approved`, then number. Every entry has a saved source page, its SHA-256 and an `evidence` line that says how the law was found, what the page shows and where `effective` comes from.
- `data/rpc/sources/laws/`: 123 saved files, hashes in `SHA256SUMS`, every URL in `urls.txt`. They are the 83 listed laws, pages of rejected or dropped candidates, the ChanRobles consolidated edition, 18 Supreme Court E-Library pages kept for their publication lines (`elib-*.html`) and the official RA 8353 text (`ra8353-adb.pdf`).
- `tools/survey.py`: `search`, `fetch ID URL`, `fetch-list FILE`, `articles ID`, `notes FILE` and `verify`. Run with `uv run python tools/survey.py <command>`. `fetch` keeps `.pdf` for PDF URLs.
- `tests/test_amendments.py` checks these rules:
  - The contract v3 entry rules, unique ids and the sort order.
  - The saved page hash equals `sha256`, and `SHA256SUMS` matches every saved file.
  - An inserted id exists before a later law amends or repeals it.
  - No article is amended after its repeal unless it is inserted or restored again.
  - A `restore` follows an earlier change to the same article.
  - Every law with a `restore` quotes words with "restore" or "revive" in `evidence`, and each quote appears in its saved page.
  - EO 59, RA 9346 and RA 9165 (repeal without revival) are not listed.
  - Implied-repeal and heading-only laws are not listed.
  - An `effective` date other than `approved` names its source in `evidence`, and a law approved after 1986 with no date found says so.

### Laws by kind

| Kind | Count |
| --- | --- |
| Act | 3 |
| CA | 10 |
| EO | 6 |
| RA | 44 |
| PD | 14 |
| BP | 6 |
| Total | 83 |

Actions: 246 `amend`, 11 `insert`, 15 `repeal`, 15 `restore`.

Added since the first version: PD 483, PD 1179, EO 191 and RA 10667. Dropped under contract v3: EO 59 and RA 9346.

### The list

| Law | Effective | Changes |
| --- | --- | --- |
| Act 3999 | 1932-12-05 | amend 329 |
| Act 4000 | 1932-12-05 | amend 48 |
| Act 4117 | 1933-12-07 | amend 80 |
| CA 52 | 1936-10-16 | amend 150 |
| CA 157 | 1936-11-09 | amend 315 |
| CA 202 | 1936-11-18 | amend 139, 142, 154 |
| CA 217 | 1936-11-24 | amend 61, 70, 71 |
| CA 99 | 1937-01-01 | amend 80 |
| CA 235 | 1937-09-16 | amend 195 |
| CA 264 | 1938-04-22 | amend 143, 144, 145 |
| CA 273 | 1938-06-03 | amend 310 |
| CA 417 | 1939-05-22 | amend 302, 310 |
| CA 578 | 1940-06-08 | amend 152 |
| EO 44 | 1945-05-31 | amend 114 |
| RA 12 | 1946-09-05 | amend 146, 295, 296, 306 |
| RA 18 | 1946-09-25 | amend 62, 267, 268, 270, 271, 294, 299 |
| RA 47 | 1946-10-03 | amend 80 |
| RA 120 | 1947-06-07 | amend 310 |
| RA 172 | 1947-06-20 | amend 188, 189 |
| RA 373 | 1949-06-14 | amend 295 |
| RA 379 | 1949-06-14 | amend 177 |
| RA 384 | 1949-06-17 | amend 365 |
| RA 1060 | 1954-06-12 | amend 217 |
| RA 1083 | 1954-06-15 | amend 125 |
| RA 1084 | 1954-06-15 | amend 267 |
| RA 1289 | 1955-06-15 | amend 360 |
| RA 1790 | 1957-06-21 | amend 365 |
| RA 1956 | 1957-06-22 | amend 186 |
| RA 1978 | 1957-06-22 | amend 152 |
| RA 2060 | 1958-06-13 | amend 190 |
| RA 2632 | 1960-06-18 | amend 335 |
| RA 4111 | 1964-06-20 | amend 335 |
| RA 4202 | 1965-06-19 | amend 163 |
| RA 4363 | 1965-06-19 | amend 360 |
| RA 4661 | 1966-06-18 | amend 90 |
| RA 4885 | 1967-06-17 | amend 315 |
| RA 5438 | 1968-09-09 | amend 14 |
| RA 5465 | 1969-04-21 | amend 39 |
| RA 5467 | 1969-05-12 | amend 321, 326; insert 326-A, 326-B |
| RA 6127 | 1970-06-17 | amend 29 |
| RA 6425 | 1972-03-30 | repeal 190, 191, 192, 193, 194 |
| PD 38 | 1972-11-07 | amend 135, 136, 137, 138, 140, 142, 177, 178, 179 |
| PD 299 | 1973-09-19 | amend 152 |
| PD 483 | 1974-06-13 | repeal 197 |
| PD 767 | 1975-08-15 | amend 294 |
| PD 942 | 1976-06-10 | amend 135, 136, 137, 138, 140, 141, 142; insert 142-A |
| PD 960 | 1976-07-14 | amend 201 |
| PD 969 | 1976-07-24 | amend 201 |
| PD 970 | 1976-07-24 | amend 138, 142 |
| PD 1179 | 1977-08-15 | repeal 80 |
| PD 1404 | 1978-06-09 | amend 125 |
| BP 71 | 1980-05-01 | amend 310 |
| BP 85 | 1980-09-20 | amend 29 |
| PD 1744 | 1980-11-11 | amend 320 |
| BP 92 | 1980-12-24 | amend 340 |
| PD 1834 | 1981-01-16 | amend 135, 136, 138, 140, 141, 142, 143, 144, 146, 147; insert 142-B |
| BP 186 | 1982-03-16 | amend 341 |
| PD 1974 | 1985-05-02 | amend 136, 138, 141, 142, 142-B, 143, 144, 146, 147 |
| BP 871 | 1985-05-29 | amend 210, 211 |
| BP 873 | 1985-06-12 | amend 152 |
| PD 1996 | 1985-11-05 | amend 135, 140, 142-B, 146 |
| EO 62 | 1986-11-24 | amend 235 |
| EO 191 | 1987-06-10 | restore 125 |
| EO 187 | 1987-06-15 | repeal 142-A, 142-B; restore 135, 136, 137, 138, 140, 141, 142, 143, 144, 146, 147, 177, 178, 179 |
| EO 214 | 1987-07-28 | amend 29 |
| EO 272 | 1987-09-02 | amend 125 |
| RA 6968 | 1990-10-26 | amend 134, 135, 136; insert 134-A |
| RA 7659 | 1993-12-31 | amend 27, 47, 62, 81, 83, 114, 122, 123, 246, 248, 255, 267, 294, 320, 335; insert 211-A |
| RA 7890 | 1995-05-08 | amend 286 |
| RA 8177 | 1996-03-20 | amend 81 |
| RA 8353 | 1997-10-22 | insert 266-A, 266-B, 266-C, 266-D; repeal 335 |
| RA 8293 | 1998-01-01 | repeal 188, 189 |
| RA 10159 | 2012-05-02 | amend 39 |
| RA 10158 | 2012-05-29 | amend 202 |
| RA 10592 | 2013-06-22 | amend 29, 94, 97, 98, 99 |
| RA 10655 | 2015-04-10 | repeal 351 |
| RA 10667 | 2015-08-08 | repeal 186 |
| RA 10951 | 2017-09-16 | amend 97 articles, from 9 to 365 |
| RA 11362 | 2019-10-01 | insert 88-a |
| RA 11594 | 2021-10-29 | amend 183, 184 |
| RA 11648 | 2022-03-23 | amend 266-A, 337, 338 |
| RA 11862 | 2022-07-15 | repeal 202 |
| RA 11926 | 2022-08-23 | amend 155, 254 |

## Effective dates

- **From publication: 17 laws.** EO 62, EO 187, EO 214, EO 272, RA 6968, RA 7659, RA 7890, RA 8353, RA 10158, RA 10159, RA 10592, RA 10655, RA 10951, RA 11362, RA 11648, RA 11862, RA 11926. Most publication lines come from the Supreme Court E-Library pages saved as `elib-<id>.html`. RA 7659 and RA 10951 come from the Senate record (403 to `curl`, not saved). RA 6968 comes from Legaldex, a secondary source. RA 7659's date, 1993-12-31, is also the date People v. Simon states.
- **From the law's own fixed date: 2 laws.** CA 99 (1937-01-01) and RA 8293 (1998-01-01).
- **Stated by another record: 1 law.** RA 10667 (2015-08-08, stated by the Philippine Competition Commission). Its publication date was not found.
- **Approval date, publication not found, approved after 1986: 3 laws.**
  - EO 191: no E-Library page found.
  - RA 8177: the Manila Times date (March 23, 1996) and the Official Gazette date (April 15, 1996) put the effective date between 1996-04-07 and 1996-04-30.
  - RA 11594: no publication record found.
- **Approval date, pre-1986 laws effective after publication:** PD 483, PD 960, PD 969, PD 970, PD 1974, PD 1996 and BP 873. Three pairs amend the same article within a year: PD 960 and PD 969 (Art. 201), PD 942 and PD 970 (Arts. 138, 142), and PD 1974 and PD 1996 (Arts. 142-B, 146). No publication date was found for any of these decrees. Sorting by approval keeps the order in which they were signed.
- All other pre-1986 laws take effect on approval or immediately by their own clause.

## How candidates were found

1. **ChanRobles consolidated edition** (books 1 and 2). Its 30 "(As amended by ...)" notes stop around 1990.
2. **Lawphil title index.** The index pages load rows from `https://lawphil.net/api/public/<module>?search=<term>`, with modules `acts`, `commonwealth`, `republic`, `presidential`, `bataspambansa` and `execord`. Searched titles for the code's names and for topic words.
3. **Full-text sweep, first pass.** 54 crime and penalty words in titles gave 723 laws not yet seen. Each page was grepped for the code's name near "amend", "repeal", "insert" or "add". Found RA 8293, RA 11862 and PD 483.
4. **Full-text sweep, second pass.** 47 more title words brought the set to 3,734 laws. They target laws not about crimes, such as codes, competition, labor, banking, revenue, "Repeal" and "Anti-". Every page was grepped for an article number and the code's name near "repeal", "amended to read" or "inserted". Found PD 1179. A second grep of these pages and the saved pages for "<listed law> is hereby repealed" found RA 9165 (repeals RA 6425) and nothing else.
5. **Cross-references.** Saved pages were grepped for "amended by <law>". Found CA 273 (cited by CA 417) and EO 191 (cited by EO 214).
6. **Review.** RA 10667 came from the survey review.

Lawphil's list covers RAs up to RA 12327 (2026-11-12). No law after RA 11926 changes the code's text in any page swept.

## Repeal without revival (finding candidates)

Under contract v3 these repeals do not bring back earlier text, so no `restore` is listed. Each is a finding candidate when the text still in force comes from a repealed law.

| Article | Repealing law | Repealed law | Text still in force |
| --- | --- | --- | --- |
| 125 | EO 59 (1986-11-10), Sec. 1 | PD 1404 (1978) | The PD 1404 text, from 1986-11-10 until EO 191 expressly revives the RA 1083 text on 1987-06-10. |
| 81 | RA 9346 (2006-06-29), Sec. 1 | RA 8177 (1996) | The RA 8177 text (death by lethal injection). RA 9346 bars the death penalty, which is application, not text. |
| 190, 191, 192, 193, 194 | RA 9165 (2002-06-07), Sec. 100 | RA 6425 (1972), which repealed these articles | None. The articles stay repealed. |

## Rejected candidates

| Candidate | Reason |
| --- | --- |
| Act 4116 (1933) | Changes only Book One, Title Four headings. Contract v2 does not model headings. |
| BP 872 (1985) | Energy conservation law. ChanRobles cites "BP 872" for Arts. 210 and 211, but the bribery law is BP 871. |
| PD 1602 (1978) | Implied repeal of "provisions of Art. 195-199 ... inconsistent with this Decree". |
| PD 1613 (1979) | Implied repeal of "the provisions of Articles 320 to 326-B ... inconsistent". |
| PD 533 (1974) | Implied repeal of "the provisions of Articles 309 and 310 ... inconsistent". |
| PD 532 (1974) | Repeals "pertinent portions" of the code. No article named. |
| PD 449 (1974) | Its clause names "Section 2285 and 2286 of the Revised Penal Code", which do not exist. |
| RA 9208 (2003), RA 10364 (2013) | Art. 202 "deemed amended, modified or repealed accordingly". RA 10158 and RA 10951 later amended Art. 202. RA 11862 repeals it outright. |
| RA 9165 (2002) | Repeals RA 6425 with no express revival. Arts. 190 to 194 stay repealed. |
| EO 59 (1986), RA 9346 (2006) | Repeal an amending law with no express revival. Dropped under contract v3. |
| PD 1735 (1980) | Adds forfeiture "in addition to the penalties ... under existing law". No text change. |
| PD 818 (1975), PD 1689 (1980) | Set estafa penalties in their own text. Art. 315 is unchanged. |
| EO 65 (1945) | Suspends Art. 125 for political detainees. No text change. |
| RA 11767 (2022) | Title names Arts. 276 and 277, but Sec. 13 only exempts parents "notwithstanding" those articles. |
| Title hits about other codes | Act 3904, Act 3852, CA 140, CA 154, CA 207, CA 517, CA 602, CA 733, RA 3815, RA 6713, RA 7642, RA 8294, RA 9516, RA 11235, RA 11346, RA 12018, PD 785, PD 1660, PD 1835, BP 31, BP 70, EO 51, EO 91, EO 161, EO 277, EO 1026 and others. None changes the code. |

## Laws that only affect application

Not in the list. Each changes how the code applies, not its text.

- **RA 9346 (2006)**: its ban on the death penalty is application. Its repeal of RA 8177 does not revive the earlier Art. 81 text.
- **RA 9344 (2006), as amended by RA 10630 (2013)**: juvenile justice. Not fetched. The brief names it as application only.
- **Act No. 4103 (1933)**: the Indeterminate Sentence Law. Not fetched.
- **RA 7610 (1992)**: Sec. 5(b) sends cases with victims under twelve to Arts. 335 and 336. Sec. 10 raises penalties under Arts. 248, 249, 262, 263, 337, 339, 340 and 341 for victims under twelve.
- **PD 603 (1974)**: Art. 80 "shall be deemed modified". PD 1179 later repeals Art. 80 expressly.
- **PD 818, PD 1689, PD 1735, EO 65, RA 11767**: see rejected candidates.
- **RA 10175 (2012)**: defines cyber libel by reference to Art. 355. Page not saved.
- **Implied repeals**: PD 1602, PD 1613, PD 533, PD 1744 Sec. 2, RA 9208 and RA 10364.

## Articles marked amended in the consolidated edition with no listed law

- None. Each of the 30 ChanRobles notes maps to a listed law.
- ChanRobles cites "BP 872" for Arts. 210 and 211. The listed law is BP 871.
- ChanRobles Art. 70 says "(As amended)" with no law named. CA 217 amends Art. 70.
- `tools/survey.py notes` assigns the RA 18 and PD 767 notes to Arts. 23 and 295, because Art. 294's text cites them. Both laws amend Art. 294.

## Needs browser fetch

- None required. Every listed law has a saved page and a hash.
- Optional official copies:
  - PD 1974 and PD 1996 are saved from ChanRobles, because Lawphil has no PD after PD 1912.
  - The Senate records for RA 7659, RA 6968 and RA 10951 give publication data but return 403 to `curl`, for example `https://issuances-library.senate.gov.ph/legislative-issuance/republic-act-no-10951`.

## Deviations

- None outside the owned paths.
- `data/rpc/sources/laws/` also holds pages that are not listed laws: rejected candidates, the ChanRobles edition, E-Library publication pages and the RA 8353 PDF.

## Stubs left

- None.

## Gotchas

- `data/rpc/amendments.json` is curated by hand from the saved pages. `tools/survey.py` fetches, searches and verifies, but does not write the list. Run `uv run python tools/survey.py verify` after any edit.
- **Art. 125**: EO 191 (1987-06-10) revives the RA 1083 text. EO 272 then amends it.
- **EO 187** restores the text as it stood before PD 38, PD 942, PD 970, PD 1834, PD 1974 and PD 1996. For Art. 142 that is the CA 202 text.
- **Same-day laws**: RA 1083 and RA 1084, RA 4202 and RA 4363, PD 969 and PD 970, Act 3999 and Act 4000. No pair touches the same article.
- **RA 10159 and RA 10158** now sort by effective date (2012-05-02, then 2012-05-29), not by approval.
- **RA 10951** Sec. 7 reads "Article of the same Act" with no number. Its quoted text is Art. 140.
- **RA 1084** says "Section 267". It means Art. 267.
- **RA 6425** heading says April 4, 1972. Its signature block says approved March 30, 1972. The list uses March 30.
- **RA 11862** page says approved 23 June 2022. Lawphil's index row says 2022-06-02. The list uses the page.
- Lawphil pages carry injected markers inside the text, such as `1aшphi1`, `ℒαwρhi৷` and `(awÞhi(`. Strip them before using the text.

## Proposed learnings

- Check every listed law against its saved page with `uv run python tools/survey.py verify` | the `sha256` is the only link from a list entry to its text | `data/rpc/` | yes (`tests/test_amendments.py::test_source_saved`)
- Read "Article N of Act No. 3815" in a repealing clause as express and "the provisions of Articles N" as implied | contract v2 draws the line there | `data/rpc/amendments.json` | no

## Verification

- `uv run pytest -q`: 194 passed, 1 skipped.
- `uv run python tools/survey.py verify`: 123 pages, 83 laws, 0 failures.
- Every listed law's approval date appears in its saved page text (scripted check).

## Size

- Estimated M, actual M.
- Risk estimated medium, measured medium. The list matches three source types and a 3,734-page full-text sweep. The open questions are legal readings, and a few effective dates rest on secondary sources.

## Landed

- Commit `40bbb18` on `main`, 2026-12-11. User approved the list at the gate the same day.
