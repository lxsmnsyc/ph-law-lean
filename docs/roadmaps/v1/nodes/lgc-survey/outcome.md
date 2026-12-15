# Outcome: lgc-survey

`data/lgc/amendments.json` lists 13 laws. Pages are saved under `data/lgc/sources/` with SHA-256 in `SHA256SUMS`; `survey.py lgc verify` passes. Test: `tests/test_lgc_survey.py`. Section ids are RA 7160's own numbers.

## Base law

RA 7160, approved 1991-10-10. Sec. 536: "This Code shall take effect on January first, nineteen hundred ninety-two ... after its complete publication in at least one newspaper of general circulation". Base effective 1992-01-01; lexifina has the same date. E-Library line: 87 OG No. 43, 1 (Oct. 28, 1991). Pages: `ra7160.html` (Lawphil), `sc-elibrary-ra7160.html`.

## Amending laws

| law | approved | effective | changes |
|---|---|---|---|
| RA 7808 | 1994-09-02 | 1994-09-03 | 532 amend (para. a) |
| RA 8185 | 1996-06-11 | 1996-07-05 | 324 amend (para. d) |
| RA 8553 | 1998-02-25 | 1998-03-07 | 41 amend (para. b) |
| RA 8524 | 1998-02-14 | 1998-03-10 | 43 amend |
| RA 9009 | 2001-02-24 | 2001-06-30 | 450 amend |
| RA 9164 | 2002-03-19 | 2002-04-02 | 424, 428 amend |
| RA 9244 | 2004-02-19 | 2004-03-16 | 70, 71 amend |
| RA 9640 | 2009-05-21 | 2009-08-25 | 140 amend |
| RA 10742 | 2016-01-15 | 2016-02-04 | 329, 423 to 439 repeal |
| RA 11032 | 2018-05-28 | 2018-06-26 | 152 amend (para. c) |
| RA 11535 | 2021-04-09 | 2021-05-11 | 443, 454, 463, 487 amend |
| RA 11683 | 2022-04-10 | 2022-04-10 | 450 amend |
| RA 12001 | 2024-06-13 | 2024-07-05 | 199 amend, 212, 219 repeal |

Notes for lgc-edits:
- RA 12001 Sec. 38 repeals only paragraphs (e), (g) and (o) of Sec. 199. It is recorded as `amend` so the rest of Sec. 199 stays. Secs. 212 and 219 go whole. RA 12001 has no Code section in its title; it was found by reading its repealing clause.
- RA 8553, 8185, 7808 restate only the paragraph named in the title (41(b), 324(d), 532(a)). The edit applies to that paragraph, not the whole section. RA 9640 restates all of Sec. 140.
- RA 10742 Sec. 36 repeals "Sections 329, 423-439" by name, which is 18 sections. Sec. 532 (SK elections) is not named and stays.
- RA 8553 is also noted on the Lawphil copy of RA 7160 against Sec. 43. That note is wrong: RA 8553 restates only Sec. 41(b); Sec. 43 was amended by RA 8524.
- RA 11032 Sec. 11 ends with "specifically Article IV, Section 152(c) is hereby amended accordingly" (found by review, not by title). It names the section with no "inconsistent" limit, so it is an express `amend`; the Act does not restate the paragraph, so lgc-edits must treat the new text as the barangay-clearance rule in new Sec. 11(f) of RA 9485.
- RA 11683 further amends Sec. 450 after RA 9009 (two entries on Sec. 450, in order).

## Dates

Counted as publication date plus the days in the clause (as in `spl-survey`). When a clause allows the Official Gazette or two newspapers, the earliest complete publication counts.
- Matches lexifina: all except the two below and RA 11683 (no row). RA 9640 uses the Official Gazette (one newspaper listed, the clause needs two). RA 9009 has a fixed date (June 30, 2001).
- `data/dates-check.json` entries added: `lgc` `ra10742` as `reading` (ours 2016-02-04 from the two newspapers of 2016-01-20; lexifina 2016-03-15 from the Official Gazette); `lgc` `ra11683` as `missing` (no lexifina row, no publication line on either page; our date is the day it lapsed into law, so the true date is later).
- Deferred: no entry for the base law RA 7160 (it matches lexifina, and `data/lgc/instrument.json` is lgc-base's). lgc-base must set `base.effective` 1992-01-01. If a publication date for RA 11683 is found, move its date and drop the `missing` entry.

## Left out

- RA 11054 (Bangsamoro Organic Law) amendatory clause: Secs. 25, 129, 289, 290, 297 and 442 of RA 7160 are amended "accordingly" only where "inconsistent with this Organic Law". Implied, like RA 12001 Sec. 38 para. 2; finding material for the Bangsamoro region. Page saved.
- RA 12066 and RA 11976 name RA 7160 only inside amended text of the National Internal Revenue Code (local tax in lieu, no local tax on carriers' freight). RA 11534, 10963, 12009, 11713 name no RA 7160 section. They amend no Code text.

- RA 9340, 10632, 10656, 10923, 10952, 11462, 11935: they amend RA 9164 (election date, assumption of office, hold-over), not RA 7160. Pages saved. Their effect on the text of Secs. 43 and 532 is implied; lgc-findings may use them.
- RA 9164 Secs. 1, 2, 4, 5 (three-year barangay term, election dates): they name no section of RA 7160, so only Secs. 424 and 428 are entries. Implied change to Sec. 43(c); finding material.
- RA 12232 (2025) and RA 12326 (2026): term of barangay and SK officials (four years, then five). Neither names a section of RA 7160. Pages saved. RA 12326 amends RA 12232. Finding material for Sec. 43.
- RA 8295 (1997): its repealing clause names "pertinent provisions of Republic Act Nos. 7160 and 7166" with no section and "inconsistent"; implied. Page saved.
- RA 12001 Sec. 38 second paragraph: Secs. 19, 135(a), 138, 201, 218, 220, 472(b)(8) are amended "insofar as inconsistent". Implied; finding material. Sec. 25 ("Notwithstanding Section 472") is not an amendment.
- RA 10156 (sanggunian members' civil service eligibility): no change to Code text. RA 11292 (Seal of Good Local Governance): refers to the Code, changes none of it. RA 11768: amends RA 10742 only. RA 7643: amends the Tax Code and cites RA 7160. Pages saved.
- RA 10121, RA 11201, RA 9003: read, no clause amends or repeals RA 7160. RA 7325 (Trece Martires), RA 9047 (Antipolo), RA 9264 (Santa Rosa charter), RA 10755: charters or other laws that name no RA 7160 section. RA 9016, 11221, 11338: charter amendments. Pages not kept.
- RA 8554: the Lawphil index lists it under the Sec. 41(B) title by mistake (it is a school conversion). The real law is RA 8553.
- Brief leads RA 9264 (not a Code amendment; the Santa Rosa charter) and RA 11292 (rejected above).
- Case law, implementing rules and executive orders: not used.

## Limits

No full-text search of all laws was available (a bulk fetch was refused). A law whose title names neither the Code nor a local topic and whose clause is outside the places searched could still be missing. Searches used: Lawphil title index with ten terms, all lexifina RA titles after 1991 with local-government words, annotation notes, and web searches for amendatory and repealing clauses naming RA 7160.
