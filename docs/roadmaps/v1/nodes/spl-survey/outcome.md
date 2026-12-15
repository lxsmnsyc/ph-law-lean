# Outcome: spl-survey

Six `data/<id>/amendments.json` files, with every page saved under `data/<id>/sources/` and listed in its `SHA256SUMS`. Test: `tests/test_spl_survey.py`.

## Base laws

Dates count "fifteen days after publication" as publication date plus 15, as for RA 8533 in `data/dates-check.json`. The `instrument.json` files do not exist yet (spl-text writes them), so no `dates-check.json` entry covers a base law. spl-text must add the entries marked below when it writes `base.effective`.

| id | law | approved | base effective | source of the date | lexifina |
|---|---|---|---|---|---|
| ra9165 | RA 9165 | 2002-06-07 | 2002-07-04 | Sec. 102: fifteen days after publication in at least two national newspapers; Manila Standard and Manila Times, 2002-06-19 (E-Library line) | 2002-06-19: theirs-wrong, it uses the publication day |
| ra10175 | RA 10175 | 2012-09-12 | 2012-10-03 | Sec. 31: fifteen days after complete publication in the Official Gazette or two newspapers; Philippine Star and Manila Bulletin, 2012-09-18 | 2012-11-13 (Official Gazette 2012-10-29): reading, as RA 9858 |
| bp22 | BP 22 | 1979-04-03 | 1979-04-24 | Sec. 7: fifteen days after publication in the Official Gazette; 75 OG No. 15, 3291, 1979-04-09 | 1979-04-24, match |
| ra3019 | RA 3019 | 1960-08-17 | 1960-08-17 | Sec. 16: takes effect on approval | match |
| pd1612 | PD 1612 | 1979-03-02 | 1979-03-02 | Sec. 8: takes effect upon approval; the Lawphil page is signed "2nd day of March" 1979 | 1979-06-15: theirs-wrong, that is the day the implementing rules take effect (the E-Library heading shows the same date) |
| ra9262 | RA 9262 | 2004-03-08 | 2004-03-27 | Sec. 50: fifteen days after complete publication in two newspapers; Times and Today, 2004-03-12 | 2004-03-27, match |

## Amending laws found

- RA 9165: RA 10640 (approved 2014-07-15, effective 2014-08-07) amends Sec. 21.
- RA 3019: RA 3047 (1961-06-17) amends Sec. 7; PD 677 (approved 1975-03-31, effective 1976-01-01) amends Sec. 7; PD 1288 (1978-01-24) amends Sec. 7; BP 195 (1982-03-16) amends Secs. 8, 9, 10, 11, 13; RA 10910 (approved 2016-07-21, effective 2016-08-16) amends Sec. 11.
- RA 10175: RA 11930 (approved 2022-07-30, effective 2022-08-23) repeals Sec. 4(c)(1), Cybersex (Sec. 44); recorded as `repeal` on article 4, which spl-text must apply to that paragraph only. Found at review: the title search missed it. Lexifina agrees on the date.
- BP 22, PD 1612, RA 9262: none (`{"laws": []}`). The Lawphil and E-Library pages carry no "as amended by" note, and `survey.py search` finds no law whose title names them. The search matches titles only, so an amending law with an unrelated title would be missed.

## Left out

- PD 77 (1972): lead in the brief, but it amends Sec. 1 of RA 5180 (preliminary investigation), not RA 3019. Page saved.
- RA 6713 (1989): its repealing clause is "inconsistent herewith ... repealed or modified" and names no section of RA 3019. Implied repeal, so not an entry (contract `amendment-list`). Page saved; spl-findings may use it for Sec. 7.
- Court rulings on RA 10175 (and any on the other five): case law, not used.
- Implementing rules (IRR of RA 9165, RA 10175, RA 9262, PD 1612): not laws.
- RA 10175 text that modifies other laws (it modifies Sec. 33(a) of RA 8792): they change other laws, not these six.
- RA 9346 (2006): Sec. 1 repeals or amends "all other laws ... insofar as they impose the death penalty" and Sec. 2 sets penalties "in lieu of" death. It names no section of RA 9165, so it is implied and not an entry. Page not saved.
- RA 9165 Sec. 101 ("Republic Act No. 7659 is hereby amended accordingly") changes RA 7659, not RA 9165.
- RA 10951 (2017) and RA 11648 (2022) were read and name none of the six laws.

## Dates-check entries added (`data/dates-check.json`)

- `ra3019` `ra3047`: theirs-wrong (ours 1961-06-17, lexifina 1961-11-28; the clause is "upon its approval").
- `ra3019` `pd677`: missing (ours 1976-01-01; clause says "beginning January, 1976", read as 1 January).
- `ra3019` `pd1288`: missing (ours 1978-01-24, the signing date; the clause names no day and no publication date was found).
- RA 10640, BP 195 and RA 10910 match lexifina. PD 677 and PD 1288 are the weakest dates, because their clauses give no calendar day.

## For spl-text

Entries to add when `instrument.json` exists: ra9165 theirs-wrong, ra10175 reading, pd1612 theirs-wrong (see table). The test `tests/test_dates_check.py` fails a stale entry, so they could not be added now.
