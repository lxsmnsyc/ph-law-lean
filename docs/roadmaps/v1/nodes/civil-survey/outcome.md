# civil-survey outcome

## Built

`data/civil/amendments.json` lists 7 laws that changed the text of RA 386, with 306 article changes (1 + 1 + 15 + 1 + 1 + 254 + 33). It follows `amendment-list` v3 and is sorted by `effective`.

| id | effective | changes |
| --- | --- | --- |
| ra6268 | 1969-06-18 (Sec. 2 sets effect before approval, 1971-06-19) | amend 78 |
| ra6514 | 1972-07-22 | amend 95 |
| pd603 | 1975-06-10 (six months after approval) | repeal 334-348 (adoption) |
| pd1755 | 1980-12-24 | amend 1146 |
| eo200 | 1987-06-29 (Official Gazette issue date) | amend 2 |
| eo209 | 1988-08-03 (MC No. 85) | repeal 52-215, 255-304, 311-333, 349-355, 397-406 (254 articles) |
| ra11057 | 2018-08-17 (approval date, as the contract requires; the real date is after 2018-09-01) | repeal 2093-2123 (pledge) and 2140-2141 (chattel mortgage) (33 articles) |

The saved pages are in `data/civil/sources/` with their hashes in `SHA256SUMS`. `tests/test_civil_survey.py` checks the contract. It also reads each law's amending or repealing clause from its saved page and checks that the listed articles match it exactly, including the expanded Family Code title ranges.

## Where

- `data/civil/amendments.json`
- `data/civil/sources/{ra6268,ra6514,pd603,pd1755,eo200,eo209,ra11057}.html` and `SHA256SUMS`
- `tests/test_civil_survey.py`

## Deviations

- `tools/survey.py civil` needs `data/civil/instrument.json`, which `civil-base` owns. I wrote a minimal one locally to run the tool and did not commit it. `test_survey_verify_passes` skips until `civil-base` lands.
- No other files touched.

## Stubs

- `test_articles_exist_in_base_text` skips until `data/civil/versions/1950-*.json` exists. Once it does, it checks that every listed article is in the base text. The title ranges in the test (`BOOK1_TITLES`) come from the Lawphil RA 386 page. `civil-base` should confirm them.

## Gotchas

- The brief's URL `ra1950/ra_386_1950.html` returns 404. RA 386 is at https://lawphil.net/statutes/repacts/ra1949/ra_386_1949.html.
- That page is not purely as enacted. Art. 1146 is printed as amended by PD 1755, with the note "(As amended by PD No. 1755, Dec. 24, 1980.)". `civil-base` must restore the 1950 text of Art. 1146 (two numbered actions, no Martial Law paragraph). The other listed articles (2, 78, 95, the Family Code titles, 2093-2141) are the 1950 text on that page.
- Lawphil's EO 209 page numbers the repealing clause "Article 253" and the effectivity clause "Article 265". The official numbering is Art. 254 and Art. 257. The test matches the clause text, not the number.
- Title XI of Book I (Arts. 311-355) contains Chapter 5, Adoption (Arts. 334-348), which PD 603 had already repealed. EO 209 is listed as repealing only the remaining articles of Title XI, so no article is repealed twice.
- RA 6268 takes effect "as of June 18, 1969", two years before its approval. That is the day the original twenty-year period in Art. 78 ended.
- **For civil-edits: decide the new text of Art. 2 (EO 200) and state the decision in your outcome.** EO 200 Sec. 1 replaces the first sentence of Art. 2. The law says nothing about the second sentence ("This Code shall take effect one year after such publication."), which was spent in 1950. Keeping it or dropping it are both readings. The usual consolidated edition prints only the Sec. 1 sentence.
- **For civil-replay: RA 6268 takes effect before it was enacted.** Its `effective` date is 1969-06-18 and its approval date is 1971-06-19. The replay must show the amended Art. 78 from 1969-06-18 on purpose, and must not treat the date as an error.

## For the gate: doubtful entries

- **ra11057 (PPSA), narrowed at the gate.** Sec. 66 reads: "The following laws, and all laws ... which are inconsistent with the provisions of this Act, are hereby repealed, amended, or modified accordingly: ... (b) Articles 2085-2123, 2127, 2140-2141, 2241, 2243, and 2246-2247 of Republic Act No. 386". It gives no new text. Ruling: `repeal` only for the articles the Act wholly replaces, pledge (Arts. 2093-2123) and chattel mortgage (Arts. 2140-2141). The other named articles are leads for civil-refs (below). Effective date: the law takes effect 15 days after publication in two newspapers, and the newspaper date was not found. The Official Gazette printed the law on 2018-09-03, so the real effective date is after 2018-09-01, about 2018-09-18. The contract requires a date and says to use the approval date when publication is not found, so `effective` is 2018-08-17. Sec. 68 defers implementation until the registry operates.
- **eo200, listed as amend of Art. 2.** Sec. 2 says Art. 2 is "repealed or modified accordingly", and the whereas clause says it "should accordingly be amended". WIPO Lex lists EO 200 as an amending law. Effective date: the Official Gazette citation 83 OG No. 26, 3038-A is dated June 29, 1987 (Supreme Court E-Library). The release date of that issue is not confirmed.

## Laws left out, with reasons

- **RA 9048 (2001) and RA 10172 (2012).** The title of RA 9048 says "amending for this purpose Articles 376 and 412 of the Civil Code", but no section gives new text for either article. Its Sec. 13 is a general repeal of inconsistent laws. RA 10172 amends RA 9048 only. Consolidations note both laws under Arts. 376 and 412. Lead for `civil-refs`: Arts. 376 and 412 still require a judicial order, but RA 9048 lets the civil registrar make some changes without one. Leaving it out was confirmed at the gate.
- **EO 227 (1987), RA 6809 (1989), RA 8533 (1998), RA 9858 (2009), RA 10572 (2013).** These laws amend the Family Code only. RA 6809 only cites Art. 2180 of the Civil Code.
- **PD 603 Art. 5.** It restates the start of civil personality "subject to the requirements of Article 41 of the Civil Code" and does not amend Art. 40 or 41. Some consolidations note it under Art. 40.
- **RA 8552 (1998), RA 11222 (2019), RA 11642 (2022).** These are adoption laws with general repealing clauses. The Civil Code articles on adoption were already gone (PD 603).
- **RA 11596 (2021).** Child marriage law. It refers to the Family Code and has a general repealing clause.
- **RA 7192 (1992).** Sec. 12 repeals "the provisions of Republic Act No. 386 ... and of Executive Order No. 209 ... inconsistent herewith". No article is named, so this is an implied repeal.
- **RA 10951 (2017), PD 1529 (1978), PD 442 Labor Code (1974), RA 10142 (2010), RA 9285 (2004), RA 8293 (1997), RA 3844 (1963), RA 1199 (1954), RA 6657 (1988), RA 7160 (1991), RA 9710 (2009), RA 10361 (2013).** None names a Civil Code article in an amending or repealing clause.
- **RA 876 (1953).** The Arbitration Law keeps Chapters 1 and 2 of Title XIV in force and repeals nothing in the Code.
- **Bills.** Several bills to amend Arts. 13, 867-870, 1403, 2206 and others are pending. None was found enacted.

## Implied repeals and suspensions: leads for civil-refs

- **Family Code vs. Book I titles it did not name.** Title VII (The Family, Arts. 216-254, including the family home) is covered by Family Code Arts. 149-162. Title XII (Care and Education of Children, 356-363), Title XIII (Surnames, 364-380) and Title XIV (Absence, 381-396; compare Family Code Art. 41) overlap the Family Code in part. All are caught only by Art. 254's "inconsistent herewith" clause.
- **RA 6809** set the age of majority at 18 by amending Family Code Art. 234. Civil Code references to "twenty-one years" outside the repealed Title XV still stand.
- **EO 209 Art. 254, "as amended".** The clause repeals Title XI "as amended", which includes the PD 603 adoption articles. It is a fossil-style reference.
- **RA 9048 / RA 10172** vs. Arts. 376 and 412 (above).
- **PD 1067 Water Code (1976) Art. 100(a)** repeals the Civil Code provisions "on ownership of waters, easements relating to waters, use of public waters and acquisitive prescription on the use of waters, which are inconsistent with the provisions of this Code". It names no articles. `civil-refs` has to find the Book II articles on waters and water easements. I did not check the article numbers.
- **RA 9653 Rent Control Act (2009) Sec. 12** suspends Art. 1673(1) for covered residential units during its effectivity. Earlier rent control laws (BP 877, PD 20) did the same. This is a suspension, not an edit.
- **RA 11057 Sec. 66 (b), articles named but not repealed.** Arts. 2085-2092 (common to pledge and mortgage) and 2127 (real mortgage) still govern real estate mortgages. Arts. 2241, 2243 and 2246-2247 cover preferences that are not security interests. Sec. 66 "amended, or modified" these articles "accordingly" and gives no new text. Arts. 2242 and 2244, which Sec. 66 does not name, should also be checked against RA 11057 and RA 10142 Sec. 133.
- **Labor Code Art. 110 (as amended by RA 6715)** vs. Art. 2244. Art. 110 gives workers' wages and monetary claims first preference in bankruptcy or liquidation. That conflicts with the order of preference in Art. 2244.
- **Administrative Code of 1987 (EO 292).** Book I Sec. 31 (legal periods) changes the length of a year in Art. 13. Book I Sec. 18 restates Art. 2 on when laws take effect. Its repealing clause, Book VII Sec. 27, is a general repeal that names no article.
- **PD 1083 Muslim Code (1977) Art. 187.** The Civil Code applies suppletorily to Muslim personal law, which is an implied limit on Book I.
- **Labor Code (PD 442) repealing clause** vs. the Civil Code articles on household service and labor contracts (Arts. 1689-1712). It names no articles.
- **Legal interest (Art. 2209)** has been changed by Central Bank and BSP circulars under the Usury Law, not by a text edit.
- **PD 1755 / Art. 1146** has a one-year period for actions arising from Martial Law. It is a candidate for a "spent" finding.
- **Effectivity of RA 386.** WIPO Lex gives 1950-08-30. That date belongs to `civil-base`.
