# lgc-edits outcome

12 laws, 12 edit files in `data/lgc/edits/`, 12 new versions (13 dates with the base) in `data/lgc/versions/`, 1992-01-01 to 2024-07-05. `PhLaw.lgc.replay_ok`, `history_ok` and `listed_ok` build. `PhLawTest/LgcEdits.lean` has 36 `cite`s on both sides of each law. Test: `tests/test_lgc_edits.py` (16 tests).

## Edits per law

| law | effective | sections |
|---|---|---|
| RA 7808 | 1994-09-03 | 532 replace: (a) and the two paragraphs after it; (b) to (d) from before |
| RA 8185 | 1996-07-05 | 324 replace: (d) and its three paragraphs; opening line and (a) to (c) from before |
| RA 8553 | 1998-03-07 | 41 replace: (b) and its second paragraph; (a) and (c) from before. The 1991 base reads "as may be provided for by law"; the Act's (b) is the district rule, so the edit is the Act's own words |
| RA 8524 | 1998-03-10 | 43 replace (whole section printed) |
| RA 9009 | 2001-06-30 | 450 replace (whole section) |
| RA 9164 | 2002-04-02 | 424, 428 replace |
| RA 9244 | 2004-03-16 | 70, 71 replace (labels `a.`, `1.` written `(a)`, `(1)`; the Act restarts its numbers inside Sec. 70(b), kept) |
| RA 9640 | 2009-08-25 | 140 replace (whole section) |
| RA 10742 | 2016-02-04 | repeal 329, 423 to 439 (18 Sections) |
| RA 11535 | 2021-05-11 | 443, 454, 463, 487 replace (partial, see below) |
| RA 11683 | 2022-04-10 | 450 replace |
| RA 12001 | 2024-07-05 | 199 replace (three paragraphs out), repeal 212, 219 |

Headings are not set in any edit: no law changes one (RA 8524 prints "Term of office", a capital letter only).

## Fills from `x x x`

Only RA 11535 prints marks. `data/lgc/printed/ra11535.json` holds the four sections as printed (`partial`, lines like `(b) x x x`, `x x x`, `(e) x x x.`). The edits fill each mark from the version before (the 1992 base, no law touched these sections):
- 443: printed (a); (b) to (e) from the base.
- 454, 463: printed (a) and (b); the line `x x x` after (b) is the base's population-office paragraph; (c) to (e) from the base. The printed (b) no longer lists a cooperatives officer.
- 487: printed (a), the new "mandatory" paragraph, (b) with items (1) to (4); `(5) x x x` is base (5), `(c) x x x.` is base (c).

RA 7808, 8185 and 8553 restate part of a section without marks; the rest comes from before, and each edit has a `note`. RA 12001 prints no text for Sec. 199: the edit is the old text without (e), (g), (o), a `note` says so. The remaining letters are not changed.

## Corrections

None. A word is corrected only when two other copies of the same sentence print it. Each amending law has two copies, the Lawphil page (the text taken here) and the E-Library page, so only one other copy exists. The earlier version of a section (RA 7160 of 1991) and a different law (RA 9009 for RA 11683) are not copies. No edit file has `corrections`; every slip stays as Lawphil prints it, and `lgc-refs` records them as findings:
- RA 9640 Sec. 140: "from the admissions fees" (no full stop), "devided", "paintings, and art", "interest and penalties". E-Library prints "admission fees.", "divided", "painting and art", "interests and penalties" (and "exempts" in (c)).
- RA 9244 Sec. 70: "local government nits", "to the positive and thereafter", "three (3) days form the issuance", "publication a national newspaper" (no "in"), "justifications therefore". E-Library prints "units", "position", "from", "in a national newspaper", "therefor".
- RA 11683 Sec. 450: "of at least territory of at least one hundred" (RA 9009 and its copies print "of at least one hundred", a different law) and "not less than one by the PSA" (population missing; E-Library prints both the same).
- RA 11535: "a provincial accountant. a provincial engineer", "Al provincial CDO" (Sec. 463), "preferable a resident" (Sec. 487). E-Library prints them too.

## Amendment list

- `ra11032` removed from `data/lgc/amendments.json` and from `EXPECTED` in `tests/test_lgc_survey.py` (orchestrator decision): Sec. 11 says Sec. 152(c) is "amended accordingly" and prints no text. Both saved pages stay, in `LEFT_OUT`. `lgc-tax` records it as a finding.
- No other change. RA 11054 stays left out. RA 11683 keeps its `missing` entry in `data/dates-check.json` (effective date = approval date).
- 12 laws now; sections touched: 33.

## Other files

- `tests/test_lgc_base.py`: removed the TEMPORARY test. `tests/test_instrument.py`: `lgc` out of the skip. `gen_lean.py lgc --check` now passes.
- `PhLaw/Lgc.lean`, `PhLaw/Lgc/Edits.lean` and eight Book modules (generated, now with the history), `README.md` (generated block), `PhLaw.lean` unchanged by `gen_root.py`. `Audit.lean` is rewritten by `tools/audit.sh`.
- No file outside the brief's paths was edited.

## Module RSS

`/usr/bin/time -l lake env lean`: `PhLaw/Lgc.lean` 0.81 GB, `PhLaw/Lgc/Edits.lean` 0.65 GB, `Book02/Title02` 0.66 GB, `PhLawTest/LgcEdits.lean` 0.66 GB. Whole `lake build` 0.78 GB. No split needed.

## Gotchas

- The Lawphil pages are one `<p>` per paragraph, but `parse_lgc.page_lines` joins them; split on `<p>`, `<br>`, `<blockquote>` to get paragraphs.
- Lawphil's RA 11683 page has a watermark (`ℒαwρhi৷`) inside Sec. 450(b), and `<cite>` marks after some sections; the test strips both before comparing words.
- Versions exist only on law dates; to read the text the day before a law, take the version before it (the test has `by_date`).
- RA 8553 amends only Sec. 41(b), not Sec. 43 (the Lawphil note on Sec. 43 is wrong).
