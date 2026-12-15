# Outcome: lgc-refs

The Local Government Code is in the reference and numbering checks. `data/findings/lgc-refs.json` (7 findings, `PhLaw/Findings/LgcRefs.lean`) and `data/findings/lgc-typos.json` (8 findings, `PhLaw/Findings/LgcTypos.lean`) record what the checks and a word-by-word reading found. Tests: `tests/test_refs_check.py`, `tests/test_numbering.py`, `tests/test_lgc_base.py`, `tests/test_lgc_survey.py`.

## References checked

The reader (`tools/gen_refs.py`) reads today's text (2024-07-05). Output: `data/refs/lgc.json`, proofs `PhLaw/Refs/Lgc.lean` and `PhLaw/Numbering/Lgc.lean`.

| units | with text | mentions | references (joined) | resolve | other-law mentions | relative phrases | numbers in words |
|---|---|---|---|---|---|---|---|
| 536 | 516 | 70 | 68 (41 Sections to 28) | 68 of 68 | 9 | 48 | 0 |

All 68 references are to the Code's own Sections (Sec. 17 is named 20 times, Sec. 16 six times). None names a repealed Section (329, 423 to 439, 212, 219). The Code names no Article or Section of the NIRC, the Constitution or the Revised Penal Code by number, so nothing goes to another instrument. Numbering: ids run 1 to 536 on all 13 dated versions, no exception.

Reader changes (shared `tools/gen_refs.py`): `lgc` added; `Blg.` accepted in a Batas Pambansa number; "of said Act" is an other-law mention; `, a (3) and b (2)` after a number is skipped; a space is allowed before a paragraph letter (`Sections 2 (c) and 26`). Other instruments' reader output changed only in quotes. `tools/gen_numbering.py`: `lgc` added.

## Findings

References (`lgc-refs.json`):

- `lgc-refs-all-resolve` (reference, Lean): the 68 references resolve.
- `lgc-refs-numbering` (history, Lean): numbering of all 13 versions.
- `lgc-refs-sec532-names-sec328` (reference, Lean): Sec. 532(c) names Sec. 328 (Duration of Appropriation) for the barangay's ten percent for the sangguniang kabataan, which is in Sec. 329 (repealed by RA 10742). All three copies print 328, so no correction.
- `lgc-refs-sec532-names-repealed-bp337` (fossil, Lean): Sec. 532(b) and (d) still name BP 337, which Sec. 534(a) repeals; Sec. 534(c) repeals PD 231. Only Secs. 532 and 534 name them.
- `lgc-refs-other-laws-not-read` (reference, Lean): the nine "Section N of <other law>" mentions (Secs. 20, 41, 532, 534) are not read as Sections of the Code; the kernel proves no resolved reference has Secs. 20, 41 or 534 as its source, and Sec. 532 has one, to Sec. 328.
- `lgc-refs-divisions-exist` (reference, Read): the Book, Title and Chapter mentions name divisions that exist (checked against the page outline).
- `lgc-refs-laws-named-by-title` (reference, Read): NIRC, Revised Penal Code, Rules of Court, Civil Code and Constitution are named by title only.

Typos (`lgc-typos.json`):

- `lgc-typo-base-corrected` (Read): the 136 corrections in 76 Sections, in three groups.
- `lgc-typo-sec472-title-two` (Lean): the new correction below.
- `lgc-typo-sec143-figures` (Read): Sec. 143(a) `302.00` / `202.00`, `19,800.00` / `19,000.00`, `6,500,000.00` / `6,000,000.00`.
- `lgc-typo-elibrary-consolidated` (Read): E-Library is the consolidated copy (later laws in nine Sections, extra wording in Secs. 468 to 490: 31 corrections in 13 Sections).
- `lgc-typo-ra9640-sec140` (Lean): four slips.
- `lgc-typo-ra9244-sec70` (Lean): five slips.
- `lgc-typo-ra11683-sec450` (Lean): two slips.
- `lgc-typo-ra11535-slips` (Read): three slips.

## Corrections and their copies

One correction added, in `data/lgc/corrections.json` (now 136 in 76 Sections), source E-Library, copies Lawphil (`ra7160.html`) and Chan Robles (`chanrobles-ra7160-full.html`):

| Sec. | from | to |
|---|---|---|
| 472 | in accordance with Title Two, Book II of this Code | in accordance with Title Two under Book II of this Code |

`tests/test_lgc_base.py` checks that both copies print the corrected words; its counts (136, 76) are updated.

Parser fix (not a word correction): `tools/parse_lgc.py` read three uncentred structure lines of the E-Library page as text (Sec. 270 `CHAPTER 7. - Disposition of Proceeds`, Sec. 328 `Article Two. - Barangay Budgets`, Sec. 438 `CHAPTER 10. - Linggo ng Kabataan`). They are structure lines now; `parse_lgc.py`, `replay.py lgc` and `gen_lean.py lgc` were rerun. The test `test_lgc_text_has_no_structure_line_inside_a_section` guards it.

New saved pages (third copies, allowed in `tests/test_lgc_survey.py`, in `SHA256SUMS`): `chanrobles-ra9640.html`, `chanrobles-ra9244.html`.

## Leads that stay unresolved

- RA 9640 Sec. 140 and RA 9244 Sec. 70 slips: Chan Robles prints the same slips as Lawphil; only E-Library prints the corrected words. One other copy is not two, so no `corrections` in the edit files; the slips stay as printed (findings name the copies).
- RA 11683 Sec. 450 ("of at least territory of at least", "not less than one by the PSA") and RA 11535 (Secs. 463 and 487 slips): Lawphil and E-Library print the same words; every Chan Robles URL tried for these two Acts returned the site's home page (three forms each), so no third copy. Left as printed.
- Sec. 143(a) `302.00` against `202.00`: E-Library and Lawphil differ and Chan Robles prints no amount in that row. Stays as E-Library prints it. The other two figures are settled by agreement of E-Library and Chan Robles and by the step of the neighbouring rows (the base needs no change).
- Sec. 532(c) "Section 328": three copies print it; stays, finding only.
- BP 337, PD 231, RA 6657 and the other laws named by number are not instruments here: not proved. BP 337's Section 103 cannot be quoted.
- Implied amendments left over from `lgc-survey` (RA 12001 Sec. 38, RA 11054) are not reference material and stay as that node left them.

## Checks and cost

`lake build`, `uv run pytest -q`, `bash tools/audit.sh` (1697 names use only the standard axioms), `readme.py --check` and `gen_lean.py lgc --check`: see the final report. Peak RSS per module with `/usr/bin/time -l lake env lean`: `PhLaw/Lgc.lean` 0.76 GB, `PhLaw/Numbering/Lgc.lean` 0.73 GB, `PhLaw/Refs/Lgc.lean` 0.68 GB, `PhLaw/Findings/LgcRefs.lean` 0.67 GB, `PhLaw/Findings/LgcTypos.lean` 0.67 GB. Whole `lake build` 1.36 GB (the whole-process maximum).

## Files outside the brief's paths

None. `tests/test_lgc_base.py`, `tests/test_lgc_survey.py` and `tools/parse_lgc.py` are shared paths; `Audit.lean`, `README.md`, `FINDINGS.md`, `PhLaw.lean` are regenerated.
