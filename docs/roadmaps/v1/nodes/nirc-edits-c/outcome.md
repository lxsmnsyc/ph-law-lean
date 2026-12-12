# Outcome: nirc-edits-c

## Built

- `data/nirc/edits/c/<law>.json` (contract `edit-format`), one per law of 2024 to 2026. Written by `uv run python tools/extract_nirc_c.py`; `--check` exits 1 when a file is out of date.
- `tools/extract_nirc_c.py`: reads the saved pages in `data/nirc/sources/`, finds each quoted Code section, and writes the edits. API: `blocks(law)`, `extract(law)`, `dumps(data)`, `CORRECTIONS`, `UNQUOTED`.
- `tests/test_nirc_edits_c.py` (43 tests): edit-format shape, with `partial` and `note` allowed; edits equal `changes` both ways; every edit equals the page's quoted block for its section, line by line in order with no gap and no paragraph left out (`test_text_in_order_in_page_block`); `partial` is true exactly when the page block has `x x x` or the law omits paragraphs (`test_partial_iff_page_block_is_partial`, `test_partial_exceptions_are_exact`); no line ends or starts with an unmatched quote or holds only punctuation; golden checks (line count, first and last line) for RA 12253 Secs. 34, 151-A, 287, RA 12066 Secs. 295, 296-A and RA 11976 Sec. 21; every `from` once; extractor output is current; the laws apply in order to the base alone.

| Law | Edits | Replace | Insert | Corrections | Edits with `x x x` |
| --- | --- | --- | --- | --- | --- |
| RA 11976 | 40 | 40 | 0 | 2 | 28: 22, 34, 51, 56, 57, 58, 76, 90, 91, 103, 106, 108-110, 112-115, 119, 128, 200, 204, 235-237, 245, 248, 269 |
| RA 12023 | 12 | 10 | 2 (108-A, 108-B) | 0 | 8: 108-110, 113-115, 128, 236 |
| RA 12066 | 29 | 25 | 4 (135-A, 295-A, 296-A, 297-A) | 0 | 20: 27, 28, 32, 34, 57, 106, 108, 109, 112, 135, 237, 237-A, 269, 293-297, 300, 311 |
| RA 12079 | 1 | 0 | 1 (112-A) | 0 | 0 |
| RA 12214 | 22 | 22 | 0 | 0 | 17: 22, 24, 25, 27, 28, 32, 34, 38, 39, 42, 51, 52, 56, 57, 127, 149, 199 |
| RA 12235 | 2 | 2 | 0 | 0 | 0 |
| RA 12253 | 7 | 2 | 5 (151-A to 151-D, 287-A) | 1 | 2: 34, 287 |
| RA 12316 | 1 | 1 | 0 | 0 | 1: 148 |
| Total | 114 | 101 | 12 | 3 | 76 |

No repeals. Every `replace` carries the heading as the law prints it.

### Partial sections (edit-format v2.2)

- 77 edits carry `"partial": true`: the 76 with `x x x` above, plus RA 12023 Sec. 288. That law prints only the new paragraph (H) and the sentence after it, with no elision mark.
- Each elision is the printed line that holds `x x x`, with the label and punctuation the law prints around it, as printed: `x x x`, `(A) x x x`, `(6) x x x; and`, `(D) Other Updates. - x x x`. No line is split or cut.
- RA 11976 Sec. 34 is `replace` with text `x x x`, `partial: true` and a `note` that quotes the law: "repeals (K) and reletters the next paragraph: "Section 34(K) of the National Internal Revenue Code of 1997, as amended, is repealed, and the succeeding paragraph is renumbered accordingly.""
- The merge with the text in force happens in one ordered pass after all eras land.

### Inserts (`after`)

- Each insert follows the section with the next lower id: `108-A` after `108`, `108-B` after `108-A`, `112-A` after `112`, `135-A` after `135`, `151-A` after `151`, then `151-B`, `151-C`, `151-D` each after the one before, `287-A` after `287`.
- Between CREATE's sections: `295-A` after `295`, `296-A` after `296`, `297-A` after `297`. Ids 293 to 311 come from RA 11534 (another era), so the `after` targets exist only once that law is applied.

### Corrections (3)

Only a misprinted section number and one OCR split (review rule R1):

- RA 11976: quoted headers print `Section 144.` for 114 and `Section 16.` for 116. Number only; the heading stays `return and Payment of Value-Added Tax.` as printed. The Supreme Court E-Library copy prints `SEC. 144.` as well, so the number fix rests on the Act section that names Sec. 114.
- RA 12253: heading `Monitoring an d Audit` to `Monitoring and Audit` (plain OCR).

The 5 heading corrections of the first pass are dropped. Both copies print the same form (E-Library, showdocs/2/: RA 12316 = 101087, RA 12023 = 97876, RA 11976 = 96948; the Official Gazette answers 403 to automated clients). They stay as printed:

## Leads for nirc-findings

- RA 12316 Sec. 148 heading: "Manufactures Oils and Other Fuels." (the Code reads "Manufactured").
- RA 12023 Sec. 108 heading: "...and the Use of Lease of Properties." (the Code reads "Use or Lease"). RA 12023 Sec. 114 heading: "Return and payment of Value-Added Tax." (lower case "payment").
- RA 11976 Sec. 236 heading: "Registration, Requirements." (comma). RA 11976 Sec. 269 heading: "violations Committed by Government Enforcement Officers." (lower case).
- RA 11976 Sec. 114 heading: "return and Payment of Value-Added Tax." (lower case "return").

## Deviations

- Partial sections are stored as printed and marked `partial`, as the coordinator decided. `edit-format` says `replace` carries the whole article, and it allows no `partial` or `note` keys. These two keys are an addition shared by the three nirc edit nodes. `tests/test_edit_format.py` checks only `data/rpc/`, so it does not reject them.
- RA 11976 Sec. 5 repeals Sec. 34(K) without quoting any text. Its edit carries only `x x x`, `partial` and the `note`, with no heading.

## Stubs left

- The 77 partial edits stay partial until the ordered merge pass after all eras land.

## Open items for nirc-merge

- RA 12253 Sec. 151-A(A) is missing paragraph (2). Lawphil and the E-Library copy (showdocs/2/99695) both print (A) as: lead line, paragraph (1) "Operations Within Mineral Reservations" with its 5-row margin table (0% to 15% ... over 60%: 1.0% to 5.0%), then the proviso "Provided, That if the margin of large-scale metallic mining operations outside mineral reservations is less than or equal to zero percent (0%), a minimum royalty ... shall be imposed", then (B). No paragraph (2) for operations outside mineral reservations (the margin-based rates the proviso and later text refer to) is printed in either copy. The Official Gazette copy could not be fetched (HTTP 403). Nothing was added to the edit: it holds only the printed text and is not marked `partial`, since the page block has no mark. Needs a copy that prints (2), for example the Official Gazette or the enrolled bill, before the merge.

## Doubts
- RA 12253 Act Sec. 5 renames Title VI to "Excise Taxes and Other Impositions on Certain Goods and Services" and Chapter VII to "Excise Tax and Other Impositions on Minerals and Mineral Products". Section data has no place for Title or Chapter names, so there is no edit, and `changes` lists none. The group titles in `data/nirc/instrument.json` keep the 1997 names.

## Gotchas

- Run alone (this era's laws only), the edits touch sections that other eras create: `237-A` (RA 10963) and `293` to `297`, `300`, `301`, `308` to `311` (RA 11534). The solo test stubs every id another era inserts and checks that this set is exact. It also checks that no edit hits a section another era repeals. None does.
- `tools/replay.py` ignores `partial` and applies the text as is, so a replay run before the merge pass puts `x x x` lines into the text in force.
- The pages print many typos in amounts and words (RA 11976 Sec. 21 table: "P3,000.00" for three million; RA 12066 Sec. 106: "zero percent (5%)"). They are kept, because only section numbers and headings were corrected.

## Proposed learnings

- An amending-law extractor must detect elided text (`x x x`) and report it, not store it silently as a full replace | 76 of 114 NIRC edits in this era are partial | `tools/extract_*` and `data/*/edits/` | yes (a test that fails on `x x x` in a replayed version)

## Verification

- `uv run python tools/extract_nirc_c.py --check`: exits 0.
- `uv run pytest -q tests/test_nirc_edits_c.py`: 43 passed.
- `uv run pytest -q`: 767 passed, 4 failed. The only failures allowed are the 4 nirc cases in `tests/test_instrument.py` (`ra9224: no edit file`: eras a and b and `nirc-replay` have not landed).
- Not run: `tools/replay.py nirc`, `tools/gen_lean.py nirc` (brief). No Lean files changed.

## Size

- Estimated L, actual M. The pages are regular: one parser handles all eight laws, and the quoted-section rule needed no per-law code except RA 11976's unquoted repeal.
- Risk estimated medium, measured medium. The extraction is checked against the pages. The risk is the 76 partial sections, which need a merge that this node cannot do alone.
