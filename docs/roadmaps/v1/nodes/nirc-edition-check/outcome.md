# Outcome: nirc-edition-check

## Built

- Edition saved in `data/nirc/sources/consolidated/` with `SHA256SUMS`: `aac-nirc-2026.pdf` (4.5 MB, 256 pages) and `aac-nirc-2026.txt` (its text layer, made with `tools/pdftxt.swift`).
  - Source: "National Internal Revenue Code of 1997, as amended ... Consolidated and annotated edition, August 2026", Alcala Abellar Chan & Co., CPAs, Tacloban City. Free PDF at https://www.aaccocpas.com/National-Internal-Revenue-Code-of-1997-AAC-Edition.pdf (page: https://www.aaccocpas.com/insights/tax-code). One download, no login, no payment.
  - It says it is current to 1 August 2026, unofficial, "for guidance only". It lists RA 10963, 11534, 11590 (since repealed), 11635, 11976, 12001, 12023, 12066, 12079, 12214, 12235, 12253, 12312, 12316 and others in its References. Body: Secs. 1 to 313 (339 sections, 5 of them repealed headings), a footnote at each change, repealed text kept struck through (the text layer does not show the strike).
  - It is a private firm's work. It is a second reading of the Code, not a second copy of a law (see Gotchas).
- `tools/compare_nirc.py` now compares the version in force on 2026-08-01 (our latest, 2026-04-09) with this edition, for every section, with the causes `law`, `edition`, `merge`, `extract`, `unknown`. The 2022 FAOLEX comparison is replaced (its PDF and text are removed; they stay in git history at the parent commit).
  - New parser: drops the page head and foot, footnotes (numbered 1 to 443 through the book, read in order), footnote marks glued to words, editorial notes and Title and Chapter headings. `.00` cents are ignored on both sides.
  - New check: a section whose run of ours is printed in none of the saved law pages (`unsupported_hunks`) is never `law` or `edition` by the rule; it needs a decision in `causes.json`.
- `data/nirc/compare.json`: 335 sections of ours, 339 of the edition, 194 differ.
- `data/nirc/sources/consolidated/causes.json`: 16 hand decisions (13 `merge`, 3 `edition`), notes rewritten against the new hunks.
- `tests/test_nirc_compare.py`: header (edition after 2025-01-01, unofficial flag), parser (339 sections, marks, furniture), rule and causes, post-2021 laws compared, byte-for-byte rerun.

## Counts per cause

| cause | count | note |
| --- | --- | --- |
| `law` | 99 | rule, as in nirc-replay. 43 of them are sections of laws after 2021 (RA 11976, 12023, 12066, 12214, 12253) |
| `edition` | 82 | rule: every other difference, plus 3 hand decisions (Secs. 22, 125-A, 288: RA 12312) |
| `merge` | 13 | hand decisions: Secs. 25, 27, 28, 32, 34, 58, 86, 106, 108, 109, 141, 144, 265 |
| `extract` | 0 | |
| `unknown` | 0 | |

76 of the 194 differing sections are changed by a law after 2021 (43 `law`, 24 `edition`, 9 `merge`). Before this node none of them was checked.

## What the comparison found

No data fix was made. Rule R1 of `nirc-typos` needs a second copy of the law that prints the corrected form, and this edition is a compilation, not a copy of a law. So every slip below stays in the data and is listed here.

### RA 12312 (decided by the orchestrator, not a gap)

The edition marks RA 11590 text "spent" after RA 12312 (Anti-POGO Act of 2025, which repeals RA 11590 in its entirety, with no revival clause) in Secs. 22, 25, 27, 28, 106, 108, 125-A and 288. RA 12312 stays out of `amendments.json`: the amendment-list contract has no repeal of an amending law without an express revival, so RA 11590 text stays in our history and `nirc-refs` reports it as a fossil. Each of those sections has a hand decision in `causes.json` that names this reason (field `reason: "ra12312-spent"` where the rule alone would differ). Sec. 125-A, which the edition prints as repealed, is `edition`: the edition departs from the text as enacted. Secs. 22 and 288 are `edition` for the same reason, though they also hold one-word slips.

A section that the edition prints as repealed while ours has text must have such a decision (the tool stops otherwise; test `test_edition_repealed_section_with_text_needs_a_decision`).

### RA 12001 (for `nirc-post2021`)

The edition lists RA 12001 (Real Property Valuation and Assessment Reform Act, 2024) as amending Secs. 6(E) (repealed; the edition keeps the text for reference, so no hunk shows), 24, 27 and 116(B). The pipeline has no RA 12001; a new node `nirc-post2021` handles it. Not added here.

### Web slips of the saved pages that the edition spells right (R1 leads)

The 43 `law` sections of post-2021 laws hold one-letter and one-word slips that the saved Lawphil pages print and the edition does not. nirc-typos fixed the slips it had leads for; these are new. Each needs a scan of the law before a fix. Examples (ours, edition):

- Sec. 28 (RA 11534, in (A)(2)): "Ju.ne 303" for "June 30" (the page prints it; the E-Library copy is not saved).
- Sec. 311 (RA 12066): "December 31, 2024" twice, in (C) and (D), where the edition prints 2034 as in (B); "Title VI" for "Title IV".
- Sec. 34: "foe", "ration", "not operating loss" for "net", "philantrophic", "even" for "event"; Sec. 38 and 127 "govenrment"; Sec. 42 "ration"; Sec. 51 "forgoing", "fine" for "file", "properly" for "property".
- Sec. 105 "gusets"; Secs. 108-A and 108-B "shal", "rsident", "inidrectly"; Sec. 128 "slaes", "arnings", "eletronically", "tha", "accordane", "cirucmstances"; Sec. 110 "propertied", "preceeding".
- Sec. 236 "selles", "echange"; Sec. 288 "alloted", "crative"; Secs. 294 to 297 and 300 "erd", "edt", "edrt" for "EDR", "wived", "mmes" for "MSMEs".
- Sec. 109 "hushed" for "husked", "intermediaties".
- Sec. 106 "COCCTTP" for "COCCTRP" (the law's own print is not known).

Full list: every `law` entry in `data/nirc/compare.json` for the sections `24 38 42 51 52 56 90 105 108-A 108-B 110 113 114 117 127 128 134 135-A 149 151-A 151-B 176 179 190 199 229 236 237 238 245 248 269 293 294 295 296 296-A 297 297-A 300 301 308 311`, with the hunks and the page that prints our run. The `law` label does not say whether the slip is Lawphil's or the law's own print.

### Where the edition lags (cause `edition`, ours is right)

- Sec. 109 (RA 11976): the edition keeps the RA 10963 and 11467 amounts for the exempt residential lot and dwelling (P1,500,000 and P2,500,000); ours holds RA 11976 (P2,500,000 and P4,200,000, adjusted from 2024). Sec. 109(2), the VAT election, is in square brackets in the edition.
- Sec. 21 table: the edition adds `.00` (ignored now).
- Sections 27, 28, 108 and others: the edition's skeleton handling differs from `nirc-merge` (see the `merge` notes).

### Merge differences (notes in `causes.json`)

Secs. 25, 27, 28, 34, 58, 86, 106, 108, 109, 141, 144 and 265 keep running text of an older law that the edition drops, or the reverse. Sec. 32 is new: RA 12066 and RA 12214 print "(6) x x x; and (7) x x x", and the fill puts that "and" after the last words of (6) ("government officials and employees; and"). Sec. 108 keeps the RA 10963 conditions for moving (B)(1) and (B)(5) from zero rating, which the edition omits. Whether those paragraphs still stand is a legal reading for `nirc-findings`.

## Deviations

- The 2022 comparison is replaced, not kept. The old edition files (`fao-phi210318.pdf`, `.txt`) are removed. The brief allows either.
- The edition is the "AAC Edition", a private firm's compilation, not the BIR's page (its text loads from an API; I did not call it). The brief asks for a consolidated edition newer than 2025 that can be fetched freely; this is one.
- Only `tools/pdftxt.swift:2` (comment) was edited outside the owned paths.
- `extract` is not used. Slips that are "extract-like" (our text holds a transcription slip of the saved page) are labelled `law`, as in nirc-replay, and listed above because the saved page prints the same slip. No `unknown` is left.
- `tools/compare_nirc.py` now needs `aac-nirc-2026.txt`; the PDF is only hashed.

## Label caveat

The per-section `law` label fires when any one run passes the rule, so a section can mix slips of the law with `edition` runs (Sec. 288 mixed, now hand-decided; Sec. 264 borderline). Read the hunks, not the label alone.

## Stubs left

- None.

## Gotchas

- This edition is a compilation. It is a second reading by another hand, not a copy of a law, so it cannot fix a slip by itself under R1. A scan of the law must print the same form.
- The text layer shows no strike-through, so the repealed text that the edition keeps for reference (Sec. 6(E), for example) reads as live text in `aac-nirc-2026.txt`. Those runs are `edition`.
- Footnotes are numbered 1 to 443 in order through the whole book. A mark is removed only when its number is the next one expected (or within 40 of it after a letter or bracket; exactly the next after a space or a year), so a wrong strip cannot slip in silently, and the parser's last mark must be 443 (a test reads this through the section count and the absence of footnote text). A footnote that runs onto the next page leaves its tail in the section text (Sec. 27 (B)); the tail is an `edition` run.
- Ligatures: the text layer of this PDF is clean, except "fi" and "ffi" in a few words (`O9cials`, `Sve`), which `compatible()` handles.
- `lake build` runs before every pytest run (`tests/conftest.py`); a cold worktree takes several minutes.
- `uv run python tools/compare_nirc.py --show` prints each hunk.

## Proposed learnings

- A compiled edition can show where a web copy slips but cannot fix it. Require a scan of the law for the fix | R1 of nirc-typos needs a second copy of the law, and the edition is secondary | `data/*/sources/consolidated` | no
- Compare a hunk only when our side is printed in a saved page; a run printed nowhere is a data lead, not an edition difference | the old rule called every unexplained run `edition` | `tools/compare_nirc.py` | yes (`test_law_rule_decides_every_other_cause`)

## Verification

- `uv run python tools/compare_nirc.py` and `--check`: 194 differences {edition 82, merge 13, law 99, extract 0, unknown 0}.
- `lake build`: Build completed successfully (223 jobs). `uv run pytest -q`: 1662 passed, 0 failed, 6 skipped. `bash tools/audit.sh`: ok, 452 names use only Classical.choice, Quot.sound, propext.
- `uv run pytest -q tests/test_nirc_compare.py`: 12 passed.

## Size

- Estimated M, actual M. The edition has footnote marks, spilled footnotes and kept repealed text, so the parser took most of the time.
- Risk estimated low, measured low. The only data file touched is `data/nirc/compare.json` and `causes.json`; no Lean module changed.
