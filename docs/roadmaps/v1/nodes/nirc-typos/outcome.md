# Outcome: nirc-typos

## Built

- `data/findings/nirc-typos.json` and `PhLaw/Findings/NircTypos.lean`: 3 typo findings (category `typo`).
  - `nirc-typo-ra9504-sec24-rate-row`: "Over P5000,000" in the RA 9504 table of Sec. 24 (Read, cites at 2008-06-17 and 2016-06-10).
  - `nirc-typo-ra10963-sec24-proviso-words`: RA 10963 drops "overtime pay, night shift differential pay and hazard pay" from the Sec. 24(A)(2)(a) proviso (Lean: `sec24_2018_drops_overtime_words` proves the words are absent on 2018-01-01; cites at 2016-06-10, 2018-01-01, 2026-04-09).
  - `nirc-typo-ra12214-sec34-two-m`: two paragraphs labelled (M) in Sec. 34 from 2025-05-29 (Read).
- 21 data-fix rows below (27 single corrections; one row can hold several), each with a saved second copy. The extractors, `data/nirc/corrections.json` and the pipeline were rerun: `printed/`, `edits/`, `versions/`, `PhLaw/Nirc/**`, `compare.json` changed.
- Second copies in `data/nirc/sources/` (with `SHA256SUMS`, and `second-copies.json` for the url and use of each): `scan-ra10351.pdf`, `scan-ra10378.pdf`, `scan-ra10963.pdf` (3 pages of the Records copy), `scan-ra11467.pdf`, `scan-ra11976.pdf` (6 pages), `scan-ra12023.pdf`, `scan-ra12066.pdf` (2 pages), `scan-ra12214.pdf`, `scan-ra12253.pdf`, `scan-ra12316.pdf`, `elib-ra8424.html`, `elib-ra9504.html`.
- `tools/extract_nirc_c.py` now corrects a table cell too (RA 11976 Sec. 21).

Key result: the E-Library HTML page is not an independent check. Lawphil and the E-Library page printed the same slip in most of the leads, and the scan (Lawphil `pdf/` copy, or the ADB Records copy of RA 10963) printed the corrected form. The earlier nodes kept those slips as "the law's own print". They are web transcription slips and are fixed under rule R1.

### RA 10963 Sec. 24(A)(2)(a), the answer

The row "Over ₱2,000,000 but not over ₱5,000,000" is a Lawphil slip, not the law's print. The scan of the Records copy hosted by ADB (printed page 6, page 4 of 54 of the PDF) prints "Over P2,000,000 but not over P8,000,000 | P490,000 + 32% ...". The data now holds "not over ₱8,000,000", so every income has a row in 2018 to 2022. The words missing from Sec. 24(A)(2)(b) ("holiday pay, pay received by") are the law's own print: the ADB scan prints "the holiday pay, / pay received by" over printed pages 6 and 7. That is finding `nirc-typo-ra10963-sec24-proviso-words`.

### Data fixes (21 rows, 27 corrections; one is not a lead)

| Law and section | Web copies printed | Fixed to | Second copy |
| --- | --- | --- | --- |
| RA 10963 Sec. 24 | not over ₱5,000,000 (2018 to 2022 table) | not over ₱8,000,000 | scan-ra10963 |
| RA 10963 Sec. 33 | (a) Imposition of Tax | (A) | scan-ra10963 |
| RA 10378 Sec. 28 | (3). International – Carrier. — | (3) International Carrier. – | scan-ra10378 |
| RA 10351 Sec. 141 | (B1R) | (BIR) | scan-ra10351 |
| RA 10351 Sec. 288 | (] 80) days | (180) days | scan-ra10351 |
| RA 11467 Sec. 141 | (A.), twenty-two percent 22%), Fifty-two pesos (P59.00) | (A), (22%), (P52.00) | scan-ra11467 |
| RA 11467 Sec. 263 | (P100.000.00) | (P100,000.00) | scan-ra11467 |
| RA 11467 Sec. 265 | (P50,000,000,00); also (P500,000,000-00), not a lead | (P50,000,000.00); (P500,000,000.00) | scan-ra11467 |
| RA 12023 Sec. 108 | Use of Lease | Use or Lease | scan-ra12023 |
| RA 12023 Sec. 109 | (C) x x x. | (CC) x x x. | scan-ra12023 |
| RA 12023 Sec. 114 | Return and payment | Return and Payment | scan-ra12023 |
| RA 11976 Sec. 236 | Registration, Requirements. | Registration Requirements. | scan-ra11976 |
| RA 11976 Sec. 269 | violations Committed | Violations Committed | scan-ra11976 |
| RA 11976 Sec. 114 | return and Payment | Return and Payment | scan-ra11976 |
| RA 11976 Sec. 21 table | (P3,000.00), (P20,000.00), (P1,000,000.00) | (P3,000,000), (P20,000,000), (P1,000,000,000) | scan-ra11976 |
| RA 12066 Sec. 106 | zero percent (5%) | zero percent (0%) | scan-ra12066 |
| RA 12253 Sec. 34(B)(2) | No declaration shall be allowed | No deduction shall be allowed | scan-ra12253 |
| RA 12316 Sec. 148 | Manufactures Oils | Manufactured Oils | scan-ra12316 |
| RA 8424 Sec. 84 | 200,000 to 550,000 row | 500,000 | elib-ra8424 |
| RA 8424 Sec. 257 | One hundred pesos (P100,000) | One hundred thousand pesos | elib-ra8424 |
| RA 8424 Sec. 45 | the method of accounting the basis of which | ... accounting upon the basis of which | elib-ra8424 |

The three RA 8424 fixes (Secs. 45, 84, 257) rest on the E-Library HTML page only; there is no scan. They are accepted because each is arithmetically or grammatically clear (a table row 200,000 to 550,000 followed by a row from 500,000; "One hundred pesos (P100,000)"; "the method of accounting the basis of which"). Secs. 45 and 257 were called "the law's own print" in `nirc-replay`.

The ADB PDF is a scan of the Records copy with no enrollment or signature page among the 3 saved pages, so it is called a scan, not a signed copy.

### Rejected

- RA 10963 "Sec. 180" printed for Sec. 181: the Records copy prints "SEC. 181. Stamp Tax Upon Acceptance of Bills of Exchange"; the data already holds the section as 181 and no data text holds the slip.
- RA 12253 Sec. 34(B)(1) "(1) General" and RA 12214 Sec. 28(A)(7) "Offshore Gaming Licenses": the scans print them so, and they are not slips.
- RA 11467 Sec. 265 bare "(a)": the scan prints "(a)", as the Code does.
- RA 11976 Sec. 34 lettering skips (L): follows from the repeal of (K) with only "the succeeding paragraph" renumbered. Not a slip.
- RA 12023 label `(C)` and the other leads about marks that a law leaves out (RA 11534 Secs. 27 and 28, RA 11976 Sec. 128, RA 12214 Sec. 27(5)): not typos; they are merge decisions in `nirc-merge`.
- Leads about references, renumbering, the edition's omissions, CREATE re-sectioning, RA 12253 Sec. 151-A(A), RA 12312 and RA 11590: belong to `nirc-refs` or the history nodes.

## Deviations

- Headings cannot be checked by `cite` (a heading is a plain string). The brief's heading leads were all fixed in the data, so no heading finding was needed.
- Three findings, not the 15 to 20 the brief suggests: the scans removed most of the leads. `nirc-typo-ra9504-sec24-rate-row` rests on two web copies only (no scan of RA 9504 found; the Lawphil `pdf/` link is 404, the Official Gazette and the Senate site return 403). It may be a web slip too. Its statement says so.
- Files outside the owned paths: `tests/test_nirc_survey.py` (`correction_sources` also reads `data/nirc/sources/second-copies.json`, so a second copy that only a finding relies on is not reported as an unlisted page). `README.md`, `FINDINGS.md`, `PhLaw.lean` and `Audit.lean` are regenerated.
- The ADB PDF of RA 10963 is 25 MB, so only 3 pages are saved (`scan-ra10963.pdf`); the url and page numbers are in `second-copies.json`. The same for RA 11976 (6 of 22 pages) and RA 12066 (2 of 27).

## Stubs left

- None.

## Gotchas

- Lawphil and the E-Library HTML may print the same slip. For any later fix, read the scan (`https://lawphil.net/statutes/repacts/ra<year>/pdf/ra_<n>_<year>.pdf`). The scans have no text layer (except RA 12214), and the PDF page is rotated 270 degrees: render it with `PDFPage.thumbnail`, not `PDFPage.draw`, or the right half of each spread is cut off. `tools/pdftxt.swift` (`swiftc -O -o pdftxt tools/pdftxt.swift && ./pdftxt in.pdf out.txt`) writes only the text layer.
- A correction `from` must occur once in the page of its law. The correction lists are in `tools/extract_nirc_a.py` (`w.typo(..., source=...)`), `tools/extract_nirc_b.py` (`CONFIG[...]["corrections"]`), `tools/extract_nirc_c.py` (`CORRECTIONS`) and `data/nirc/corrections.json` (RA 8424).
- RA 9504 was not checked against a scan. If one is found and prints "Over P500,000", fix the page and drop the finding.
- The E-Library search is a POST with a session token; a script that posted to it was refused here. Get the `showdocs/2/<id>` ids from a web search instead.

## Proposed learnings

- A second copy that is a transcription of the same source does not confirm a slip as the law's print. Check the scan | the E-Library and Lawphil pages agreed on 20 slips that the scan prints correctly | `data/*/sources/` | no

## Verification

- `uv run python tools/extract_nirc_a.py`, `extract_nirc_b.py`, `extract_nirc_c.py`, `tools/parse_nirc.py`, `tools/merge_nirc.py`, `tools/replay.py nirc`, `tools/gen_lean.py nirc`, `tools/compare_nirc.py`: ran without error after the fixes.
- `lake build`: Build completed successfully (223 jobs).
- `uv run pytest -q`: 1660 passed, 0 failed, 6 skipped.
- `bash tools/audit.sh`: ok, 452 names use only Classical.choice, Quot.sound, propext.
- `uv run python tools/audit_axioms.py` and `uv run python tools/readme.py` rerun: `Audit.lean`, `README.md`, `FINDINGS.md` list the three new findings.

## Size

- Estimated M, actual L. Reading scans by OCR and the pipeline reruns took most of the time.
- Risk estimated medium, measured medium. The data fixes change text that other findings may cite; the full `lake build` is the check.
