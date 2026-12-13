# civil-base log

- The brief's URL (`.../ra1950/ra_386_1950.html`) is 404. RA 386 was approved 1949-06-18, so the page is `.../ra1949/ra_386_1949.html`. Saved with `survey.py civil fetch ra386`.
- Page is as enacted: Book I still holds Arts. 52 to 413 (marriage, family, parental authority). One later amendment is pasted in: Art. 1146 last paragraph (PD 1755, 1980). Removed by a correction.
- 16 articles are run on inside the previous paragraph or sit in a plain `<p>ARTICLE N.` (213, 298, 437, 548, 578, 1199, 1602, 1622, 1634, 1642 to 1645, 1946, 2075, 2120). The parser looks for the next expected number.
- The page prints Title XIX of Book IV as "TITLE XII" and nests a `<p>` in Book III Title III. The parser renumbers by sequence.
- Source notes such as (1a), (n), (Rule 13a) are cut from the text.
- Temporary `data/civil/amendments.json` (`{"laws": []}`) used locally so `gen_lean.py` runs. Not committed: civil-survey owns it.
- Resumed after civil-survey landed. Checked Arts. 2, 78, 95: the page holds the enacted text (EO 200, RA 6268, RA 6514 not applied). Only Art. 1146 had PD 1755 applied; fixed in corrections.json.
- Lean generated with a temporary empty amendments list (replay needs an edit file per listed law), then the real file restored. `lake build` 26 s wall with a warm cache; a cold build of the Civil modules took several minutes while other builds ran.
