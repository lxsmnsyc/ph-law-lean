# Outcome: nirc-post2021

## Built

- RA 12001 (Real Property Valuation and Assessment Reform Act) is in `data/nirc/amendments.json`: approved 2024-06-13, effective 2024-07-05, one change (Sec. 6, `amend`). Page `data/nirc/sources/ra12001.html` and the E-Library page `elib-ra12001.html` are in `SHA256SUMS` (the second one is listed in `second-copies.json`, used for the date).
  - Effective date: the clause is 15 days after publication. The E-Library copy prints "Manila Bulletin, June 20, 2024 p.4; 120 OG No. 26, 6193 (June 24, 2024)", so 2024-07-05. PwC and BDB Law give 2024-07-03, which is 15 days after neither printing.
  - Edit: only Sec. 38(c) changes Code text ("Section 6(e) of RA No. 8424 ... is repealed"). The edit is `x x x` with a note (partial, as RA 11976 Sec. 5 for Sec. 34(K)); `data/nirc/printed/merge.json` removes running lines 8 to 10 of Sec. 6 (paragraph (E) and its items (1), (2)). (F) to (H) keep their letters; the law does not say to reletter. New version `data/nirc/versions/2024-07-05.json`; Sec. 6 has one more version.
  - Not edits: Sec. 38 "amended insofar as inconsistent" for Secs. 24(D), 27(d)(5), 88(b) (implied, not listed, per contract; a lead for `nirc-findings`). The edition also lists Sec. 116(B) under RA 12001; the law's text has no such change, so it is not listed. RA 12312 stays out.
  - `tools/extract_nirc_c.py` (law added, `UNQUOTED`), `tests/test_nirc_edits_c.py` (law, `NO_BLOCK`, `PARTIAL_WITHOUT_MARK`).
- Slip leads: 186 word fixes in `data/nirc/sources/scan-fixes.json` (new, read by `tools/extract_nirc_b.py` and `extract_nirc_c.py`, applied after the corrections in those files; each has `source` = a saved scan).
  - Method: OCR of the Lawphil PDF of each law (macOS Vision, scratch tool), and for every compare hunk of ours and the edition, a window of two words each side read from the scan. A fix is made only when the scan prints the edition's word and not ours. Then each fixed phrase was re-checked present in the scan text and the old phrase checked not to be the printed one.
  - Per law: RA 11534 28 (incl. "Ju.ne 303"), RA 11976 27, RA 12023 36, RA 12066 60 (incl. 311 "2024" to "2034" twice and "Title VI" to "Title IV", 106 "(9%)" to "(0%)"), RA 12214 21, RA 12253 14, RA 12316 1. 80+ of them are not typos but wording the Lawphil page got wrong (plural, "or" for "of", "Sections").
  - Scans saved: `scan-ra11534.pdf` (new), `scan-ra11976.pdf` and `scan-ra12066.pdf` replaced by whole PDFs (the old extracts did not hold the new pages). The others were already whole.
- Typo finding: `nirc-typo-ra12214-sec127-one-tenths` (Read; "one-tenths of one percent" is in the law's own print, scan text layer). `data/findings/nirc-typos.json`, `PhLaw/Findings/NircTypos.lean`.
- `compare.json` regenerated: 194 to 184 differing sections; Sec. 6 `edition` (the edition keeps the repealed (E) for reference; no `of`/`or` slip left in `law` for it); Sec. 236 `law` to `edition`; Sec. 311 now differs only by omitted words.

## Slip leads, split

- Data fixes: the 186 above (about 55 sections of the outcome list: 22, 24, 25, 32, 34, 38 to 40, 51, 58, 76, 77, 81, 91, 105 to 110, 112 to 115, 120, 127, 128, 135, 148, 151-A to 151-C, 174, 179, 190, 229, 235, 236, 287, 287-A, 288, 291, 293 to 297-A, 299 to 301, 304 to 308, 311).
- Finding: Sec. 127 "one-tenths" (above). Other wording where the scan prints our form (31 hunks: for example Sec. 20 "committees", 84 "the", 128 "any", 149 "tax", 190 "racing", 237 "sale", 288-A "100", 304 "sections") is the law's own print and a grammar or style choice, not a slip, so no finding.
- Rejected or not settled (listed, no fix):
  - OCR could not confirm either form (about 35 hunks), mostly in RA 11534 Sec. 293, 305 and RA 12066 Secs. 296, 296-A ("Tier 1" vs "Tier I"), 297 "endorsed", 301 "the" vs "a", 128 "officer" vs "agent", 135 "upon presenting" vs "sold to", 288 "this Act" vs "Republic Act". They need an eye on the page image.
  - Sec. 27 RA 12066 "P1,000" vs "P100": the OCR found both forms in other places; not settled.
  - Sec. 106 "COCCTTP": fixed to "COCCTRP" (scan prints it).
  - RA 12023 Sec. 288 "alloted" was set to "allocated", the form the scan OCR reads; the edition says "allotted". Check the page image.
  - Sec. 6, 22, 125-A, 288 (RA 12312 spent text) unchanged.

## Proof

- not a fix node with a failing test; checks below.

## Deviations

- `tools/extract_nirc_b.py` (outside owned paths) and `tests/test_nirc_compare.py` (Sec. 236 now `edition`) changed. `tools/extract_nirc_b.py` reads `scan-fixes.json` for RA 11534.
- `PhLaw/Findings/NircHistory.lean` and `data/findings/nirc-history.json` (allowed by the brief): 33 dated versions, `lawIds` has 34 laws (`ra12001` added), statements say 34. No count theorem changed (RA 12001 touched only Sec. 6, once).
- `scan-fixes.json` is a data file beside the Python corrections, not entries in them, to keep 186 lines out of code.
- Scan-evidence is Lawphil's own PDFs, read by OCR, not by eye. I rely on exact-word match inside two words of context on each side.

## Stubs left

- None.

## Gotchas

- A fix `from` must occur once in the whole page, and in `extract_nirc_b.py` once per section. A correction of another article that is a substring of a section's text used to be applied to that section too; scan fixes are excluded from that rule.
- OCR can read a wrong word that is in the scan only elsewhere: the check "new phrase in scan, old phrase not" caught one wrong fix (297-A, a heading, now a heading correction).
- The scans of RA 11976 and RA 12066 are 8 and 12 MB.

## Proposed learnings

- Check every OCR-derived fix against both forms in the scan before saving it | a fix whose new phrase is only printed somewhere else is a wrong fix | `data/nirc/sources` | no

## Verification

- `uv run python tools/extract_nirc_{a,b,c}.py`, `merge_nirc.py`, `replay.py nirc`, `gen_lean.py nirc`, `compare_nirc.py`: ran; `--check` clean.
- `lake build`: Build completed successfully (225 jobs). `uv run python tools/audit_axioms.py`: 468 names; `tools/readme.py` rerun.
- `uv run pytest -q`: 1676 passed, 0 failed, 7 skipped. `bash tools/audit.sh`: ok, 468 names.
- Also changed: `tests/test_nirc_merge.py` ("ok: 33 files"), `data/nirc/printed/merge.json` ra12214 Sec. 25 `why` now starts with the quoted clause (the drop check needed it after the fix of "this Act" to "this Code").

## Size

- Estimated M, actual L. 186 fixes across ~55 sections.
- Risk estimated medium, measured medium. Fixes rest on OCR of the scans.

## Review fixes

- Removed RA 11534 Sec. 295 "or in free" (wrong passage); RA 12066 Sec. 301 now "fiscal and non-fiscal support". Test `test_scan_fixes_name_saved_scans_and_hit_one_place` checks each fix names a saved scan with a matching hash and that the extractors find its `from` once.
- Scans cut to the cited pages (`pages` in `second-copies.json`): RA 11976 16 of 22 (6.4 MB), RA 12066 24 of 27 (10.9 MB), RA 11534 23 of 77 (3.3 MB, PDFKit keeps shared images). Little saved because fixes spread over most pages.
- New typo finding `nirc-typo-ra11976-sec236-transfering`.
