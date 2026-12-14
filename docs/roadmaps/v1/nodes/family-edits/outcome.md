# family-edits outcome

## Built

- `data/family/edits/<law>.json` for the 5 laws in `amendments.json`: 9 edits, one per listed change and no other (7 `replace`, 2 `repeal`). ra6809: 234, 236 replaced, 235, 237 repealed. ra8533: 39. ra9255: 176. ra9858: 177. ra10572: 73, 111. Replace texts are full text, cut from the saved Lawphil pages.
- `data/family/versions/`: 5 versions after the 1988 base, one per effective date: 1989-12-18, 1998-03-15, 2004-03-19, 2010-02-16, 2013-06-15. The latest has 257 articles, 2 without text (235, 237).
- Regenerated `PhLaw/Family.lean`, `PhLaw/Family/**` (Edits and the Titles with amended articles). `PhLaw.family.replay_ok`, `history_ok` and `listed_ok` compile and are in the axiom audit (`tools/audit_axioms.py`, run by `tools/audit.sh`; Audit.lean unchanged in names).
- `PhLawTest/FamilyEdits.lean`: `cite`s either side of each law's date, repeals of 235 and 237, EO 227's Art. 26 paragraph in the base, and a `#guard_msgs` cite that fails.
- `tests/test_family_edits.py`: edit files, texts against the law pages, one version per date, only listed articles change, the comparison with the E-Library copy, and `lake exe dump family --at <date>` equal to each version file (all six dates, keys sorted).
- README: table row, `family-history` block (rendered by `tools/readme.py`), a limit and the sources.
- Re-run: `uv run python tools/replay.py family`, `uv run python tools/gen_lean.py family`.
- The four `skip_if_edits_pending` tests in `tests/test_instrument.py` now run for `family` and pass. Zero family tests skipped.

## Comparison with a consolidated copy: none available

No consolidated edition was fetched. Chan Robles, the Official Gazette and the Senate library refuse `curl`, and I did not try to get around that. Lawphil's EO 209 page is only partly consolidated (as enacted, except the notes on Arts. 26, 36 and 39). The comparison copy is the E-Library copy of EO 209, which prints EO 227 beside EO 209 in Arts. 26 and 36 and RA 8533's text in Art. 39, and is otherwise as enacted. So the check covers the base text and which articles change. It does not check our amended texts against any later printing. The 5 amending laws were read on their own Lawphil pages and each replaced paragraph is tested to be on its page.

Words only, case and punctuation ignored. 11 articles differ, each listed in `DIFFERENCES`:

- amendment (6): 73 and 111 (RA 10572), 176 (RA 9255), 177 (RA 9858), 234 and 236 (RA 6809). The copy is as enacted.
- repealed (2): 235 and 237 (RA 6809). The copy prints text.
- eo227 (1): Art. 36. EO 227 drops the ten-year paragraph. The copy keeps it beside its note.
- edition (1): Art. 26. EO 227 prints "36, 37 and 38"; the copy has "3637".
- correction (1): Art. 172, "proved" (our fix), copy "roved".

All 257 other articles equal the copy word for word. No missed law and no misprint was found in this pass.

## Choices

- RA 9858 Art. 178: the quoted block prints Art. 178 too, with the Code's own words ("voidable"). No edit.
- RA 10572 Art. 73: the law prints "(1) The objection is proper, and". Used as printed. The 1988 text has "; and" (family-base lead). Also the law prints "accrued" where 1988 has "occurred", and "community property" where 1988 has "separate property". Both follow the law.
- RA 9255 Art. 176: the new text drops the 1988 last sentence on the Civil Code successional rules. Noted in the edit.
- RA 6809 Art. 234: the new text has only the first paragraph, so the other cases of emancipation go. Noted in the edit. Art. 236 keeps "twenty-one" for marriage consent as the law prints.
- `data/family/text.json` is not made: contract `instrument-layout` says a new instrument has no `text.json`. The brief listed it among owned paths. The read-back test compares Lean with the latest version file.

## Leads for family-refs

- Art. 249 cites the repealed Art. 235 (found in family-base). Any mention of "Article 234 and 235" or Art. 237 now points to a repeal or to text that no longer lists the cases.
- Art. 236 still says "twenty-one" for marriage consent while Art. 234 says eighteen. Other mentions of "minor" or "majority" in the Code may need the new age; not checked.
- Arts. 14 and 15 (parental consent and advice by age) sit beside Art. 236's "twenty-one"; not checked against RA 6809.
- Arts. 183 to 193 (adoption) are overtaken by RA 8552 and RA 11642 without being named, so they are not repealed in the replay.
- RA 9262 cites Art. 73 in a definition. RA 11596 cites Arts. 35, 39, 50 to 54 (see the family-base outcome).

## Deviations and gotchas

- `data/family/text.json` not created (above).
- `tests/test_instrument.py` is unchanged in this node. Its skip stopped firing once the five edit files existed.
- `sources/` pages and `SHA256SUMS` unchanged: no page was added.
- `tools/readme.py` has a new `family-history` call. The block says "1 corrections" as the other blocks do for counts of one.
- A `#guard_msgs` cite for "eighteen years" failed at first, because the 1988 Art. 234 already says "at least eighteen years of age". It tests "age of eighteen years" now.
