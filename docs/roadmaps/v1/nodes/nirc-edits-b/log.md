# Log: nirc-edits-b

## 2026-12-12 start

- Branch `feat/nirc-edits-b`, reset to `feat/nirc-history` (2d47208). No `data/nirc/edits/` existed: fresh start.
- Laws: RA 10963, 11213, 11256, 11346, 11467, 11534, 11590, 11635.
- `parse_nirc.split_blocks` cannot be used on amending-law pages: the Lawphil layout table wraps the body, so its table split swallows the start of the page. The extractor has its own splitter. `<br>` is a space (one CREATE paragraph in Sec. 290 is broken by a `<br>` mid-sentence).
- RA 11256: the saved digest.ph page is cut off behind a login. It ends inside Sec. 32(B)(7)(i)(2) and has no Sec. 151 at all. The Supreme Court E-Library copy (https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/2/95834, 200) has the full text. Saved as `data/nirc/edits/b/sources/elib-ra11256.html` (sha256 a134609e1d23985ae46f35b1a36f2eb9e65bdc930a48cd93b1f172fb00363cec), inside this node's owned paths. The edit file names it as top-level `source`. A search result says the E-Library copy is from the Official Gazette of 2019-06-17, which would put effect at 2019-07-02, not 2019-03-29 as listed. Not changed (`amendments.json` is not mine).

## Splicing tried, then dropped

- First approach: splice each `x x x` section into the text in force (base plus earlier edit files). It works only with era `a`'s edits: RA 9337 restructures Secs. 109, 110, 236 and 288, so TRAIN's "(A) x x x" has nothing to match in the base. The orchestrator then set the convention for all eras: keep the printed text with each mark as a line `x x x`, flag `"partial": true`, and merge later in one ordered pass. The splice code was removed; the extractor now stores text as printed.

## Per law

- RA 10963 (TRAIN): 80 edits (69 replace, 8 insert, 3 repeal), 38 partial. Secs. as listed in the survey. Odd: the page prints Sec. 181 as "Sec. 180." (taken by heading, not corrected); Sec. 151(A)(3) is printed only as "x x x:"; Sec. 79 and Sec. 86(B) reletter subsections (old 79(D) and (F) dropped, old (E), (G), (H) become (D), (E), (F)); Sec. 6 and Sec. 145 are partial but end without a closing mark.
- RA 11213: 1 edit (Sec. 270, full).
- RA 11256: 2 edits, both partial, from the E-Library page. Sec. 151(C) reads "eventually sold, the Bangko Sentral" (no "to"): as printed, not corrected.
- RA 11346: 15 edits (12 replace, 3 insert), 3 partial. Its Sec. 1 changes only the title of Chapter IV of Title VI: chapter titles are not in the data (they live in `instrument.json` group titles), so no edit. The page numbers two sections "Section 1". Sec. 15 repeals Sec. 288(B) and (C) with no quoted text: `replace` with text `x x x`, `partial`, `note`. Sec. 144 is printed with no heading ("Sec. 144. (A) Tobacco Products.— x x x"), so the edit has no `heading`.
- RA 11467: 12 edits (11 replace, 1 insert), 9 partial. Sec. 2 rewrites the whole Chapter III (Secs. 141, 142, 143); each section is its own edit. The page has many OCR slips (20 corrections). Sec. 141 "Fifty-two pesos (P59.00)" for 2023 is the law's own wording: kept (see Review fixes).
- RA 11534 (CREATE): 34 edits (14 replace, 19 insert, 1 repeal), 11 partial. Title XIII: 291 and 292 replace, 293 to 311 insert. Title and Chapter lines between sections are dropped. Sec. 28 is printed without the "(A) Tax on Resident Foreign Corporations" line: kept as printed. Sec. 28(B)(5)(c) on the page holds stray words "senior high schools, public higher education" (corrected). Sec. 298 has two tables with an empty first cell on continuation rows: rows start with "| -".
- RA 11590: 8 edits (7 replace, 1 insert), 7 partial.
- RA 11635: 1 edit. The law quotes only "(B) ..." of Sec. 27 with no "Sec. 27." line and no marks: `partial`, text is the (B) paragraph alone.

## Corrections (29)

- RA 10963 (7): headings of 192 ("Proms" to "Proxies") and 186 ("ofAnnuities"); 150-B "crirninal1y"; 149 "Jocally", "freeoort zone shall be exempt from. excise"; 151 "{₱150.00)"; 6 "hereby -authorized".
- RA 11346 (1): 288-A "p [anting".
- RA 11467 (15): 109 "and'"; 141 heading split ("Distilled Spirits-On"), "perproof", "shall he those"; 144 stray quotes before "Effective" (P25.G0), "'The rates", "''Provided", "unite", "P42.G0", "CP47.00) per-", "shall he prohibited"; 263 "p aid", "(P200,000.00}"; 288-A "on. Heated", "farther".
- RA 11534 (6): 28 stray words (second copy: Official Gazette); 25 "five (50 years", "three (30 years"; 27 "yea.r"; 290 "herevy"; 293 "govenrment".
- Words left alone: "effectively of this Act" (RA 11467 Sec. 109), "Establishment on One-Stop Action Center" (CREATE heading), "Fiscal Incentives Board" (CREATE Sec. 300).

## Review fixes

- Second copies (R1). RA 11467: E-Library copy fetched (showdocs/2/92612). It prints the same as the saved page for "(P59.00)" in Sec. 141(D)(2), "(A.)", "(P100.000.00)" and "(P50,000,000,00)", and "^22%)" for the one damaged "(22%)". These five corrections were dropped; the printed forms are leads in outcome.md. RA 11534 Sec. 28: the Official Gazette PDF is a scan; page 10 reads "A final tax at the rate", so the correction stays, with `source` `og-ra11534` (that page saved as `og-ra11534.pdf`; the 77-page original is sha256 10771d01e1b229d302d50d0653956d5df09a7d4a1cbc5658dbee65488d886a9c). `SHA256SUMS` now lists `elib-ra11256.html` and `og-ra11534.pdf`.
- RA 10963 Sec. 181: the number correction changed nothing in the data (the text holds no section number): removed; the extractor takes the section by heading.
- Elision lines (edit-format v2.2): each elision is one line with its label and punctuation. The extractor was rewritten (`mark_lines`); 71 partial edits unchanged in count.
- Tests: the loose substring test and the circular `--check` test were replaced by `test_edit_follows_page_block_in_order`, `test_edit_holds_every_block_paragraph`, `test_partial_iff_block_has_marks` (and `test_partial_exceptions_are_still_needed`), `test_no_line_ends_with_unmatched_quote`, `test_elision_lines_hold_label_and_marks_only`, `test_corrections_with_a_source_have_a_saved_copy`. Agreed exceptions in the test: RA 11635 Sec. 27 (partial as printed, no marks, no "Sec. 27." line), RA 11346 Sec. 288 (note edit, no block). Marks the law prints back to back as bare marks are one line in the edit; the tests accept that. The Sec. 298 "Chairperson -" case needed no exception: table rows are read per row.
- Broken-copy proof (temp edits to `ra11590.json`, restored afterwards, nothing committed): a dropped paragraph fails the in-order and the reverse-coverage tests; two swapped lines fail the in-order test; a foreign line from another section fails the in-order test; removing `partial` fails the partial test and `test_edit_format`; a trailing `"` fails the quote test.
