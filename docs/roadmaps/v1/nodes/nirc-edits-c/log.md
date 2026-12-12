# Log: nirc-edits-c

## 2026-12-12

- Branch `feat/nirc-edits-c`, reset to `feat/nirc-history` (2d47208). No earlier work: `data/nirc/edits/` did not exist.
- Wrote `tools/extract_nirc_c.py`. It splits each saved page into paragraphs and data tables (layout tables, the ones that hold `<p>` or other tables, are ignored), splits the law into its own sections by the running number (Section 1, 2, ...), and inside each takes every paragraph that opens with `"Section N.` / `"SEC. N.` as the start of a quoted Code section. The heading is the text up to the first `. -`. The closing quote of the last paragraph is dropped. An opening quote is dropped from a paragraph when the paragraph has an odd number of quote marks (RA 12023 opens every quoted paragraph with `"`).
- The section id comes from the quoted header (after corrections) and must be one of the law's `changes`; the tool fails otherwise, and fails if any `changes` entry has no edit.
- Tables: one line per row, cells joined by ` | `, empty trailing cells dropped.

### Per law

- RA 11976 (40 edits): 39 quoted sections plus Sec. 34. Act Sec. 5 repeals Sec. 34(K) and renumbers the next paragraph without quoting any text; stored as `replace` 34 with text `x x x` (see outcome). Quoted header of Act Sec. 22 prints `Section 144.` for 114 and Act Sec. 24 prints `Section 16.` for 116: fixed by corrections. Sec. 204's quote has no closing mark (the next Act section ends it). Sec. 21 ends with the taxpayer table (P3,000.00 etc. as printed; the page drops three zeros from every amount, left alone). Sec. 58 prints `(D) Annual Information Return. -` with no text after it, as printed. Title says Sec. 169; the body amends 242 and 269(j) (survey gotcha), followed the body.
- RA 12023 (12 edits, 2 inserts): every quoted paragraph opens with `"`. Sec. 108's header has no opening quote. Sec. 288 prints only the new paragraph (H) and its tail, with no `x x x` marks: the edit holds only that text. Sec. 109 ends `(C) x x x.` (the page's typo for (CC)), left.
- RA 12066 (29 edits, 4 inserts): Act Secs. 19 and 23 call the new sections "205-A" and "197-A" in their own wording; the quoted headers say 295-A and 297-A, used. Secs. 296 and 296-A hold two 4-column tables each.
- RA 12079 (1 insert): 112-A after 112.
- RA 12214 (22 edits): title says 259, body amends 258, followed the body.
- RA 12235 (2 edits): headings change ("Denatured Alcohol.", "Denaturing Within the Philippines.").
- RA 12253 (7 edits, 5 inserts): Act Sec. 5 renames Title VI and its Chapter VII; the data has no place for Title or Chapter names, so no edit (not in `changes` either). Sec. 151-A(A) prints only (1) Operations Within Mineral Reservations with its table; its proviso speaks of operations outside reservations, but no (2) is printed. Left as printed.
- RA 12316 (1 edit): Sec. 148 with elisions; heading prints "Manufactures", fixed.

### Corrections (first pass, 8; superseded by the review fixes below)

- ra11976: `"Section 144. return` to `"Section 114. Return`; `"Section 16. Tax on Persons` to `"Section 116. Tax on Persons`; heading `Registration, Requirements.` to `Registration Requirements.`; heading `violations Committed` to `Violations Committed`.
- ra12023: heading `and the Use of Lease of Properties.` to `and the Use or Lease of Properties.`; heading `Return and payment of Value-Added Tax.` to `Return and Payment of Value-Added Tax.`.
- ra12253: heading `Monitoring an d Audit` to `Monitoring and Audit`.
- ra12316: heading `Manufactures Oils and Other Fuels.` to `Manufactured Oils and Other Fuels.`.
- Text typos are left as the page prints them (for example "high0risk", "coonstruction", "Engaged n Trade", "t he", "(5%)" for zero percent in RA 12066 Sec. 106). `nirc-replay`'s comparison with a consolidated edition is where they show.

### Elisions

- 76 of 114 edits contain `x x x` lines: the law prints only the changed parts. Stored as printed, because the text in force before each law comes partly from laws of eras a and b, which are not on this branch. Listed per law in the outcome.

### Partial convention (coordinator, same day)

- Every `x x x` mark is now a line of its own (`split_elisions`); punctuation after the mark is dropped, text before or after it on the same printed line becomes its own line (`(A) Rate and Base of Tax. -`, then `x x x`; `(6)`, `x x x`, `and`).
- `"partial": true` on 77 edits: 76 with `x x x`, plus RA 12023 Sec. 288 (`PARTIAL_UNMARKED`).
- RA 11976 Sec. 34: `partial` and a `note` with the law's words.
- New test `test_partial_marks`; the format test allows `partial` (must be true) and `note` (only with `partial`).

### Tests

- `tests/test_nirc_edits_c.py`: 27 tests passed before the partial convention, 35 after. Full suite: 751 passed, 4 failed, all in `tests/test_instrument.py` for nirc (`ra9224: no edit file`), expected until the other eras and `nirc-replay` land.

## Review fixes (2026-12-12)

- R1: second copy for each heading correction: Supreme Court E-Library (RA 12316 showdocs/2/101087, RA 12023 /97876, RA 11976 /96948, RA 12253 /99695). The Official Gazette gives HTTP 403. The E-Library copies print the same words as Lawphil for "Manufactures", "Use of Lease", "Return and payment", "Registration, Requirements.", "violations Committed" and `SEC. 144. return`. All five heading corrections are dropped (leads in outcome.md). The 114 and 116 number fixes stay, with no case change. `an d` stays (plain OCR). Corrections: 8 to 3. No page was saved under `sources/`, since no kept correction needs a second copy.
- R2: `split_elisions` is gone. Each paragraph that holds `x x x` stays one line as printed. Data regenerated.
- RA 12253 Sec. 151-A(A): no paragraph (2) in Lawphil or in the E-Library copy; recorded in outcome.md as an open item. No text added.
- R3 tests: `test_text_in_order_in_page_block`, `test_partial_iff_page_block_is_partial`, `test_partial_exceptions_are_exact`, `test_no_line_ends_with_unmatched_quote_or_holds_only_punctuation`, `test_golden_sections` (6 sections). They replace `test_partial_marks`. Broken-copy proof (edited copy of the data, restored afterwards, not committed): dropping a paragraph of RA 12066 Sec. 295 fails the in-order test and the golden test; swapping two lines of RA 11976 Sec. 21 fails the in-order test; inserting a foreign line into RA 12066 Sec. 295 fails the in-order test; removing `partial` from RA 12066 Sec. 295 fails the partial test; adding a trailing `"` to RA 11976 Sec. 21 fails the quote test.
- Tests: 43 in `tests/test_nirc_edits_c.py`.
- Full suite: 767 passed, 4 failed (the 4 nirc cases in `tests/test_instrument.py`, `ra9224: no edit file`).
