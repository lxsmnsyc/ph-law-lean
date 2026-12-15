# Outcome: spl-text

The six special penal laws are instruments with history. Parser: `tools/parse_spl.py` (writes the base version, `instrument.json` and the edits; run `uv run python tools/replay.py <id>` and `tools/gen_lean.py <id>` after it). Tests: `tests/test_spl_text.py`, `PhLawTest/SplText.lean`. Base text: the Supreme Court E-Library page of each law, Lawphil as second copy (see `log.md`).

## Per law

| id | sections | base | versions | amending laws | corrections |
|---|---|---|---|---|---|
| ra9165 | 102 | 2002-07-04 | 2002-07-04, 2014-08-07 | RA 10640 (Sec. 21) | none |
| ra10175 | 31 | 2012-10-03 | 2012-10-03, 2022-08-23 | RA 11930 (Sec. 4) | none |
| bp22 | 7 | 1979-04-24 | 1979-04-24 | none | none |
| ra3019 | 16 | 1960-08-17 | 1960-08-17, 1961-06-17, 1976-01-01, 1978-01-24, 1982-03-16, 2016-08-16 | RA 3047, PD 677, PD 1288 (Sec. 7); BP 195 (Secs. 8, 9, 10, 11, 13); RA 10910 (Sec. 11) | 2, in BP 195 Sec. 13 (below) |
| pd1612 | 8 | 1979-03-02 | 1979-03-02 | none | none |
| ra9262 | 50 | 2004-03-27 | 2004-03-27 | none | none |

Section ids follow each law (`"1"` to `"102"`; none has a letter suffix). Headings are as printed, with one final full stop; RA 9165 Sec. 26 (E-Library prints none) and RA 10175 Sec. 6 have an empty heading.

Corrections, in `data/ra3019/corrections.json` (the other five files are empty):

- BP 195 Sec. 13, in the edit file's `corrections`: "snail" to "shall", "bur" to "but". Copies: `bp195` (Lawphil) and the same sentence in `ra3019` (Lawphil).
- Not made: "haying" and "tendency" in Sec. 3 of the base. A third copy (chanrobles) confirmed "having" and "pendency", but `tests/test_spl_survey.py` allows no extra saved page, so it was deleted. A later node with a third copy can add both.

## RA 11930

`data/ra10175/amendments.json` lists it as `amend` of Sec. 4, with the reason in `evidence`. The edit `data/ra10175/edits/ra11930.json` holds Sec. 4 without the line `(1) Cybersex. — ...`; (c) is followed by (2) as printed. Sec. 8 still names Section 4(c)(1) and is unchanged (`spl-refs`).

## RA 10640

It prints `x x x` for Sec. 21(2) and (4) to (8). The edit is full text: paragraphs (1) and (3) are the law's, the rest comes from the base, matched by label. The edit format forbids `partial` edits outside `printed/`, which this node does not own.

## Dates check

Three entries added to `data/dates-check.json` (`differences`): `ra9165` theirs-wrong (ours 2002-07-04, lexifina 2002-06-19), `ra10175` reading (2012-10-03, lexifina 2012-11-13), `pd1612` theirs-wrong (1979-03-02, lexifina 1979-06-15). `bp22`, `ra3019` and `ra9262` match lexifina. `tests/test_dates_check.py` passes.

## Lean

| law | modules |
|---|---|
| ra9165 | `Art01` (Secs. 1-3), `Art02` (4-35), `Art03` (36-40), `Art04` (41-46), `Art05` (47-48), `Art06` (49-50), `Art07` (51-53), `Art08` (54-76), `Art09` (77-86), `Art10` (87-89), `Art11` (90-93), `Art12` (94), `Art13` (95-102), `Edits` |
| ra10175 | `Ch01` (1-3), `Ch02` (4-7), `Ch03` (8-9), `Ch04` (10-20), `Ch05` (21), `Ch06` (22), `Ch07` (23-26), `Ch08` (27-31), `Edits` |
| bp22, ra3019, pd1612, ra9262 | `Main`, `Edits` |

Peak RSS (`/usr/bin/time -l lake env lean`): 612 to 627 MB for every module, 626 to 638 MB for the root files, 657 MB for `PhLawTest/SplText.lean`. The Kernel import is about 610 MB of that. No module needed splitting, so the Articles of RA 9165 could be merged if fewer modules were wanted.

## Deviations and gotchas

- No page was added to the saved sources. Chanrobles fetches returned its home page (four laws) or a page the survey test forbids (RA 3019); they were deleted with their `SHA256SUMS` lines. The Official Gazette returns 403.
- Not corrected although two copies agree against E-Library: see `log.md`. Slips left as printed include "rap," (RA 9262 Sec. 3), "Provider, further" (RA 9165 Sec. 21(4)), a "?" for each closing quotation mark of RA 10175 and RA 10640, "Title.?" (PD 1612 Sec. 1) and "Septemmber" in E-Library's header line of RA 10175. `spl-refs` may make some of them findings.
- The base text of RA 3019 Sec. 3 has (a) to (k) set by the parser, not by the page (see `log.md`).
- The brief's owned list has no `printed/` folder, so RA 10640's `x x x` form is not kept; the test checks that the edit's own paragraphs are printed and the others are the old lines.
- `data/ra10175/amendments.json` (shared path) was edited for the RA 11930 decision. `data/dates-check.json`, `PhLaw.lean` (`tools/gen_root.py`) and `Audit.lean` (`tools/audit.sh`) changed as the brief expects. No other shared path changed.
- Words in the laws that the audit script flags (`sorry`, `axiom`, `native_decide`): none occur.
