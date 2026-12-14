# labor-refs outcome

## Built

- `labor` is in `tools/gen_refs.py` (`INSTRUMENTS`) and `tools/gen_numbering.py` (`VERSIONED`). Generated: `PhLaw/Refs/Labor.lean`, `data/refs/labor.json`, `PhLaw/Numbering/Labor.lean`, and the roots `PhLaw/Refs.lean`, `PhLaw/Numbering.lean`.
- `PhLaw/Findings/LaborRefs.lean` and `data/findings/labor-refs.json`: 16 findings.
- Tests: `tests/test_refs_check.py` (labor counts, wrong-subject links, no cross reference, the reader names the Labor Code, findings quote the text) and `tests/test_numbering.py` (holes equal what Lean proves, lower-case ids, a mutation test on the labor key list).
- Saved page `data/labor/sources/ra9492.html` (sha256 in `SHA256SUMS`).

## Reference counts (labor, text of 2019-10-01)

- 32 mentions, 31 (source, target) pairs, from 22 articles to 24 articles: all 31 resolve (kernel proof). 0 fail, so no failing reference needs a finding.
- 4 other-law mentions (PD 1177 Sec. 40 in Art. 15, Revised Administrative Code Sec. 699 in Art. 173, RA 1161 Sec. 12-B in Art. 287, "Sections 5 and 6 of Republic Act" in Art. 300). 33 relative phrases, 1 division, 0 numbers in words.
- Resolving but wrong subject or paragraph, each linked to a finding: Art. 295 to 16, Art. 246 to itself, Art. 237 to 284, Art. 41 to 289 and 290, Art. 248 to 242(o), Arts. 287 and 287-A to 302 (the last two and Art. 237 also in `labor-renumber`).
- No other instrument cites an article of the Labor Code, so `Cross.lean` has no labor group.

## Numbering exceptions (`PhLaw.numbering.labor.exceptions`)

1. 72 ids have a lower-case suffix; all are repealed on 2019-10-01.
2. `208-a` and `208-A` read as one key; one repeat of key 208-A is allowed. They are never live together.
3. 25 versions from 1974-11-01 to 1989-06-01 have holes (an id whose number before has no article yet: 13 on the first date, 3 from 1975-12-16, 1 (id 123) on 1989-03-21 and 1989-06-01). Each proves the exact list. The 16 versions from 1989-06-30 prove the rule.

## Leads and results

- EO 111 Sec. 5 numbers: finding `labor-refs-eo111-sec5-numbers` (Sec. 5 and Sec. 7 both name Art. 258).
- PD 1391: `labor-refs-pd1391-not-applied`.
- BP 130 repeal of Art. 266: `labor-refs-bp130-art266-repeal` (open, not decided).
- Art. 94(c) holidays: `labor-refs-art94-holiday-list` (RA 9492 fetched). The 93/94 conflict is left to `labor-pay`.
- "Ministry" and "Minister": `labor-refs-ministry-still-in-text`.
- Lawphil differences: Art. 167 gave `labor-refs-art167dd-overlap`; Art. 247 gave `labor-refs-art247-doubled-clause`; Arts. 110 and 262-B rejected (Lawphil's copy editing; ours equals RA 6715's pages). Rest of Art. 167 (for example (y) "preceding" against "following") and Art. 253 "exists"/"or" against "is"/"nor" are left to `labor-typos`.
- Legacy lower-case ids (124-a, 237-a, 259-a): `labor-refs-lower-case-ids-repealed`.
- EO 247 and EO 797: `labor-refs-abolished-bodies-in-force`.
- Art. 237 "Article 284": `labor-refs-art237-names-art284-source` gives the source (the 1974 number).
- Rejected: Lawphil Art. 125 "Freedom to bargain" (our Art. 125 is the same text, no reference or conflict); RA 6727 and later wage rates against Art. 99 (the text names the Boards, no rate, so nothing is out of date); small-establishment threshold (labor-pay).
- Not leads, found here: `labor-refs-art295-names-art16`, `labor-refs-art246-names-itself`, `labor-refs-art41-names-289-290`, `labor-refs-art248-names-art242-o`.

## Findings

- `labor-refs-all-resolve`: the 31 references resolve; what the reader does not cover.
- `labor-refs-numbering`: numbering proved on all 41 versions, with exceptions.
- `labor-refs-art295-names-art16`: Art. 295 says Art. 16, the Board is Art. 17 (right in 1974).
- `labor-refs-art246-names-itself`: Art. 246 cites Art. 246 (other copies: 264).
- `labor-refs-art237-names-art284-source`: 284 was the 1974 number of repealed 237-a.
- `labor-refs-eo111-sec5-numbers`: Sec. 5 and Sec. 7 both name Art. 258; the data reads by subject.
- `labor-refs-pd1391-not-applied`: Art. 213 reads seven members from 1978-05-29 to 1986-10-12.
- `labor-refs-bp130-art266-repeal`: no article for BP 130 to repeal at that number.
- `labor-refs-lower-case-ids-repealed`: 72 ids, none live.
- `labor-refs-ministry-still-in-text`: Ministry in 8 articles, Minister in 9.
- `labor-refs-abolished-bodies-in-force`: BES, OEDB, NSB still in Arts. 15, 17, 20 after EO 797.
- `labor-refs-art94-holiday-list`: Art. 94(c) list against RA 9492.
- `labor-refs-art167dd-overlap`: "prior to January 1979" and "in or after January 1975" overlap.
- `labor-refs-art247-doubled-clause`: a clause printed twice (BP 70's Lawphil page).
- `labor-refs-art41-names-289-290`: penalty sentence names liability and prescription articles.
- `labor-refs-art248-names-art242-o`: Art. 242 has no paragraph (o); it is Art. 241(o).

## Cost (`/usr/bin/time -l lake env lean <file>`, warm, one process)

| Module | RSS | user CPU |
| --- | ---: | ---: |
| PhLaw/Numbering/Labor.lean | 831 MB | 6.0 s |
| PhLaw/Refs/Labor.lean | 711 MB | 0.47 s |
| PhLaw/Findings/LaborRefs.lean | 968 MB | 1.9 s |

## Checks

See the end of this file.

## Gotchas

- The reader checks that a target has text, not its subject or paragraph; a resolving reference can still be wrong.
- Kernel scans of all article texts are costly (8 s, 1.9 GB for one word); use `cite`s.
- Ids of 1974 are labels, so early versions have holes; this is history, not a data defect. `208-a` against `208-A` is the only key collision.
- Lean names of letter ids: `art237a` (legacy) and `art253A` (real).
- `tests/test_numbering.py` skips the generic rule test for labor (`gn.REPEATS`) and has its own.
- Quotes in findings use the data's own words, including misprints ("the first of May the twelfth of June").

## Files edited outside the brief's paths

`tests/test_labor_survey.py` (`BASE_COPIES` lists `ra9492.html`). Shared paths touched: `tools/gen_refs.py`, `tools/gen_numbering.py`, `tests/test_refs_check.py`, `tests/test_numbering.py`, `PhLaw.lean`, `README.md`, `FINDINGS.md`, `Audit.lean`, `data/labor/sources/SHA256SUMS`.
