# Change request: amendment-list (from labor-survey)

## Problem

The Labor Code was renumbered several times by law, and `amendment-list` has no way to say so.

- PD 570-A (1974-11-01) renumbers articles in Books I, II and V (Secs. 6 to 17, 29 to 70).
- PD 626 Sec. 6 (1975-01-01) renumbers the whole Code "consecutively beginning with Art. 1".
- PD 850 (1975-12-16) inserts one article (Art. 96), so every later number moves by one.
- BP 70 Sec. 2 renumbers three articles, and EO 111 Sec. 10 orders the Ministry to renumber the provisions it affects. From 1978 to 1986 the laws of Book V print numbers one higher than the numbers the Lawphil consolidated text uses.
- RA 10151 Secs. 3 and 5 renumber later articles, and DOLE Department Advisory No. 01, s. 2015 renumbers the whole Code. RA 10741, RA 10757 and RA 10789 print the 2015 numbers.

The contract says `changes[].article` uses the id from `edit-format`, and the brief says that is the original numbering. No single numbering fits every law's printed text.

## Workaround in labor-survey

Every id in `data/labor/amendments.json` is the pre-2015 number the Lawphil consolidated text of PD 442 gives the article (the numbers in force from about 1987 to 2015). For laws that print another number, the id comes from matching the printed article heading to the heading on the Lawphil consolidated text, and the entry's `evidence` says so. Letter ids follow the pre-2015 position (RA 10151's night-worker chapter after Art. 155 is `155-A` to `155-H`; RA 10789's Art. 302-A is `287-A`). Pure renumbering is not listed. `tests/test_labor_survey.py` keeps the printed number of each mapped id.

## Proposal

Add to the contract: "`article` uses the numbering of the base text in `data/<id>/instrument.json`. A law that prints other numbers is mapped to that numbering by article heading, and `evidence` says so. Renumbering without a change of words is not an entry." Optionally add a `printed` field (the number as the law prints it) to `changes[]`, so the mapping can be checked without reading `evidence`. `labor-edits` and `labor-renumber` should read `outcome.md` of `labor-survey` for the cases where the mapping is uncertain.
