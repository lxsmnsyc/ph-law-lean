# civil-typos outcome

## Built

- `PhLaw/Findings/CivilTypos.lean` (namespace `PhLaw.Findings.CivilTypos`) and `data/findings/civil-typos.json`: 7 findings, all proof `read`, each quoting the article on 1950-08-30 or 1980-12-23 and on 2018-08-17 or 1980-12-24 with a dated `cite`. Six are `typo`, one is `history`.
- A third copy: the Supreme Court E-Library page of RA 386 (https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/2/53360), saved with `tools/survey.py civil fetch` as `data/civil/sources/sc-elibrary-ra386.html` (and its `SHA256SUMS` line). `curl` fetches it. It prints the Code with the source notes and, for Art. 1146, the PD 1755 paragraph without a note.
- One correction in `data/civil/corrections.json`: Art. 1810 item (3) gets its final period. Run: `parse_civil.py`, `replay.py civil`, `gen_lean.py civil`. Only `versions/*.json` and `PhLaw/Civil/Book4/Title09.lean` changed.
- Regenerated: `PhLaw.lean`, `Audit.lean`, `README.md`, `FINDINGS.md`.

## Fate of each lead

The three copies are Lawphil (L, our base page), The Corpus Juris (C) and the Supreme Court E-Library (E).

| lead | fate | reason |
| --- | --- | --- |
| Art. 534 "On who" | finding `civil-typo-art534-on-who` | L and C print "On who", E prints "One who". One copy confirms the word, so no correction. |
| Art. 534 "date of death" vs "the death" | rejected | L and E print "date of death". C alone differs. |
| Art. 574 "return the same quantity" | rejected | L and E agree. C alone adds "at". |
| Art. 717 "article or fraud" | finding `civil-typo-art717-article-or-fraud` | L and E print "article or fraud", C "article of fraud". No copy prints "artifice", so the true word is not confirmed. |
| Art. 831 "later"/"latter" | rejected | L and E print "later wills", C alone "latter". "Later" reads right. |
| Art. 1008 | rejected | L and E print "for brothers and sisters". C alone adds "the". |
| Art. 1460 "physical segregated" | finding `civil-typo-art1460-physical-segregated` | L and C print "physical", E "physically". One copy confirms, so no correction. C also has "all other", its own slip. |
| Art. 1783 "a specific undertaking" | rejected | L and E print "a". C alone drops it. |
| Art. 1998 "made by travellers" | rejected | L and E agree. C alone adds "the". |
| Art. 1841 "as provided article 1840" | finding `civil-typo-art1841-as-provided-article` | L and C print it, E prints "as provided by". One copy confirms, so no correction. |
| Art. 1865 "amended certified" | finding `civil-typo-art1865-amended-certified` | L and C print "certified", E "certificate". One copy confirms, so no correction. E also drops "the" in "the order of the court"; that is E's own variant and is not recorded. |
| Art. 1810(3) final period | corrected | C and E both print "management." The correction cites C as `source`, as the schema holds one source; the note names E. |
| Art. 1146 item (1) "Upon injury" | finding `civil-typo-art1146-upon-injury` | The Lawphil page of PD 1755 prints "Upon injury". C and E, which print the amended article, keep "Upon an injury". No second copy of the decree is fetchable, so our text keeps the decree page's words. |
| Art. 1146 final period of item (2) | unsettled, in the finding above | C and E print only the amended form (semicolon). No copy of the code as enacted was found. The inferred period stays in `corrections.json`. |
| 1950 effective date | finding `civil-effective-date-1950` (history) | States what Art. 2 says and the dates its wording allows. No case law and no unverified date is in it. |

## Deviations and gotchas

- E-Library 2261 of 2270 articles split cleanly in my scan, which ignored punctuation and source notes; the checks above were on the leads only. A full E-versus-L comparison was not done, so other L-only slips may remain.
- Scribd copies are fetchable by `curl` with the default agent, but the page differs by agent (the tool's `Mozilla/5.0` got a page without the text) and the upload has no known source. It matches C on every point where C differs from L, so it adds no independent vote. Not saved.
- WIPO Lex and FAOLEX print the Lawphil text, so they are not third copies.
- `tests/test_civil_survey.py::test_sums_file_matches_pages` lists the saved pages that are not laws (`extra`). It needs `sc-elibrary-ra386.html` in that set; that test file is not owned by this node (see the log for what was done).
- The orchestrator's schema holds one `source` string per correction.
