# Log: labor-survey

- Read the brief, amendment-list, the civil and family surveys, `tools/survey.py`, `data/dates-check.json`.
- `survey.py` needs `data/labor/instrument.json`, which `labor-base` writes. A throwaway one (title, unit Article, base pd442, 1974-11-01) was written for the run and left out of the commit.
- Lawphil PD 442 page is a consolidated text with "(As amended by ...)" notes up to 1994, in the pre-2015 numbering. Its notes name PD 570-A, 850, 1368, 1641, 1691, 1921, EO 111, 126, 179, BP 70, 130, 227, RA 6715, 6725, 6727, 7655, 7700, 7730.
- `survey.py labor search` (title and number "442") found 25 labor candidates. Searched lexifina titles for "Labor Code", "442" and "Employees' Compensation" for 1974 on: cross-checked, found PD 1920 (no Lawphil page; saved from the E-Library), PD 1921 (the same), BP 32, RA 8558.
- Fetched every lead. Read each amendatory clause. Probed 25 more laws (RA 7796, 8759, 9231, 9710, 10022, 10653, 10911, 11165, 11199, 11641 and others) for an express amendment: none.
- Numbering was the hard part: see outcome.md and `contracts/amendment-list.change-request.md`. Ids are the pre-2015 Lawphil numbers; each mapped id was matched by heading and checked against the Lawphil notes (BP 70 on Arts. 243, 246, 247; BP 130 on 248, 249; EO 111 on 244, 263, 264; BP 227 on 264).
- Effective dates: counted as the other surveys count (publication date plus fifteen days; first proof of complete publication when the clause needs two newspapers or the Official Gazette). Publication lines come from E-Library pages saved as `sc-elibrary-<id>.html`.
- BP 130: Lawphil says approved 1981-08-14, E-Library and lexifina say 1981-08-21. 1981-08-21 kept.
- Dead ends: Official Gazette pages are 403 and were not retried. PD 1395 and EO 860 (named in EO 950) are customs decrees that name no Code article.
