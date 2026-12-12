# Outcome: nirc-replay

## Built

- `data/nirc/versions/<date>.json`: 31 dated versions after the base, written by `uv run python tools/replay.py nirc` (32 laws; RA 11346 and RA 11467 share 2020-01-01). Latest 2026-04-09.
- `PhLaw/Nirc/**`, `PhLaw/Nirc.lean`: `uv run python tools/gen_lean.py nirc`. `PhLaw.nirc.replay_ok`, `history_ok` and `listed_ok` hold (`lake build` passes, 221 jobs). `PhLaw.lean` regenerated; `Audit.lean` unchanged (443 names).
- `tools/compare_nirc.py`, `data/nirc/compare.json`, `data/nirc/sources/consolidated/` (edition PDF, its text layer, `causes.json` for the merge notes, `SHA256SUMS`), `tools/pdftxt.swift`, `tests/test_nirc_compare.py` (8 tests).
- CREATE re-sectioning: `amendments.json` lists RA 11534 Secs. 312 and 313 as `insert`; the edit comes from `tools/extract_nirc_b.py` (`from_base`), then `merge_nirc.py`.

## Gate: what to decide

### 1. CREATE Secs. 291 and 292 (default applied)

RA 11534 Sec. 16 says only that the old Titles XIII and XIV "shall re-sectioned accordingly". Applied: old Sec. 291 (Repealing Provisions, heading "In General.") is now Sec. 312, old Sec. 292 (Separability Clause) is Sec. 313, each an `insert` carrying the 1997 text. The edition (BIR) has no Sec. 312 or 313 at all, so there is no outside check. Groups: Title13 = 291 to 311 (the new Tax Incentives Title), Title14 = 312 to 313. The brief said Title14 widens to 291 to 313; that would overlap Title13, so I split it this way. Lean names do not depend on groups. If you prefer another numbering, change `from_base` in `tools/extract_nirc_b.py`, the two `amendments.json` entries and the last two groups, and rerun.

### 2. RA 11256 date (not settled)

Its clause: 15 days after publication. No page I could reach gives the publication date (Lawphil has none; E-Library and digest.ph give 2019-03-29, the approval date; GMA News reported the signing on 2019-05-21). The brief's 2019-07-02 is not confirmed, so `amendments.json` keeps 2019-03-29. No section text depends on it (later laws that touch Secs. 32 and 151 come years later). Send me the publication date if you have it.

### 3. The edition and what it can check

- The BIR page https://www.bir.gov.ph/tax-code loads its text from a separate API in the browser, so a plain fetch holds none. I did not call that API. Saved instead: a copy of the same page printed to PDF on 2022-06-20 and kept by FAOLEX (https://faolex.fao.org/docs/pdf/phi210318.pdf, 225 pages, 2.4 MB). Its heading says "as amended by RA 10963, 11256, 11346, 11467 and 11534", but the body also holds RA 11590 text (Sec. 125-A).
- So the comparison is with our version in force on 2022-06-20 (2021-12-10, after RA 11635), not today's. 89 sections that later laws changed (RA 11976, 12023, 12066, 12079, 12214, 12253 and others) are listed under `after_edition` in `compare.json` and are not checked at all. The comparison cannot tell you whether the post-2021 text is right. A newer edition would be needed (the live BIR page, if its API text is saved by hand).
- The PDF text layer is rough: it turns fi, fl, ff, ffi into other glyphs. The tool treats a word as equal when it differs from ours only there. The text layer came from macOS PDFKit (`tools/pdftxt.swift`, macOS only); no PDF library is installed. The edition parse drops the web page's 'back to nirc outline' link text wherever it occurs.

### 4. Counts per cause

Compared: 323 sections of ours, 325 of the edition; 147 differ.

| cause | count | how it is set |
| --- | --- | --- |
| `law` | 54 | computed by `tools/compare_nirc.py`: our differing run is verbatim in the saved page (with context) and is a slip of the law |
| `merge` | 11 | hand decision in `causes.json`, each with a specific note |
| `edition` | 82 | computed: every other difference; ours follows the saved law page, the edition misprints, restyles, adds or omits words |
| `extract` | 0 | none left |
| `unknown` | 0 | |

The `law` rule (see the tool's docstring): a run of ours is verbatim in the saved page of the amending laws or the 1997 base page, and either its one word is in no place of the edition and is one letter off the edition's word, or the edition's reading with the same context (one word for a one-letter slip, up to three otherwise) is printed elsewhere in the saved pages while ours is printed nowhere else. A section takes `law` when one run passes. `tests/test_nirc_compare.py` recomputes the rule: every `law` entry passes it and every `edition` entry fails it. The rule is a heuristic: a section called `law` may also hold `edition` runs, and a misprint of the edition that the pages happen to attest elsewhere can pass it. The reviewer's list (Secs. 45, 67, 68, 87, 101, 125-A, 130, 147, 208, 257) is `law`, and a test pins it. 43 of the 147 sections were never amended.

### 5. Every `merge` difference

The merge notes are in `data/nirc/sources/consolidated/causes.json`. In short: Sec. 25 (RA 11534, 11590 words kept by the fill), 27 (running line 24 kept; the edition lacks it), 28 (15 percent option proviso and (4) Offshore Banking Units kept by the tail rule), 34 ((M) Premium Payments kept), 58 (quarterly filing sentence and payment proviso kept), 86 (relettering; the edition runs Sec. 87 into it), 106 ((i) and (ii) of the customs territory paragraph), 109 (Subsection (2) kept), 141, 144 and 265.

Review of Secs. 109, 141 and 144 (RA 11467), re-read against the saved page and the rule "drop running text only where the law's wording shows it":

- Sec. 144: flipped to keep. The law says 'Section 144 ... is hereby amended to read as follows'; that clause covers the whole section, so it does not decide one paragraph. The running (B) packing, export and import paragraphs, the (B) minors paragraphs and the health-warning, one-year and eighteen-month labelling paragraphs, and the running (C) volume, export, import and 30-day registration paragraphs now stay (`continue` for printed lines 7 and 10, `keep_before` for 28 in `merge.json`). The BIR edition keeps them. Open point for nirc-findings: the printed 'Selling heated tobacco products to persons below twenty-one (21) years old' paragraph overlaps the kept minors paragraphs in subject.
- Sec. 141: flipped to keep the one paragraph 'All distilled spirits existing in the market ... latest price survey' (`continue` for printed line 27). The rate schedule drop (the running (a) and (b) 2013 and 2015 schedules) stays: the law prints the whole schedule anew.
- Sec. 109: stays kept (no change in text). Quote: the printed chapeau says 'Subject to the provisions of Subsection 2 hereof', so the law itself points at Subsection (2).
- Secs. 142 and 143 (RA 11467) carry the same drop pattern as Sec. 141 and were not re-read (the review named only 141, 144 and 109): a lead.

### 6. `unknown`

None.

## Leads for nirc-findings

- RA 11346 and RA 12253 rename chapters and titles. Group titles are not dated in the data, so they stay as they are.
- RA 10963 prints "holiday pay, pay received by" for Sec. 24(A)(2)(b): the words "overtime pay, night shift differential pay and hazard pay" are lost in the law's own print (the edition and RA 9504 have them). Kept as printed.
- RA 8424 Sec. 257 ("one hundred pesos (P100,000)", the edition adds "thousand") and Sec. 45 ("the basis of which", the edition adds "upon"): the law's own print, kept. Both are labelled `edition` in the data, since the tool cannot tell a law slip from a restyling; they are examples of the `edition` count that are really `law`.
- The edition (BIR, 2022) omits Secs. 312 and 313; it prints Secs. 29, 35, 62 and 89 as "REPEALED".
- The BIR page lists "RA 11534" as the last amending law although its body holds RA 11590 text (Sec. 125-A, offshore gaming).
- RA 11590 was later repealed by RA 12312 (survey outcome); the compared text still holds it.

## Deviations

- Files outside the owned paths, each with one reason:
  - `tools/extract_nirc_b.py`: new `from_base` rule for the RA 11534 Secs. 312 and 313; reran it and `tools/merge_nirc.py` (`printed/b/ra11534.json`, `edits/ra11534.json` changed by two inserts).
  - `tools/extract_nirc_a.py`: removed the correction "fuson design" to "fusion design" (RA 10351 Sec. 8); reran it, `merge_nirc.py` and `replay.py`. This was the only `extract` cause: the saved page and the edition both print "fuson", so the law prints it, and the trust rule is to keep the law's typos. `data/nirc/printed/a/ra10351.json` and `data/nirc/edits/ra10351.json` changed by that word.
  - `tests/test_nirc_base.py`: the two group tests followed the 1997 section ids; they now follow CREATE (Title13 291 to 311, Title14 312 to 313).
  - `tests/test_nirc_edits_b.py`: Secs. 312 and 313 added to `NO_BLOCK` (their text is not on the page). `tests/test_nirc_survey.py` (owned): `NOT_NAMED` for the same two sections.
  - `CLAUDE.md`: `nirc` added to the instrument list (one word).
  - `data/nirc/instrument.json` (owned) groups changed as above; `tools/parse_nirc.py` now writes the groups up to Sec. 290 and keeps the later groups of `instrument.json`, so a rerun is safe (review fix); `tests/test_nirc_base.py` compares the groups up to Sec. 290 in full and pins the last two.
- The edition is the 2022 print of the BIR page, not "today's" text (item 3). `compared_with` is 2021-12-10.
- The edition is a PDF, saved with a derived text layer (`fao-phi210318.txt`) that the tool reads; the PDF and the text are both hashed.
- `law` and `edition` are computed by the tool (rule above); only `merge` is a hand label, in `causes.json` (the tool stops if a merge note names a section that does not differ or has no merge decision).

## Stubs left

- None. 

## Gotchas

- `lake build` of `PhLaw/Nirc.lean` takes about 1 to 2 minutes; `PhLaw/Rpc.lean` several minutes from a cold worktree. Two `lake build` runs at once block each other.
- `tests/conftest.py` runs `lake build` before every pytest run.
- `tools/compare_nirc.py --show` prints the hunks; `--check` is what the test runs.
- If a later node saves a newer edition, change `EDITION_DATE`, `PDF`, `TEXT` and the section regex in `tools/compare_nirc.py` (the BIR page uses "SEC. n.", "Sec. n.", "SEC. n Heading" and "SECTION n-A Heading").

## Proposed learnings

- Save a consolidated edition together with the tool that made its text layer, and hash both | the PDF has no text tool in this repo | data/*/sources/consolidated | yes (`test_edition_files_match_sha256sums`)
- Compare against the edition's own date, not today | the heading of an edition lags its body and print date | tools/compare_nirc.py | no

## Verification

- `uv run python tools/replay.py nirc`: wrote 31 versions, latest 2026-04-09.
- `uv run python tools/gen_lean.py nirc` then `--check`; `python3 tools/gen_root.py`; `python3 tools/audit_axioms.py`: 443 names use only Classical.choice, Quot.sound, propext.
- `extract_nirc_a.py --check`, `extract_nirc_b.py --check`, `merge_nirc.py --check`, `compare_nirc.py --check`: pass (the tests run them).
- `lake build`: Build completed successfully (221 jobs).
- `uv run pytest -q --ignore=tests/test_roundtrip.py`: 1575 passed, 6 skipped. `uv run pytest -q tests/test_roundtrip.py`: 84 passed. Together 1659 passed, 6 skipped, 0 failed (after the review fixes).
- `bash tools/audit.sh`: ok, 443 names.

## Size

- Estimated L, actual L. Finding an edition that could be read took most of the time (BIR page loads by script; the PDF has broken ligatures).
- Risk estimated medium, measured medium. The comparison covers only up to 2022; a rule-assigned cause label can hide a real extract error among the 119 `edition` sections.
