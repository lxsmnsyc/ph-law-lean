# Log: nirc-typos

- Branch `feat/nirc-typos` reset to main (d66f067).
- Second copies tried: E-Library HTML (ids 2/8724 RA 9504, 2/51245 RA 10351, 2/92612 RA 11467, 2/97876 RA 12023, 2/96948 RA 11976, 2/98085 RA 12066, 2/99213 RA 12214, 2/99695 RA 12253, 2/3896 RA 8424) and the signed scans: Lawphil `pdf/ra_<n>_<year>.pdf` and the ADB PDF of RA 10963 (https://lpr.adb.org/sites/default/files/2024-04/philippines-ra-10963-rrd.pdf, the Records Management copy). The scans have no text layer (except RA 12214); read with macOS Vision OCR and by eye.
- Finding: Lawphil and the E-Library HTML copy often print the same slip while the signed scan prints the corrected form (RA 10351 "(BIR)" and "(180)", RA 11467 "(P52.00)", RA 12023 "Use or Lease", and more). So agreement of the two web copies does not show that the law prints the slip. Where a scan prints the corrected form, the slip is fixed in the data (R1) and is not a finding.
- RA 10963 Sec. 24(A)(2)(a): the scan prints "Over P2,000,000 but not over P8,000,000". The "5,000,000" row is a Lawphil slip. Fixed in the data.
- No E-Library page for RA 10378 or RA 12316 (search found none); the Lawphil scan is the second copy for both. The Official Gazette and the Senate site return 403.
- RA 9504: no scan found (Lawphil `pdf/` path is 404). Lawphil and E-Library print "P5000,000".
- Fixed in the data (extractors a, b, c, corrections.json), pipeline rerun: parse_nirc, extract a/b/c, merge_nirc, replay, gen_lean, compare_nirc, gen_root, audit_axioms, readme.
- Findings left: RA 9504 "Over P5000,000" (no scan found), RA 10963 holiday-pay words (scan prints the short form), RA 12214 Sec. 34 two (M).
- Tests changed: tests/test_nirc_edits_a.py (a source may be a .pdf scan), tests/test_nirc_compare.py (Secs. 45 and 257 are fixed now), tests/test_nirc_survey.py (second-copies.json).
- The machine swaps hard when several lean builds run; the cold `PhLaw/Rpc.lean` compile took an hour. Data tests ran with a fake `lake` on PATH (`conftest` builds first): 1563 passed, the rest need Lean.
