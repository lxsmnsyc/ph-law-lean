# Outcome: spl-refs

The six special penal laws (RA 9165, RA 10175, BP 22, RA 3019, PD 1612, RA 9262) are in the reference and numbering checks, and `data/findings/spl-refs.json` (11 findings, `PhLaw/Findings/SplRefs.lean`) and `data/findings/spl-typos.json` (8 findings, `PhLaw/Findings/SplTypos.lean`) record what the checks and a word-by-word reading found. Tests: `tests/test_refs_check.py`, `tests/test_numbering.py`, `tests/test_spl_survey.py`, `tests/test_spl_text.py`.

## References checked

The reader (`tools/gen_refs.py`) reads today's text of each law (the latest version). Output in `data/refs/<id>.json`, proofs in `PhLaw/Refs/<Id>.lean` and `PhLaw/Refs/Cross.lean`.

| law | units | mentions | references (joined) | own Sections | to another instrument | resolve | other-law mentions | relative phrases | numbers in words |
|---|---|---|---|---|---|---|---|---|---|
| ra9165 | 102 | 46 | 45 | 44 | 1 (Labor Code Art. 282) | 45 | 3 | 39 | 0 |
| ra10175 | 31 | 13 | 6 | 5 | 1 (RPC Art. 355) | 6 | 1 | 2 | 0 |
| bp22 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ra3019 | 16 | 6 | 6 | 6 | 0 | 6 | 0 | 5 | 2 |
| pd1612 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| ra9262 | 50 | 25 | 9 | 7 | 2 (Family Code Arts. 73, 58) | 9 | 3 | 7 | 0 |
| total | 214 | 90 | 66 | 62 | 4 | 66 of 66 | 7 | 56 | 2 |

All 66 references resolve: the kernel proves each names a unit with text today. No failing-reference finding was needed. The two numbers in words (RA 3019 Secs. 3 "thirteen" and "nine") are proved by hand in `spl-refs-ra3019-numbers-in-words`. Numbering: ids run from 1 to the last Section on every dated version of every law, with no exception (`spl-refs-numbering`, 13 version theorems).

Tool changes (shared paths): the six laws added to `INSTRUMENTS` and `VERSIONED`; `RULE_AFTER` (a "Section N, Rule M of the Rules" is an other-law mention, not a Section of the Act); `law_mentions` (laws named by number or title) written for the six laws only; `Audit.lean` regenerated.

## Findings

References, fossils and history (`spl-refs.json`):

- `spl-refs-all-resolve` (reference, Lean): the 66 references resolve; counts per law as above.
- `spl-refs-numbering` (history, Lean): numbering of every version.
- `spl-refs-ra9165-sec3-names-sec34` (reference, Lean): Sec. 3(c) names "Section 75, Article VIII" in E-Library; Lawphil and Chan Robles print "34", a Section of Article II.
- `spl-refs-ra10175-sec8-names-repealed-4c1` (fossil, Lean): Sec. 8 still penalizes 4(c)(1), which RA 11930 repealed.
- `spl-refs-ra9165-names-ra6425` (fossil, Lean): Secs. 55 and 66 still name RA 6425, which Sec. 100 repealed.
- `spl-refs-ra9165-sec98-act3814` (reference, Read): Sec. 98 calls the Revised Penal Code Act No. 3814; it is Act No. 3815. All three copies agree, so not corrected.
- `spl-refs-rpc-supplementary` (reference, Lean): how each law names the Code: RPC Art. 10; RA 9262 Sec. 47, BP 22 Sec. 5, RA 10175 Secs. 6, 7, 4(c)(4), PD 1612 Sec. 3; RA 9165 Sec. 98 turns the Code off except for minors and Sec. 25 applies it; RA 3019 Secs. 12 and 13 name bribery and Title Seven.
- `spl-refs-penalty-names` (reference, Lean): RA 9262 Sec. 6 "prison mayor" and RA 10175 Sec. 20 "prision correctional" are not names in RPC Art. 25. All three copies print both.
- `spl-refs-ra3019-numbers-in-words` (reference, Lean): "Section thirteen" and "Section nine" resolve.
- `spl-refs-paragraph-letters` (reference, Read): the paragraph letters the laws name exist, except 4(c)(1).
- `spl-refs-other-laws-unresolved` (reference, Read): the other laws named by number, none an instrument here.

Typos (`spl-typos.json`):

- `spl-typo-base-corrected` (Read): the 13 corrections below.
- `spl-typo-ra3019-bp195-sec13` (Read): the two earlier corrections ("snail", "bur").
- `spl-typo-ra9262-sec39-chr` (Lean): E-Library leaves out the Commission on Human Rights.
- `spl-typo-ra9262-sec5-big-i` (Read): "5(I)" in Secs. 23 and 24.
- `spl-typo-ra9165-copies-differ` (Read): five sites where Lawphil and Chan Robles agree against E-Library but E-Library's word fits.
- `spl-typo-ra3019-copies-drop-words` (Lean): Lawphil and Chan Robles drop "first" (Sec. 7) and "fair" (Sec. 9) and print "violation".
- `spl-typo-bp22-sec2-five` (Read): Lawphil drops "five".
- `spl-typo-ra10175-closing-quote` (Read): "?" for a closing quotation mark in Secs. 1 and 8.

## Corrections and their copies

All 13 are in `data/<id>/corrections.json`, base text, source E-Library; the two other copies are Lawphil (`<id>.html`) and Chan Robles (`chanrobles-<id>.html`).

| law | Sec. | from | to |
|---|---|---|---|
| ra3019 | 3 | haying | having |
| ra3019 | 3 | tendency | pendency |
| ra9262 | 3 | rap, | rape, |
| ra9262 | 3 | harrasment | harassment |
| ra9262 | 5 | belongingness | belongings |
| ra9262 | 8 | belongingness | belongings |
| ra9262 | 24 (heading) | Prescription Period. | Prescriptive Period. |
| ra9262 | 26 | incure | incur |
| ra9165 | 21 | Provider, further | Provided, further |
| ra9165 | 97 | effectively | effectivity |
| pd1612 | 3 | prision correctional (x3) | prision correccional |

Sec. 21 of RA 9165 is replayed into the RA 10640 text, so the 2014 version has the corrected word too. `parse_spl.py`, `replay.py` and `gen_lean.py` were rerun for `ra3019`, `ra9262`, `ra9165` and `pd1612`.

New saved pages (third copies, allowed by name in `tests/test_spl_survey.py`): `chanrobles-ra3019.html`, `chanrobles-ra9262.html`, `chanrobles-ra9165.html`, `chanrobles-ra10175.html`, `chanrobles-pd1612.html`.

## Leads that stay unresolved

- RA 9262 Sec. 39, the Commission on Human Rights: two saved copies print it, E-Library does not. Not corrected because the item letters of the base come from the parser's `LETTERED` table (`tools/parse_spl.py`, not a path of this node) and a correction cannot hold a label.
- RA 9165 Sec. 3(c) "75" against "34": base kept, because Sec. 75 is in Article VIII and Sec. 34 is not; a third independent copy would settle it.
- RA 9165 Sec. 98 "Act No. 3814": left as the law prints it.
- RA 9262 Sec. 6 "prison mayor", RA 10175 Sec. 20 "prision correctional", RA 9262 "5(I)": left; one or more copies print them.
- BP 22 Sec. 2 "five": no third copy; Chan Robles could not be fetched (ten URLs gave its home page).
- PD 603 Art. 192 (RA 9165 Sec. 66): no saved copy says it is repealed; RA 9344 Sec. 71 repeals by inconsistency only, which names no article. Other laws named by number are listed in `spl-refs-other-laws-unresolved`; none is an instrument here.
- PD 1612 Sec. 6 "object or anything" (E-Library) against "object of anything" (Lawphil): E-Library reads; left, not a finding.

## Notes for later nodes

- `labor-refs-all-resolve` still says no other instrument cites an Article of the Labor Code by number. RA 9165 Sec. 36 does (Art. 282, in the pre-2015 numbering that this repo uses; it is Art. 297 in the new numbering). I did not edit that finding, which is outside this node's paths. `tests/test_refs_check.py` now allows exactly that one citation.
- Files outside the brief's list: none edited. `tools/parse_spl.py` was run, not edited. `Audit.lean`, `PhLaw.lean`, `README.md` and `FINDINGS.md` were regenerated by their tools.
