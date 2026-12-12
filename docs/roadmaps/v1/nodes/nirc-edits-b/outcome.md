# Outcome: nirc-edits-b

## Built

- `data/nirc/edits/b/<law>.json` for the 8 laws of this era (`edit-format`, plus the `partial` and `note` fields the orchestrator set for all NIRC eras). 153 edits, 29 corrections, 71 partial edits.
- `tools/extract_nirc_b.py`: writes the 8 files from the saved pages. `--check` exits 1 when a file is out of date. `--dump STEM` prints a page's paragraphs. Corrections live in its `CONFIG`.
- `tests/test_nirc_edits_b.py` (67 tests): one file per law; edit shape; edits and `changes` match one to one; each edit follows the law's quoted block on the saved page (after the corrections, each `from` once) in order with no unprinted text between lines; every paragraph of the block is in the edit; `partial` is true exactly when the block prints `x x x` (exceptions listed in the test); no line ends with an unmatched quote; elision lines hold only a label, `x x x` and punctuation; corrections with a `source` have a saved copy with a SHA256SUMS line; the edits apply in order to the base with `replay.apply_edits`, skipping other eras.
- `data/nirc/edits/b/sources/`: `elib-ra11256.html` (Supreme Court E-Library copy of RA 11256, see Deviations), `og-ra11534.pdf` (page 10 of the Official Gazette scan of RA 11534, the second copy for one correction) and `SHA256SUMS` for both.

### Laws

| Law | Edits | replace / insert / repeal | Partial edits | Corrections |
| --- | --- | --- | --- | --- |
| RA 10963 (TRAIN) | 80 | 69 / 8 / 3 | 38: 5, 6, 24, 25, 27, 32, 33, 34, 51, 52, 56, 57, 58, 74, 79, 86, 90, 91, 97, 101, 106, 107, 109, 110, 112, 114, 127, 128, 145, 151, 179, 195, 232, 236, 249, 264, 269, 288 | 7 |
| RA 11213 | 1 | 1 / 0 / 0 | none | 0 |
| RA 11256 | 2 | 2 / 0 / 0 | 2: 32, 151 | 0 |
| RA 11346 | 15 | 12 / 3 / 0 | 3: 144, 146, 288 (288: `note`, repeal of Subsections (B) and (C)) | 1 |
| RA 11467 | 12 | 11 / 1 / 0 | 9: 109, 141, 142, 143, 144, 147, 263, 265, 288-A | 15 |
| RA 11534 (CREATE) | 34 | 14 / 19 / 1 | 11: 20, 22, 25, 27, 28, 34, 40, 57, 109, 204, 290 | 6 |
| RA 11590 | 8 | 7 / 1 / 0 | 7: 22, 25, 27, 28, 106, 108, 288 | 0 |
| RA 11635 | 1 | 1 / 0 / 0 | 1: 27 (prints only (B), no marks) | 0 |

### Text format

- Text is as the law prints it, one paragraph per line, table rows `a | b`. Each elision (`x x x`, `xxx`, `x x -`, `xxx xxx xxx`) is one line with the label before it and the punctuation after it, as printed (`x x x`, `(A) x x x`, `(c) x x x; and`, `x x x.`), as `edit-format` v2.2 says; words between a label and the mark ("(4) Tax on Branch Profits Remittances. -") are a line of their own before it. Marks printed back to back as bare marks are merged into one line.
- `heading` is set whenever the law prints one (with a final period added), even when it equals the text in force. RA 11346 Sec. 144 and RA 11635 Sec. 27 print none.
- Inserts carry `after`: the nearest lower id in force, counting inserts of earlier laws of every era from `amendments.json`.

## Deviations

- CREATE re-sectioning, old Secs. 291 and 292 (for the user at the `nirc-replay` gate). RA 11534 Sec. 16 puts a new Title XIII in Secs. 291 to 311 and says the old Titles XIII and XIV "shall re-sectioned accordingly". Built as listed: 291 and 292 are `replace` with the new text, so the old texts (291 "In General", repealing clause; 292 "Separability Clause") drop out of the Code. Proposal: the faithful reading is that the old two sections move after the new title, as Sec. 312 (Title XIV, Repealing Provisions) and Sec. 313 (Title XV, Final Provisions). That needs two inserts in RA 11534 (`insert 312 after 311`, heading "In General.", old 291 text; `insert 313 after 312`, heading "Separability Clause.", old 292 text) and two `insert` lines in `amendments.json`. Check the numbers against the consolidated edition at `nirc-replay`. Later laws in the list (RA 12066) amend 292 to 311 only, which fits either reading.
- Partial edits instead of whole sections. The brief asks for the full new text of each section. Following the orchestrator's convention, sections printed with marks keep them and carry `partial: true`; the merge is a later ordered pass. A first splicing version was dropped: it cannot work before era `a` lands (RA 9337 restructures Secs. 109, 110, 236, 288).
- RA 11256 source. The saved digest.ph page is cut off behind a login (it stops inside Sec. 32(B)(7)(i)(2); Sec. 151 is missing). The edits come from the E-Library copy, saved inside this node's paths as `data/nirc/edits/b/sources/elib-ra11256.html` and named by top-level `source` in `ra11256.json`. Its sha256 (a134609e1d23985ae46f35b1a36f2eb9e65bdc930a48cd93b1f172fb00363cec) is in `data/nirc/edits/b/sources/SHA256SUMS`; the orchestrator may move both to `data/nirc/sources/`; the extractor and test look in both folders.
- RA 11346 Sec. 1 changes only the title of Chapter IV, Title VI. No section text changes, so no edit; chapter titles are in `instrument.json` group titles.
- The corrections fix only transcription errors of the saved page (review rule R1). The law's own wording, numerals and punctuation stay as printed. RA 11467 corrections that changed digits or punctuation were checked against the E-Library copy (elibrary.judiciary.gov.ph/thebookshelf/showdocs/2/92612) and dropped, because it prints the same: Sec. 141(D)(2) "Fifty-two pesos (P59.00)", Sec. 141 "(A.)", Sec. 141 "twenty-two percent 22%)" (E-Library prints "^22%)", an OCR slip; the other four years print "(22%)"), Sec. 263 "(P100.000.00)", Sec. 265 "(P50,000,000,00)". The RA 11534 Sec. 28 correction (stray "senior high schools, public higher education ") is kept: the Official Gazette scan (page 10, saved as `data/nirc/edits/b/sources/og-ra11534.pdf`, sha256 in `SHA256SUMS`; the full file is https://www.officialgazette.gov.ph/downloads/2021/03mar/20210326-RA-11534-RRD.pdf) prints "A final tax at the rate"; the correction carries `"source": "og-ra11534"`. The page of RA 10963 prints Sec. 181 under the number "Sec. 180": no correction; the extractor takes it by heading (`renumber` in `CONFIG`).
- Sec. 28 of RA 11534 (Official Gazette page 9) prints its paragraphs as (1) to (6) with no "(A)" line, as the Lawphil page does; the labels in the saved text are the page's.

## Leads for nirc-findings

- RA 11467, Sec. 141(D)(2): the law prints "Fifty-two pesos (P59.00)" for 2023 (the words say 52, the figure is 59, and (E) prints "Fifty-nine pesos (P59.00)"). Kept as printed. Same in the E-Library copy.
- RA 11467, Sec. 141: "(A.)" as printed in the label of the 2020 rate. Same in the E-Library copy.
- RA 11467, Sec. 141: one of five years prints "twenty-two percent 22%)" on the saved page ("^22%)" in the E-Library copy). Kept as printed; the other four print "(22%)".
- RA 11467, Sec. 263: "(P100.000.00)" (period for comma). Kept as printed; same in the E-Library copy.
- RA 11467, Sec. 265: "(P50,000,000,00)" (comma for period). Kept as printed; same in the E-Library copy.
- RA 10963, Sec. 181: the law prints "Sec. 180. Stamp Tax Upon Acceptance of Bills of Exchange and Others." for the section its amending clause numbers 181. The edit is for Sec. 181; the printed number is not in the data.

## Stubs left

- 71 partial edits hold `x x x` lines until the ordered merge pass (planned by the orchestrator, after all three eras land).

## Gotchas

- `instrument.json` groups end with `Title14` 292 to 292. CREATE's inserts 293 to 311 are in no group, so `gen_lean.py nirc` fails until `nirc-replay` changes the groups (Title XIII becomes 291 to 311, "Tax Incentives").
- Sections this era changes that an earlier law of era `a` also changes (the merge pass must apply era `a` first). Printed by `uv run python tests/test_nirc_edits_b.py`: 6 (RA 10021), 22, 24, 35, 51, 79 (RA 9504), 27 (RA 9294, 9337, 10026), 28 (RA 9294, 9337, 10378), 32 (RA 10653), 34 (RA 9337, 9504), 106, 107, 112, 114, 116, 148, 151, 237 (RA 9337), 108 (RA 9238, 9337), 109 (RA 9238, 9337, 10378, 10864), 110 (RA 9337, 9361), 141 to 145 (RA 9334, 10351), 149 (RA 9224), 174, 175, 177 to 180, 186 (RA 9243), 183 (RA 9243, 10001), 236 (RA 9337, 10378), 270 (RA 10021), 288 (RA 9334, 9337, 10351). The solo apply test passes: replace ops do not check prior text.
- Relettering inside partial sections: TRAIN Sec. 79 drops old (D) and (F) and reletters, Sec. 86(B) moves "Property Previously Taxed" to (3), Sec. 91 inserts (C) and moves (C) to (D), Sec. 128 drops (A)(3). The `x x x` after a relettered label means "the old text of the subsection now under this label".
- RA 11346 Sec. 288 `note` edit depends on 288 as left by TRAIN, which is itself partial.
- RA 11534 Sec. 28 is printed without the "(A) Tax on Resident Foreign Corporations" line; RA 11635 prints only 27(B).
- `tests/conftest.py` builds Lean before any test, so even this file's tests wait for `lake build`.

## Proposed learnings

- An extractor for amending laws must not merge `x x x` texts before the earlier eras exist | TRAIN's partial sections could not be matched against the 1997 base | `tools/` NIRC extractors | yes (a test that `partial` edits keep their marks)
- Check that a saved source page is complete before extracting | the digest.ph page of RA 11256 was cut off behind a login | `data/<id>/sources/` | yes (a survey test that the last amended section is on the page)

## Verification

- `uv run python tools/extract_nirc_b.py`: wrote 8 files, 153 edits. `--check`: passes.
- `uv run pytest -q tests/test_nirc_edits_b.py`: 67 passed.
- `uv run pytest -q`: 857 passed, 4 failed. The 4 failures are all in `tests/test_instrument.py` for nirc (`test_every_article_is_in_a_group`, `test_committed_versions_equal_replay`, `test_every_listed_change_is_edited`: "ra10963: no edit file", era `a` not on the branch; `test_gen_lean_check_passes`). Expected on the story branch until `nirc-replay`.
- No Lean files changed.

## Size

- Estimated L, actual L.
- Risk estimated medium, measured medium. The partial convention removes the merge risk from this node; what remains is the CREATE re-sectioning decision and the second-source RA 11256 page.
