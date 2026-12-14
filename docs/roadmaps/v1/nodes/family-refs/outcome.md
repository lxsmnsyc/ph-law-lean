# family-refs outcome

## Built

- `PhLaw/Findings/FamilyRefs.lean`: dated `cite`s and seven theorems. It imports the Family Code, the Civil Code, the Civil Code legitime model and `PhLaw.Findings.CivilRefs` (for `hasTextAt`, `lawOf`).
- `data/findings/family-refs.json`: 13 findings. Each quote was checked against the version files by script.
- Regenerated `PhLaw.lean`, `FINDINGS.md` and `README.md`. No change to `data/family/corrections.json` or any source page.

| id | category | proof |
| --- | --- | --- |
| family-art249-repealed-ref | fossil | lean |
| family-art254-civil-titles | history | lean |
| family-civil-title7-not-named | history | read |
| family-art176-vs-civil-895 | contradiction | lean |
| family-art176-civil-sentence-dropped | history | read |
| family-art176-vs-civil-368 | contradiction | read |
| family-majority-twenty-one-survivors | contradiction | read |
| family-art26-spouse-singular | typo | read |
| family-art73-printed-conjunction | typo | read |
| family-art103-vs-art130 | contradiction | read |
| family-adoption-vs-ra8552 | contradiction | read |
| family-art58-ra9262-sec19 | history | read |
| family-civil-references-stand | reference | lean |

Lean theorems: Art. 249 names a repealed article, and the version counts; Art. 254's eight Titles equal the Civil Code articles with no text over Arts. 1 to 413, with the repealing law of each (EO 209 for 254, PD 603 for Arts. 334 to 348); the repo's Civil Code model gives 1/10, not 1/8, to a non-natural illegitimate child; Arts. 183 to 193 were never edited; the Civil Code articles named by number have text.

## Leads

- Fossils: one found. Art. 249 names Art. 235, repealed by RA 6809. A scan of the text found no other reference to a repealed Family Code article, and Arts. 41 and 236 are the only articles that name a numbered Civil Code article; both targets have text. The reference finding records that.
- Art. 254 against the Civil Code: finding. The eight Titles match the Civil Code's gaps exactly. PD 603's twelve articles are not checked (no PD 603 text in the repo). The Titles Art. 254 leaves out (VII, X, XII to XIV) still print: one finding on the family home (Title VII against Arts. 152 to 162), and one on surnames. Funerals, absence and care of children were not compared with the Family Code; no matching provision was found by search.
- Art. 176 against Arts. 895 and 287: finding, Lean, from both texts. The legitime model is unchanged. A second finding records that RA 9255 dropped the 1988 sentence that kept the other Civil Code succession rules.
- Age of majority: finding. Arts. 11, 14, 15, 45, 47, 216 and 236 still say twenty-one. RA 6809 changed only Arts. 234 to 237.
- Implied repeals: adoption (Arts. 183 to 193 against RA 8552 and RA 11642) is a finding; RA 9262 Sec. 19 against Art. 58 is a finding. Rejected: RA 7610 (no Family Code article named; Art. 233's wording on corporal punishment has no matching rule on the saved RA 7610 page, which has only a general repealing clause); RA 10165 (names Art. 233, makes the Code suppletory, no change); RA 11596 (cites Arts. 35, 39, 50 to 54, keeps the Code's rules); RA 9262's use of Art. 73 (a definition; the Article is as the law cites it). Also not a finding: a general claim that the Code's articles on legitimation or surnames were overtaken by RA 9255 and RA 9858 beyond the edits already in the history.
- Art. 26: settled. Both E-Library pages (EO 227 and EO 209) print "the Filipino spouse"; only the Lawphil EO 227 page prints "spouses", and that page misprints elsewhere. The base is right, so no correction. A finding says so.
- Leads from the earlier outcomes: Art. 73 punctuation is a finding (the base keeps ";" as the E-Library prints). Art. 103 "one year" against Art. 130 "six months" is a finding; the base keeps the E-Library text because the only other copy (Lawphil) is one copy against one and is the garbled page. The family-base spelling leads (counselor, canceled, Ante-nuptial, extra-judicial), "issuance", and Art. 8's missing "of" were not made findings: both copies print them alike or the difference is spelling only. Arts. 14 and 15 are in the majority finding.

## Deviations

- None in paths. `FINDINGS.md` and `README.md` changed by `tools/readme.py`.

## Gotchas

- Both Codes are in the repo under `PhLaw.civil` and `PhLaw.family`; cite them as `civil.artN` and `family.artN` with `open PhLaw`.
- The Art. 254 theorem reuses `PhLaw.Findings.CivilRefs` helpers, so building `FamilyRefs` needs that 67 kB module built.
- The Title boundaries (Arts. 52 to 215 and so on) come from `data/civil/instrument.json`, not from Lean. The statement says so.
- RA 8552, RA 9262 and RA 11642 words in the statements come from the saved Lawphil pages and are not checked by a `cite`. Lawphil's RA 11642 page misprints "not" as "bot" in Sec. 47.
