# labor-edits-a log

## Method

- `build_edits.py` (this folder) writes the 19 edit files from the saved law pages. It walks each page with `tools/parse_labor.py`'s `Walker`, takes the printed paragraphs of each quoted article, and for a law that prints only some paragraphs of an article it applies them to the running text (the replay of the laws before it). The result is the whole new article, as the edit format wants.
- `update_amendments.py` rewrites `changes` in `data/labor/amendments.json` from the edit files, so the list and the edits agree.
- `tools/replay.py` and `tools/gen_lean.py` need an edit file for every listed law, and the 22 laws of `labor-edits-b` have none. The versions and the Lean modules were generated with a driver that hands both tools only the laws that have edit files (the first 19). `amendments.json` itself keeps all 41 laws. After `labor-edits-b` lands, run `uv run python tools/replay.py labor` and `uv run python tools/gen_lean.py labor` as usual.
- Ids follow `amendments.json` and the mapping in the labor-survey and labor-base outcomes. The Lawphil consolidated page (`pd442.html`) was used only to decide where a law that prints a few paragraphs leaves the rest of the article (Arts. 23, 194, 13), never as a source of words.

## Reading choices

- Partial amendments: a law that prints some lettered paragraphs of an article replaces those paragraphs; the others stay. These are PD 850 Secs. 15, 18, 19, 20, 27, 28; PD 891; PD 1367 Secs. 1, 2; PD 1368; PD 1412 (Arts. 12, 13, 23); PD 1641; PD 1691 Sec. 2; PD 1692; BP 130 Secs. 2, 13, 14; BP 227 Secs. 1, 3, 5; PD 1921.
- PD 1692 and PD 1921 print only some paragraphs of Art. 194 (as the consolidated text confirms: (c) and (d) stay), so the other paragraphs stay.
- PD 1368 and PD 1921 print Art. 194's first paragraph without its label; PD 1641, PD 1692 and PD 1921 name it paragraph (a). It is labelled (a).
- PD 1412 Art. 12(f): the page prints "(f) It is the policy of the State: To strengthen ...". Kept as printed, so the paragraph repeats the lead-in; the consolidated text drops it. The paragraph no longer ends with "; and".
- PD 1412 Art. 28: named by the clause, not printed. The consolidated Art. 28 equals PD 850's text. Dropped from the list.
- BP 70 Sec. 1 prints Art. 244 without the second paragraph of PD 1367 (religious and charitable institutions not operating for profit). The new text replaces the whole article, so the paragraph goes.
- PD 850 Art. 62: the page runs the second paragraph into the first behind a stray quotation mark; split into two paragraphs.
- PD 1920: the page prints (a) and (b) in one line; split at "(b)".
- PD 865-A prints "ART. 826" for Art. 286; read as 286 (heading and amend of id 296 agree). Only the first paragraph is replaced.
- BP 130 Sec. 16 repeals paragraph (f) of Art. 251 (id 250): the paragraph is removed; the "and" and ";" of paragraph (e) stay as they are, since the law does not touch them.
- BP 227's Lawphil page drops words from Art. 273(a); the E-Library copy (`sc-elibrary-bp227.html`) prints them, and the fix carries that source.
