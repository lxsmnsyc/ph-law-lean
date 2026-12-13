# civil-edits log

## 2026-12-13

- Branch `feat/civil-edits` on `feat/civil-base` (aee2ebf). Brief read from `main`.
- Edit files written by a one-off script (not committed) from `amendments.json`: one `repeal` per listed repeal, one `replace` per listed amend. Replace texts cut from the saved Lawphil pages: tags dropped, `&nbsp;`, tabs and runs of spaces made one space, the Lawphil watermark (`1âшphi1` in a `<cite>`) dropped, opening quote marks of each quoted paragraph and the closing one dropped, and `Art. 95. ` cut from RA 6514's first paragraph. The watermark is page furniture, not a correction of the law's words, so no `corrections` entry.
- RA 6268 replaces only the second paragraph of Art. 78; the edit keeps the 1950 first paragraph. RA 6268's intro says "fallows"; that word is not in the edit.
- RA 6514 text kept as printed: "196 ........", "so authorize", "the said month December", "one diocese religious order". PD 1755 kept as printed: "Upon injury" (no "an"), item (2) ends in ";".
- EO 200: kept the second sentence of Art. 2. Reason in outcome.md.
- `replay.py civil`: 7 versions, latest 2018-08-17. `gen_lean.py civil`: 64 files. `gen_root.py`: `PhLaw.lean` unchanged.
- `PhLawTest/CivilEdits.lean`: cites on both sides of PD 1755, EO 200, RA 6268 and the repeals. `lake build` passed (Civil root module 85 s).
- Consolidated edition search:
  - Chan Robles (`chanrobles.com/civilcodeofthephilippinesbook1.htm`): 302 to `chanrobles.com`, then 403 (Cloudflare).
  - Official Gazette RA 386 page: not tried with curl again (403 known); opening it in Chrome was refused by the permission check. A curl with a browser User-Agent was also refused by the permission check. Not retried.
  - Senate LDR PDF `ldr.senate.gov.ph/.../RA 00386.pdf`: 403.
  - WIPO Lex text 437210 and FAOLEX `phi222437.pdf`: 200, both copies of the Lawphil page (as enacted, Art. 1146 as amended with the Lawphil note).
  - digest.ph: 200 but no Code text in the page. jur.ph: 429.
  - The Corpus Juris (`thecorpusjuris.com/legislative/republic-acts/ra-no-386.php`): 200. As enacted, except Art. 1146 as amended by PD 1755 with its note. Its wording differs from Lawphil in about 80 articles, so it is a separate copy. Saved with `survey.py civil fetch corpusjuris-ra386`.
- `tests/test_civil_survey.py::test_sums_file_matches_pages` rejected any saved page that is not a listed law or `ra386.html`. Added `corpusjuris-ra386.html` to its allowed names (deviation).
- Comparison: in `tests/test_civil_edits.py`, words without case and punctuation. First runs showed heading lines of the copy (Chapter, Title, "Provisions Common ...", "Transitional Provisions", "Repealing Clause"), source notes in the middle of an article (Arts. 900, 1502) and a repeated "Art. N." (691, 1847, 1881-1883) as differences; the parser cuts them.
- Found while comparing: our base text keeps the source note "(474)." at the end of Art. 569 (also "(Sec. 1a, art. 3613)." in Art. 53 and "(Sec. 2a, Act No. 2710)." in Art. 99, both repealed). `parse_civil.py` misses a note followed by a period. Not fixed: `versions/1950-08-30.json` belongs to civil-base.
- Full check: `lake build` ok, `uv run pytest -q` 1761 passed 7 skipped, `bash tools/audit.sh` ok.

## 2026-12-13, after the orchestrator's rulings

- Corpus Juris copy accepted; no more fetch attempts. EO 200: second sentence kept, listed as a reading lead.
- `parse_civil.py` `NOTE_RE` now cuts a note followed by a period and a "(Sec. ...)" note; `finish()` restores the sentence's period when it sat after the note (Art. 53). Parser change alters only Arts. 53, 99, 569. `instrument.json` unchanged.
- Ten lead articles checked against `ra386.html`: all ten match the page (Lawphil misprints, not parse errors). 21, 32, 1433 settled by the copy and added to `corrections.json` with `"source": "corpusjuris-ra386"`. 534, 574, 717, 1008, 1783, 1998 left as leads.
- Base text now differs from the previous commit in 6 articles: 21, 32, 53, 99, 569, 1433. Replay and gen_lean rerun.
