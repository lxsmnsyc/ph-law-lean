# Outcome: labor-survey

`data/labor/amendments.json` lists 42 laws that changed the text of the Labor Code (PD 442) and 382 changes: 341 amend, 24 insert, 17 repeal, on 212 article ids. The laws are 18 RAs, 16 PDs, 4 BPs and 4 EOs, sorted by effective date (1974-11-01 to 2019-10-01). Every law's Lawphil or E-Library page is saved under `data/labor/sources/` with its SHA-256 in `SHA256SUMS`; `survey.py labor verify` passes (with a throwaway `instrument.json`, see Gotchas). The 26 `sc-elibrary-*.html` pages carry the publication lines used for the dates. PD 442 itself is not saved here.

## The list

By effective date: PD 570-A, PD 626, PD 643, PD 850, PD 865-A, PD 891, PD 1367, PD 1368, PD 1412, BP 32, PD 1641, BP 70, PD 1691, PD 1692, PD 1693, BP 130, BP 227, PD 1920, PD 1921, PD 2018, EO 47, EO 111, EO 179, EO 252, RA 6715, RA 6725, RA 6727, RA 7641, RA 7655, RA 7730, RA 7700, RA 8558, RA 9347, RA 9481, RA 10151, RA 10361, RA 10396, RA 10395, RA 10741, RA 10757, RA 10789, RA 11360.

Largest entries: PD 850 (72 changes), PD 570-A (48), PD 626 (47), RA 6715 (40), BP 130 (20). Repeals: BP 130 (Arts. 220, 228, 265), RA 10151 (130, 131), RA 10361 (the 12 articles of Chapter III, Arts. 141 to 152). Inserts: PD 570-A (19), PD 850 (96), PD 1368 (208-A), RA 6715 (253-A, 262, 262-A, 262-B, 265), RA 9481 (six -A articles), RA 10151 (155-A to 155-H), RA 10396 (228), RA 10789 (287-A).

## Numbering (read this first, `labor-edits` and `labor-base` depend on it)

The Code changed its numbers by law, so no single "original numbering" exists. The ids are the pre-2015 numbers of the Lawphil consolidated text (`pd_442_1974.html`: 302 articles, Art. 217 Labor Arbiters, Art. 282 termination). That page is the text of PD 442 "as amended", not the text as promulgated; its notes stop at 1994. The stages:

1. PD 442 as promulgated, 1974-05-01. Not on Lawphil and not saved. Its numbers run past 340 (PD 570-A prints "Art. 342. Repealing clause").
2. PD 570-A (1974-11-01) renumbers parts of Books I, II and V.
3. PD 626 Sec. 6 (1975-01-01) renumbers the whole Code consecutively. Its Book IV articles are 164 to 207; the final numbers are 166 to 209.
4. PD 850 (1975-12-16) adds Art. 96 (service charges), so Books III and IV and Book V up to Art. 230 are one lower in PD 850, PD 891 and PD 1691 than the final numbers.
5. From PD 1367 (1978) the numbers are final for Books I to IV. In Book V, laws of 1978 to 1986 (PD 1367 Art. 244, BP 70, BP 130, BP 227, EO 111) print numbers one higher than the final ones from Art. 244 on. EO 111 Sec. 10 ordered the renumbering; the final numbers appear in RA 6715 (1989).
6. 2015: DOLE Department Advisory No. 01, s. 2015 ("Renumbering of the Labor Code of the Philippines, as amended") renumbers the whole Code. It is published by DOLE (the Labor Code note on dole.gov.ph and the renumbered Labor Code PDF on bwc.dole.gov.ph; the secondary copies disagree on its date, July 21 or 27, 2015). RA 10151 Secs. 3 and 5 started it (they renumber Book III and Book IV articles "accordingly"), and RA 10741 Sec. 3 names the advisory. It changes no words, so it is not an entry. RA 10741, RA 10757 and RA 10789 print 2015 numbers (220 and 222, 302, 302-A); the ids are 213 and 215, 287, 287-A.

Each law that prints another number is mapped by article heading (see each `evidence`). Where I am least sure:
- PD 570-A Book I: its new Art. 20 (immigrant workers) is listed as insert 19 and its Art. 21 (Seamen Board) as 20, by position. PD 850 rewrote all of them.
- PD 570-A Art. 97 (statutory minimum wages) is listed as 99 (regional minimum wages), by position.
- PD 570-A Sec. 18 repeals old Art. 81. After the renumbering of Secs. 15 to 17 the number 81 belongs to old Art. 80 (Eligibility for apprenticeship), so the repeal has no id and is not listed. A replay from the promulgated text must carry it.
- PD 570-A Sec. 64 is a clause with no printed text on Lawphil. Listed as 290 (Offenses).
- PD 626 replaces the whole of Title II and Title III of Book IV, so each new article is an `amend`; the old articles' ids are not in the list and not repealed. PD 626 Art. 336 is listed as 296 by offset (the heading no longer exists).
- PD 850 Sec. 9 (wage studies) is listed as 120; RA 6727 replaced it.
- BP 130 Secs. 9 and 10 (grievance machinery, voluntary arbitration) are listed as 260 and 261. RA 6715 later merged them.
- EO 111 Sec. 5: see Open questions.

`contracts/amendment-list.change-request.md` asks the contract to say which numbering `article` uses.

## Laws in force on or before the Code's effectivity (for `labor-base`)

The Code was promulgated 1974-05-01 and Art. 2 sets effect six months after, so 1974-11-01 (lexifina agrees). Only PD 570-A has an effective date on or before that day: 1974-11-01, the same day. No law between 1974-05-01 and 1974-10-31 changed the Code (PD 570, 1974-10-30, is the Tondo Foreshore Authority). So the Code was in force with PD 570-A's text from its first day. `labor-base` should choose between (a) the promulgated text, with PD 570-A as the first edit (the list does this), and (b) the Code as in force on 1974-11-01, which needs the promulgated text anyway to apply PD 570-A's renumbering. The Lawphil page has neither; it is the text after PD 570-A, PD 626 and later laws, and it does not keep repealed articles' text except for four bracketed ones (BP 130 Arts. 220 and 228, EO 111 two federation articles). The promulgated text must come from another source. Recommendation: (a), with a source for the promulgated text found first; if none is found, make the base the Lawphil text and say that the first edits are lost.

## Left-out laws and implied repeals

Saved pages for the left-out laws are in `data/labor/sources/` (the test `test_left_out_pages_saved` keeps them).

- PD 608 (1974-12-18): suspends the effect of Titles II and III of Book IV until 1975-01-01. Changes how the code applies, not its words.
- PD 823 (1975-11-03): bans strikes, lockouts and foreign help to unions. Sec. 14: "shall form part of the Labor Code", but it amends no article and prints none. Its rules (printed on the same page) are not text of the Code.
- PD 865: amends Sec. 32 of PD 705 (Forestry Code). The lead was wrong. Its neighbour PD 865-A (1975-12-31) is an entry: it amends Art. 286 in PD 850's numbering, listed as 296.
- PD 1391 (1978-05-29): changes Book V (NLRC from seven to ten members, appeals to the Secretary eliminated, the 60-day freedom period) in numbered paragraphs that name no article and print no text. Implied; the articles are 213 to 215, 223 and 232 (final numbers). Open question.
- EO 126 (1987-01-31): Sec. 19(c) reorganizes the ECC to add the ECC Executive Director as ex-officio member. Names no article. The Lawphil PD 442 page notes it on Art. 176. Implied; open question.
- EO 247 (1987), EO 797 (1982): reorganize the POEA and the Ministry (EO 797 Sec. 10 abolishes the Bureau of Employment Services, the Seamen Board and the OEDB). They name no article. Arts. 15, 17 and 20 to 24 are affected by implication.
- EO 950 (1984): "reinstate the exemptions granted to labor organizations under Article 242". The exemption was removed by PD 1395 and EO 860, customs decrees that name no Code article, so no text changed and there is nothing to restore.
- RA 6640 (1987): wage increases; names no article. Supersedes the statutory minimum wage rates by implication.
- RA 8042 (1995): cites Arts. 13(f) and others by reference and amends none. Its illegal recruitment section supersedes Art. 38 and its penalties supersede Art. 39 by implication.
- RA 11058 (2018): cites Arts. 128, 168, 171 and amends none.
- RA 11210 (2019): expanded maternity leave. Names no article. Art. 133 is superseded by implication.
- Checked, no express amendment (pages not saved): RA 7796 (TESDA), RA 8759, RA 11641 (DMW Act), RA 9231, RA 9710, RA 10022, RA 10653, RA 10911, RA 11165, RA 11199, RA 6971, RA 7322. RA 7796 and RA 11641 supersede parts of Books I and II by implication.
- Not Labor Code laws: BP 442, RA 442 and the other number matches from `survey.py search`.

Leads confirmed as entries: all others on the brief's list. PD 1920 and PD 1921 are on no list in the brief; lexifina and the Lawphil notes led there. PD 1412's clause names Arts. 12(f) to 38 but its quoted block also prints Art. 41; it is listed (open question).

## Dates that differ from lexifina

`in_force_days` in `data/lexifina/laws.csv` is the effective date. `data/dates-check.json` explains every difference (the keys of executive orders carry the year, `eo-47-1986`). 31 of 41 dates match or are explained. Entries added there: 2 ours-wrong (fixed), 1 reading for EO 47, 1 reading for RA 6727, 3 theirs-wrong, 5 missing.

Dates fixed in `data/labor/amendments.json` after the first commit (the executive orders "take effect immediately" are read from publication, as for RPC EO 62, EO 187, EO 191 and EO 200):
- EO 47: 1986-09-10 became 1986-10-13 (82 OG No. 41, 4822, October 13, 1986). Lexifina still counts from signing, so it stays a reading entry.
- EO 252: 1987-07-25 became 1987-08-03 (83 OG No. 31, 3528-56 Supp., August 3, 1987). Now matches lexifina.
- EO 179: 1987-06-01 became 1987-06-08 (83 OG No. 23, 2707, June 8, 1987). Lexifina has no row, so it is a `missing` entry and not a `fixed` one (the contract test allows `fixed` only for a date that matches or is a reading). Its E-Library heading prints June 07, 1987, the Lawphil page says "Done ... 1st day of June"; the approved date stays 1987-06-01.
- The pages `sc-elibrary-eo47.html`, `sc-elibrary-eo179.html`, `sc-elibrary-eo252.html` were added.

EO 47 and EO 111 were not flagged at first because my first comparison keyed them as `eo-47` instead of `eo-47-1986`; lexifina has rows for both. EO 111 matches (1987-03-03).

Explained differences:
- RA 6727 (reading): ours 1989-06-30, lexifina 1989-07-04. The E-Library line lists one newspaper (Globe, 1989-06-15) and the Official Gazette of 1989-06-19, which gives 07-04. The Act's implementing rules (on the Lawphil page) say two newspapers published it on 1989-06-15 and that it takes effect on 1989-07-01. We count fifteen days from 06-15. Three readings: 06-30, 07-01, 07-04.
- RA 10361, RA 10395, RA 10396 (theirs-wrong): the clause allows two newspapers and the E-Library line names two on one date (2013-01-25, 03-27, 03-22). Lexifina counts from the Official Gazette (2013-04-30, 06-11, 06-11), as for the family survey's RA 9858.
- Missing rows: PD 1368, PD 1921, PD 2018 (publication date not found, approval used), EO 179, RA 8558.
- RA 10151: same date as lexifina (2011-08-16, from the Official Gazette). The clause names two national newspapers only and the line lists one (Manila Bulletin, 2011-06-27), so counting from it gives 2011-07-12. Same reading as the family survey's RA 10572 but the opposite choice; the Official Gazette is the first proof of complete publication.
- BP 130: approved date. Lawphil says 1981-08-14; E-Library and lexifina say 1981-08-21. 08-21 kept; effective on approval.
- PD 850: Lawphil heading 1975-12-16, "Done" line says the 6th of December. 12-16 kept (lexifina).
- PD 1641 and PD 626 take effect after approval by their own clauses (1980-01-01, 1975-01-01); lexifina agrees.
- RA 7655, 7700, 9347: one newspaper listed, so the Official Gazette date plus fifteen days (as lexifina).

## Open questions

1. Numbering basis (above, and the change request). Does the contract adopt "numbering of the base text"?
2. Which promulgated-text source will `labor-base` use? Without it PD 570-A's renumbering and Sec. 18 repeal cannot be replayed.
3. PD 1391 and EO 126 Sec. 19(c) change text without naming an article. The Lawphil notes treat EO 126 as an amendment of Art. 176. Treated as implied here. If they should be edits, the ids are 213 to 215, 223, 232 (PD 1391) and 176 (EO 126), and each needs a reading of what the text becomes.
4. EO 111 Sec. 5 repeals "the provisions of Article 258 and the second paragraphs of Article 239 and 241" on the one-union-one-industry policy. The Lawphil page shows two federation articles (Arts. 237 and 238 in its headings) as "Repealed by Executive Order No. 111", which the order does not name by number. Only 239 and 241 are listed (as amend). The two bracketed articles may need a repeal entry, and Art. 238 appears twice on the Lawphil page (once repealed, once current), which RA 9481 Sec. 3 then amends.
5. RA 6727 Art. 125 (Freedom to bargain): the Lawphil notes cite RA 6727, but Sec. 3 names Arts. 99, 120 to 124, 126 and 127 and prints no Art. 125. Not listed.
6. RA 6727's Arts. 120 to 127 are "incorporated"; listed as amend because the Code already had wage articles there. If they were new, they are inserts.
7. PD 1412 Art. 41: printed, not named in the clause. Listed.
8. RA 6727 date: see above. PD 2018 has no publication date; if one is found, move its date.

## Gotchas

- `tools/survey.py labor ...` needs `data/labor/instrument.json`, which `labor-base` writes. This node ran with a throwaway copy and did not commit it. `test_survey_verify_passes` skips until `labor-base` lands it. Run `survey.py labor verify` after merging both.
- The saved Lawphil pages of this era are cp1252 pages with `�` for curly quotes; read them as text only.
- Lawphil's PD 442 page keeps no earlier wording of amended articles, and only four repealed articles survive in brackets. Do not use it to find an earlier text.
- RA 6727's Lawphil page also prints its implementing rules. They are not part of the law; only the clause that states the effective date is used.
- Lawphil "approved" dates are not always the signing date (BP 130). Check the E-Library heading.
- The Lawphil index has no page for PD 1920 and PD 1921, and none for RA 8558 under the Labor Code search term. E-Library ids: PD 1920 is `showdocs/26/22108`, PD 1921 is `26/22109`, RA 8558 is `2/3838`, EO 111 is `5/8544`.
- Several amending laws quote their own earlier amendments (PD 643 amends PD 570-A, not the Code). PD 643's ids are the Code articles PD 570-A touched.
- PD 570-A has id `pd570a` and number `570A` (no hyphen), because `tools/dates_check.py` reads ids with `([a-z]+)(\d+[a-z]?)` and lexifina's key is `pd-570a`. The page is `pd570a.html`.
