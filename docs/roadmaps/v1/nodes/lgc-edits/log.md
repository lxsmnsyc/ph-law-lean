# lgc-edits log

- Read the survey and base outcomes, the edit-format and instrument-layout contracts, and the labor edit test.
- Law pages are read as text only (my own tag stripper, with `<p>`, `<br>` and `<blockquote>` as line breaks). The E-Library copy of each amending law prints the full text, so it was used as a second copy: a word-level diff of each restated paragraph against it found the slips listed in `outcome.md`.
- RA 11032 taken out of `amendments.json` (orchestrator decision). Its two saved pages stay; `tests/test_lgc_survey.py` lists it under `LEFT_OUT`.
- Edits are built from the printed paragraphs plus the lines of the version before (the 1992 base, or the earlier law's text for Sec. 450, 424, 428).
- RA 11535 prints `x x x` in four sections. `data/lgc/printed/ra11535.json` keeps them as printed (`partial`). Each edit takes the old line at each mark.
- RA 12001 Sec. 38 repeals Sec. 199(e), (g), (o) with no text: the edit is the old Sec. 199 without those three lines; the other lines keep their letters.
- Removed the two TEMPORARY items from `lgc-base` (test in `tests/test_lgc_base.py`, `lgc` in the skip of `tests/test_instrument.py`).
- Ran `tools/replay.py lgc`, `tools/gen_lean.py lgc`, `tools/gen_root.py`, `tools/readme.py`.
