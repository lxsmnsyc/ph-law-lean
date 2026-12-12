# Log: nirc-edits-a

## Method

- `tools/extract_nirc_a.py` cuts each saved page into blocks, finds each amendatory clause ("Section N. ... amended to read as follows") and takes the quoted blocks up to the next clause as the region. A region that prints a whole section becomes a `replace` (or `insert`) with the printed heading and text. Quote marks at paragraph ends are removed; dot leaders become ` | `; table rows are one line each, with dot-only cells dropped.
- After the orchestrator's note (from nirc-edits-c's result) partial prints are not merged with the text in force. Their edit holds the printed lines, each `x x x` mark on a line of its own, with `"partial": true` and, where the law prints no mark, a `"note"`. Earlier work that merged them was dropped.
- Heading is written only when it differs from the text in force beyond case and punctuation.

## Per law

- RA 9224: Sec. 149 whole.
- RA 9238: Sec. 108 printed without its head (heading kept); 109, 121, 122 whole. 121 and 122 are `replace` ("restored with amendments"; nothing removed them). Sec. 108 prints `[services of banks, ...]` in brackets inside the text; kept as printed.
- RA 9243: ids 174 to 180 are all `replace`. New 174 and 175 are old 175 and 176 as printed. 176 to 178 carry the old 177 to 179 text and heading unchanged (the law only renumbers them), taken from the base. 179 is old 180 as printed; 180 is the new Sec. 180. Old 174 has no edit of its own: its id now holds old 175. 183, 186, 199 whole.
- RA 9294: Sec. 27 partial ((D)(3) only), Sec. 28 whole.
- RA 9334: 141 to 145, 131, 288 whole.
- RA 9337: Sec. 34 partial (prints chapeau, (A) and (B)(1)); the other 20 sections whole. Secs. 111 and 117 print fewer paragraphs than before (the law drops (B)(2) and the last two table rows); kept as printed.
- RA 9361: Sec. 110 partial ((B) only, no mark).
- RA 9504: Secs. 22, 24, 34, 35, 51, 79, all partial with marks. The table in 24 drops the dotted middle column.
- RA 9648: Sec. 199 partial.
- RA 10001: Secs. 123, 183 whole. 10001 Secs. 2 and 4 are transitional text of the Act, not Code text.
- RA 10021: Sec. 6 partial; its first (F) paragraph is cut in three blocks on the page and is joined with spaces. Secs. 71 and 270 whole. Sec. 270 heading changes.
- RA 10026: Sec. 27 partial ((C)); new Sec. 289-A inserted after 289.
- RA 10351: 141 to 145 whole; Sec. 8 partial (paragraph (A), no mark); Sec. 131 partial; Sec. 288 partial ((B) and (C), no mark).
- RA 10378: Secs. 28, 109, 236 partial; Sec. 118 whole.
- RA 10653: Sec. 32 partial. RA 10864: Sec. 109 partial.

## Corrections (25)

Page misprints that are not words, each `from` once in the page: RA 9224 (1), 9238 (1), 9294 (2), 9334 (4), 9337 (11), 9504 (1: "Over P5000,000" to "Over P500,000"), 10351 (7), 10378 (2). The law's own wording and spelling are left (for example "reffered", "preceeding", "Costumer", "aguarium", "forebearances", "teach", "Pl0" aside, "hi his" in RA 10351 Sec. 143, "Proper-Officials").

## Odd

- Pages print "x x x" and "xxx" in several forms; all are normalized to a line `x x x`. Text left of a mark is kept on its own line (for example `(A)` then `x x x`).
- RA 10378 Sec. 109 prints a chapeau that differs from the Code's "(1) Subject to ..."; kept as printed in the partial edit.
- RA 10351 Sec. 131 `x x x` ends the third paragraph mid-sentence.
- Typography of the laws is kept (curly quotes, en and em dashes), so it differs from the base.
- The first page-line check test passes every paragraph that is on the page or was in force before the law.

## Review fixes

- Elisions (edit-format v2.2): each is one line as printed (`(A) x x x.`, `(1) x x x:`, `(c) x x x; and`); no line holds only punctuation. The extractor no longer splits labels from marks, except that a mark ending a long paragraph is its own line.
- RA 9337 Sec. 28: the closing quote of the whole section no longer stays on the last table row (`unquote` strips it after a row split).
- Tests: `test_edit_is_the_quoted_block`, `test_partial_iff_block_is_cut`, `test_partial_exceptions_are_partial`, `test_no_unmatched_quote_at_line_end`, `test_correction_sources`, stricter `test_no_elision_marks`. Removed `test_text_comes_from_page_or_earlier_text` and `test_committed_files_match_extractor` (circular). RA 9243 Secs. 176 to 178 are an explicit exception (copied from the base).
- Broken-copy proof (the file was changed, the tests run, the extractor rewrote it): dropping a line of RA 9504 Sec. 35, swapping two lines of RA 9337 Sec. 28, adding text to RA 9504 Sec. 22 fail `test_edit_is_the_quoted_block`; a trailing `"` on RA 9337 Sec. 28 fails `test_no_unmatched_quote_at_line_end`; removing `partial` from RA 9504 Sec. 24 fails `test_partial_iff_block_is_cut`.
