# lgc-base log

- Read the E-Library page and found 536 `SECTION` lines, each number once, with lists set as tables and three schedule Sections.
- First diff against Lawphil showed that the E-Library page is not the text as passed: Sec. 43(c), 70, 71, 140, 324(d), 424, 428, 450 and 532 carry the wording of RA 8524, 9244, 9640, 8185, 9164, 9009 and 7808. Lawphil prints the 1991 wording there but drops clauses in other places (Sec. 94(b), 263 and others), so it cannot be the base.
- Fetched a third copy: ChanRobles' full text (`chanrobles-ra7160-full.html`). The Official Gazette (403) and the Senate PDF (403) refused. ChanRobles' index page and the four book pages were fetched first, found to repeat the full-text page, and dropped.
- ChanRobles prints the 1991 wording too. Corrections were derived by aligning words: where Lawphil and ChanRobles print the same different words against E-Library, the span is a correction. 135 fixes in 75 Sections.
- Spans where all three copies differ were left as E-Library prints them (Sec. 143 figures, Sec. 435, 107 and others). Case-only and layout-only differences are not corrections.
- Lean generation needs an edit file for every law in `amendments.json`; none exists until `lgc-edits`. The modules were generated with the law list emptied for one run, then the list was restored. A test regenerates with an empty list and compares.
- Peak RSS per module is about 0.65 GB, which is the cost of `import` alone.
