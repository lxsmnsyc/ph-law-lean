# og-copy outcome

## Result

No correction. lexifina/philippines-law at 204a42f (`data/lexifina/SOURCE.md`) is not a Gazette copy and not an independent vote. Its README says it prints the Supreme Court E-Library text, typing errors included, and no Gazette text was read for either Code. Compared with our E-Library based Family base, 255 articles equal word for word; the only differences are source notes, Art. 39 (the note sentence), Art. 225 (a stray note), and Art. 172, where lexifina prints the E-Library misprint "roved" that our correction fixes from Lawphil. On the Civil Code lead articles lexifina equals the E-Library page. So every typo lead that rested on one copy still rests on it, and no word has two other copies.

Paths in lexifina: Civil `ra/1950/386/`, Family `eo/1988/209/`. Not in lexifina at that commit: Civil Arts. 1691 and 2141, Family Arts. 150 and 219 (the E-Library misnumbers the Family two).

## Leads

| lead | result |
| --- | --- |
| Civil Art. 1146 item (2) final period | unsettled, stays in `data/civil/corrections.json`. lexifina prints the amended form (semicolon, then the PD 1755 paragraph), the same as the E-Library. No as-enacted copy exists. The finding `civil-typo-art1146-upon-injury` stands as is. |
| Civil Art. 534 "On who" | `civil-typo-art534-on-who` stands. lexifina "One who" is the E-Library text, so still one copy. |
| Civil Art. 717 "article or fraud" | `civil-typo-art717-article-or-fraud` stands. lexifina "article or fraud". |
| Civil Art. 1460 "physical segregated" | `civil-typo-art1460-physical-segregated` stands. lexifina "physically", the E-Library word. |
| Civil Art. 1841 "as provided article 1840" | `civil-typo-art1841-as-provided-article` stands. lexifina "as provided by". |
| Civil Art. 1865 "amended certified" | `civil-typo-art1865-amended-certified` stands. lexifina "certificate". |
| Civil Art. 1810(3) final period | no change. lexifina prints "management.", the E-Library word, which the earlier correction already uses. |
| Family Art. 73 "; and" | no new finding. `family-art73-printed-conjunction` already records it. lexifina and the E-Library print ";". |
| Family Art. 8 missing "of" | new finding `family-typo-art8-office-the`. Lawphil, the E-Library and lexifina all print "in the office the consul-general". No copy prints "of", so no correction. |
| Family Art. 103 "one year" against "six months" | rejected as a correction. lexifina prints "one year" (Art. 130 "six months"), as the E-Library does. Only Lawphil prints "six months": one copy against one, no Gazette. `family-art103-vs-art130` is unchanged and still true, including its caution about the Gazette. |
| Family spelling variants (counselor, canceled, Ante-nuptial, extra-judicial, issuance) | rejected. All three copies print them alike, and they are valid spellings or hyphenations, not typos. A scan of the 1988 base for repeated words and for words not in a dictionary (after stripping inflections) found no other typo. |

## New findings

- `family-typo-art8-office-the` (typo, read): Art. 8 "in the office the consul-general", no "of", printed so by all copies; cites on 1988-08-03 and 2013-06-15.

## Files touched

- New: `PhLaw/Findings/FamilyTypos.lean`, `data/findings/family-typos.json`, `data/civil/sources/lexifina/art-{0534,0717,1146,1460,1810,1841,1865}.md`, `data/family/sources/lexifina/art-{008,073,103,130}.md`.
- Changed: `data/civil/sources/SHA256SUMS`, `data/family/sources/SHA256SUMS`, `PhLaw.lean` (gen_root), `Audit.lean` (audit_axioms), `FINDINGS.md` and `README.md` (readme.py), `tests/test_civil_survey.py` and `tests/test_family_base.py` (the lists of saved pages allow `lexifina/`).
- No correction touched any text, version, edit or Lean data file.

## Cost

`PhLaw.Findings.FamilyTypos`: two `cite`s; `lake build` of it took 5 s wall, peak RSS 660 MB (lake process as reported by `time -l`). No other findings module changed.

## Gotchas

- Brief paths `ra/1949/386` and `eo/1987/209` are wrong at this commit; use `data/paths.json`.
- The GitHub tree API is truncated for this repo (87,670 entries); list a folder by `paths.json` and fetch articles by number.
- lexifina keeps the source notes `(52a)` and prints "Article N." before each text; strip both before comparing.
- To settle Art. 103, Art. 8 or the Civil leads, a real Gazette or printed copy is needed.

## Orchestrator note

Art. 39: the "However" sentence lexifina prints is in our 1988-08-03 and 1989-12-18 versions. RA 8533 removes it from 1998-03-15. lexifina prints the pre-1998 text, so the difference is a version difference, not a gap in our base.
