# Outcome: nirc-survey

## Built

- `data/nirc/amendments.json`: 32 laws that changed the text of RA 8424, sorted by effective date (`amendment-list`, with section ids in `article`).
- `data/nirc/sources/ra<number>.html`: 32 saved pages and `SHA256SUMS`. `survey.py nirc verify` reports 32 pages, 32 laws, 0 failures. RA 8424's own page is not saved here (`nirc-base`).
- `tests/test_nirc_survey.py`: contract tests (entry shape, sorted, saved pages and hashes, insert before later change, no amend after repeal, date evidence, every saved page is listed).
- Gate: the user reviews this list before edits are extracted.

### Laws listed

Changes are `amend` unless marked insert or repeal. "Effective" follows the law's own clause or a reported publication date; where neither was found it equals the approved date and the entry's `evidence` says so (marked *).

| Law | Title | Approved | Effective | Sections |
| --- | --- | --- | --- | --- |
| RA 9224 | Rationalizing the Excise Tax on Automobiles | 2003-08-29 | 2003-08-29 * | 149 |
| RA 9238 | Services out of VAT; gross receipts tax on banks and finance companies back | 2004-02-05 | 2004-01-01 | 108, 109, 121, 122 (121 and 122 "restored with amendments", listed as amend, see Gotchas) |
| RA 9243 | Rationalizing the Documentary Stamp Tax | 2004-02-17 | 2004-02-17 * | 174-180, 183, 186, 199 (all amend; renumbering, see Gotchas) |
| RA 9294 | Restoring tax exemption of OBUs and FCDUs | 2004-04-28 | 2004-04-28 * | 27, 28 |
| RA 9334 | Excise tax on alcohol and tobacco | 2004-12-21 | 2005-01-01 | 131, 141-145, 288 |
| RA 9337 | Expanded VAT law | 2005-05-24 | 2005-07-01 | 27, 28, 34, 106-114, 116, 117, 119, 121, 148, 151, 236, 237, 288 |
| RA 9361 | Excess input tax, Sec. 110(B) | 2006-11-21 | 2006-11-21 * | 110 |
| RA 9504 | Personal exemptions, minimum wage earners | 2008-06-17 | 2008-06-17 * | 22, 24, 34, 35, 51, 79 |
| RA 9648 | DST exemption for listed shares | 2009-06-30 | 2009-03-20 | 199 |
| RA 10001 | Taxes on life insurance policies | 2010-02-23 | 2010-02-23 * | 123, 183 |
| RA 10021 | Exchange of Information on Tax Matters Act | 2010-03-08 | 2010-03-08 * | 6, 71, 270 |
| RA 10026 | Local water districts exemption | 2010-03-11 | 2010-03-11 * | 27; insert 289-A |
| RA 10351 | Excise tax on alcohol and tobacco | 2012-12-19 | 2012-12-19 * | 8, 131, 141-145, 288 |
| RA 10378 | International carriers, reciprocity | 2013-03-07 | 2013-03-07 * | 28, 109, 118, 236 |
| RA 10653 | 13th month pay ceiling | 2015-02-12 | 2015-02-12 * | 32 |
| RA 10864 | Raw sugar, Sec. 109 | 2016-06-10 | 2016-06-10 * | 109 |
| RA 10963 | TRAIN | 2017-12-19 | 2018-01-01 | 73 amended (5, 6, 24, 25, 27, 31-34, 51, 52, 56-58, 74, 79, 84, 86, 90, 91, 97, 99-101, 106-110, 112, 114, 116, 127-129, 145, 148, 149, 151, 155, 171, 174, 175, 177-183, 186, 188-197, 232, 236, 237, 249, 254, 264, 269, 288); insert 51-A, 148-A, 150-A, 150-B, 237-A, 264-A, 264-B, 265-A; repeal 35, 62, 89 |
| RA 11213 | Tax Amnesty Act (Sec. 24 amends Sec. 270) | 2019-02-14 | 2019-02-14 * | 270 |
| RA 11256 | Gross International Reserves (gold) | 2019-03-29 | 2019-03-29 * | 32, 151 |
| RA 11346 | Tobacco, heated tobacco, vapor excise | 2019-07-25 | 2020-01-01 | 144-147, 152, 164, 260, 262, 263, 265, 288, 289; insert 263-A, 265-B, 288-A |
| RA 11467 | Alcohol, tobacco, vapor follow-up | 2020-01-22 | 2020-01-01 | 109, 141-144, 147, 152, 263, 263-A, 265, 288-A; insert 290-A |
| RA 11534 | CREATE | 2021-03-26 | 2021-04-11 | 20, 22, 25, 27, 28, 34, 40, 57, 109, 116, 204, 290, 291, 292; insert 293-311; repeal 29 |
| RA 11590 | Offshore gaming taxes | 2021-09-22 | 2021-10-08 | 22, 25, 27, 28, 106, 108, 288; insert 125-A |
| RA 11635 | Sec. 27(B) educational institutions and hospitals | 2021-12-10 | 2021-12-10 * | 27 |
| RA 11976 | Ease of Paying Taxes | 2024-01-05 | 2024-01-22 | 40 sections: 21, 22, 34, 51, 56-58, 76, 77, 81, 90, 91, 103, 106, 108-120, 128, 200, 204, 229, 235-238, 241-243, 245, 248, 269 |
| RA 12023 | VAT on digital services | 2024-10-02 | 2024-10-18 | 105, 108-110, 113-115, 128, 236, 288; insert 108-A, 108-B |
| RA 12066 | CREATE MORE | 2024-11-08 | 2024-11-28 | 27, 28, 32, 34, 57, 106, 108, 109, 112, 135, 237, 237-A, 269, 292-297, 300, 301, 308-311; insert 135-A, 295-A, 296-A, 297-A |
| RA 12079 | VAT refund for non-resident tourists | 2024-12-06 | 2024-12-24 | insert 112-A |
| RA 12214 | Capital Markets Efficiency Promotion | 2025-05-29 | 2025-05-29 * | 22, 24, 25, 27, 28, 32, 34, 38, 39, 42, 51, 52, 56, 57, 127, 149, 174, 176, 179, 190, 199, 258 |
| RA 12235 | Denatured alcohol, Secs. 134 and 168 | 2025-08-29 | 2025-08-29 * | 134, 168 |
| RA 12253 | Large-scale metallic mining fiscal regime | 2025-09-05 | 2025-09-20 | 34, 287; insert 151-A to 151-D, 287-A |
| RA 12316 | Suspend or reduce petroleum excise | 2026-03-25 | 2026-04-09 | 148 |

### Laws considered and left out

| Law | Reason |
| --- | --- |
| RA 8761, RA 9010 | Amend Sec. 5 of RA 8424, the date VAT on certain services starts. That is not a section of the Code (RA 9238 later repeals the item). They change when VAT applies, not Code text. See doubts. |
| RA 9182 (SPV Act) | Grants tax privileges in its own text; no Code section changed. |
| RA 9281 | Amends Secs. 109 and 112 of RA 8435 (AFMA), not the Code. |
| RA 9335 (Attrition Act) | Rewards fund; no Code section changed. |
| RA 9480 (2007 amnesty) | Grants relief without rewriting a section. |
| RA 10708 (TIMTA) | Reporting law; no Code section changed. |
| RA 10754 (PWD benefits) | Amends RA 7277 Sec. 32, not the Code. |
| RA 12312 (2025-10-23, offshore gaming ban) | Sec. 18 expressly repeals RA 11590, which put text into Secs. 22, 25, 27, 28, 106, 108, 125-A and 288(G). No other section of RA 12312 changes Code text (the page names the Code only in the title of RA 11590). Under the contract a repeal of an amending law with no express revival is not listed. Lead for a finding: Code text still in force that comes from the repealed RA 11590. |
| RA 11569, RA 11956 | Extend the estate tax amnesty by amending Secs. 6 and 4 of RA 11213 (the Act's own sections); no Code section changed. |
| RA 11953 (New Agrarian Emancipation Act) | Its Sec. 7 excludes land awarded to agrarian reform beneficiaries from the gross estate in its own text. I read the page: it does not name or rewrite any Code section. Lead for a finding: it changes how the estate tax applies without changing Code text. |
| EO 114, EO 125 (2026) | Suspend petroleum excise under the Sec. 148 authority; no text change. |

## Deviations

- While `nirc-base` was not yet on main I ran the survey tool with a minimal local `instrument.json` that I did not commit. After the rebase the real one is used and `test_survey_verify_passes` runs.
- RA 11256: not on Lawphil. The saved page is from digest.ph (`ra11256.html`).
- Dates not in the saved pages (publication dates) come from web summaries (PwC, KPMG, EY, Grant Thornton, Bloomberg Tax, PSE). The evidence field names them.
- The contract test for rpc requires `approved <= effective`. Three listed laws take effect before approval by their own clause (RA 9238, RA 9648, RA 11467); the nirc test allows it when the evidence says so.

## Stubs left

- Publication dates for 17 laws (marked *): `effective` is the approved date. Only matters if two laws amend one section within a year; no such pair is affected. The edits node can refine.

## Gotchas

- Renumbering rule for the edits node: `changes` lists the final id that holds new text. Moved text is a rewrite of each id. RA 9243: old Sec. 174 is deleted, old 175 to 180 move to 174 to 179 as the law says, and a new Sec. 180 is inserted; ids 174 to 180 are all `amend` because id 180 already existed in RA 8424.
- RA 11534 (CREATE): the new Title XIII takes ids 291 to 311. Ids 291 and 292 existed (old Repealing Provisions, Separability Clause), so they are `amend`. The law says only that the old Titles XIII and XIV "shall re-sectioned accordingly" and gives no new numbers, so the old text is not under any other listed id. The edits node must decide where it goes.
- RA 9238 Secs. 121 and 122: the law says "restored with amendments". No law in this list removed them: RA 8424 as saved has both, RA 8761 and RA 9010 only move the start of VAT on bank services to 2003, and RA 9238 Sec. 6 repeals those two items. With no earlier removal there is no text to bring back, so they are `amend`. Lead for a finding: Secs. 121 and 122 were displaced by VAT from 2003-01-01 without an express repeal.
- RA 11256: the saved page is from digest.ph, which is not an official source. I could not reach a second source (Lawphil has no page; the Senate PDF and the Gazette return 403). Its title, approval date and sections match the title given in a PwC/Senate search result.
- Subsection repeals (Sec. 34(K) in RA 11976, Sec. 288(B) and (C) in RA 11346) are `amend` of the section.
- Titles vs. bodies disagree in two laws: RA 12214 title says Sec. 259 but the body amends Sec. 258; RA 11976 title says Sec. 169 but the body amends 242 and 269(j) and not 169.
- The index search misses laws whose titles do not name the Code. RA 11256 and RA 11534 were found by cross-check.

## Doubts for the gate

- RA 8761 and RA 9010 (out): their only change is the start date of VAT on certain services. If you want every law that changed when the Code applies, add them.
- RA 12214 effective date (known gap): the page says after 15 days following complete publication; reports give publication 2025-06-04 (Manila Bulletin, PSE circular) and 2025-06-09 (Gazette, KPMG), and KPMG says the law takes effect 2025-07-01, which does not follow from either date. No reliable source fixes it, so the entry uses approved, "not confirmed".
- RA 12066: Lawphil shows approval 2024-11-08; news reports say it was signed 2024-11-11. RA 12079: page shows 2024-12-06; news says 2024-12-09. Both kept as the page says.
- RA 12079 and RA 12316: clause "after fifteen days" could give one day later than the reported dates.
- RA 9337: effective 2005-07-01 by its clause; the 12 percent rate and some parts began later under a court order.
- RA 9648: effective 2009-03-20 is before approval 2009-06-30, by its own clause.
- RA 11467: effective 2020-01-01 is before approval 2020-01-22, by its own clause.
- RA 11213: listed only because Sec. 24 amends Sec. 270.
- RA 9243, RA 11534, RA 9238: renumbering and "restored", see Gotchas.
- Possible misses: a law that amends the Code in its body without naming it in the title and without appearing in the BIR or consolidated-edition lists. `nirc-replay`'s comparison with the consolidated text should catch them.

## Proposed learnings

- A new instrument's survey needs a second source besides the statute index | the index missed RA 11256 and RA 11534 by title | `data/` surveys | no

## Verification

- `uv run python tools/survey.py nirc verify` (with the local instrument.json): 32 pages, 32 laws, 0 failures.
- `uv run pytest -q tests/test_nirc_survey.py`: 138 passed (includes `survey.py nirc verify` and the completeness tests, which read each saved page's amendatory headings and compare them with `changes`; documented exceptions are in the test file).
- See the review-fix commit message and the coordinator report for the `lake build` and full pytest results.

## Size

- Estimated M, actual M. About 32 pages and one data file.
- Risk estimated medium, measured medium. The risk is a missed law and uncertain publication dates; the gate and `nirc-replay` catch them.

## Gate

- Approved by the user on 2026-12-12, with the defaults: RA 8761 and RA 9010 stay out; the 17 dates marked * stay on the approved date until `nirc-replay`; renumbering is a rewrite of each id.
