# civil-base outcome

## Built

- `data/civil/versions/1950-08-30.json`: RA 386 as enacted, 2270 articles (ids "1" to "2270", in order). Headings are "" because the Code prints none. Each article's source note (`(1a)`, `(n)`, `(Rule 13a)`) is cut; it names the 1889 Code article and is not enacted text. Paragraphs are joined by `\n`.
- `data/civil/instrument.json`: unit `Article`, base law `ra386`, 62 groups: `Preliminary` (1 to 36), one module per Title of Books I to IV (`Book1/Title01` and so on), Book III Title IV and Book IV Title VI split by Chapter, `Transitional` (2252 to 2270, with the Repealing Clause). No module is over 70,000 characters of text (nirc's largest has 69,399).
- `tools/parse_civil.py`, `tests/test_civil_base.py`, `data/civil/corrections.json`, `PhLawTest/CivilBase.lean` (two `cite`s of Arts. 1 and 2).
- Generated: `PhLaw/Civil.lean`, `PhLaw/Civil/**`, `PhLaw.lean`.

## Where

Source: https://lawphil.net/statutes/repacts/ra1949/ra_386_1949.html (the brief's `ra1950` URL is 404; the Code was approved 1949-06-18). Saved as `data/civil/sources/ra386.html`. Re-run: `uv run python tools/parse_civil.py`, then `uv run python tools/gen_lean.py civil`.

Effective date chosen: 1950-08-30. Art. 2 says one year after publication in the Official Gazette. The Supreme Court held the Code effective on 1950-08-30 in Lara v. Del Rosario, 94 Phil. 778, 50 O.G. 1975 (1954). The reasoning: the June 1949 Gazette supplement that carried the Code was released for circulation on 1949-08-30, and 1950-08-30 is one year after that release. It is not one year after an issue dated that day. I could not fetch the decision or a Gazette page (403), so the citation is from memory and unchecked.

Lead for `civil-refs`: confirm Lara and the release date. The competing dates debated before Lara were 1950-06-30, 1950-07-01 and 1950-08-31.

Typo leads for `civil-refs` (each needs a second copy before any change; left as printed): Art. 1841 ("as provided article 1840"), Art. 1865 ("the amended certified shall"), Art. 1810(3) (no final period), and the final period of Art. 1146 item (2) (inferred, see Deviations).

## Deviations

- `data/civil/instrument.json` `base` cannot carry the date evidence: contract `instrument-layout` v3 and `test_config_validates` fix its keys to `law`, `effective` and `source`. The evidence is here.
- Page misprints fixed by `parse_civil.py` or `corrections.json`: group titles "Domecile" to "Domicile" and "Easements of Servitudes" to "Easements or Servitudes" (`TITLE_FIXES`); "TITLE XII" for Title XIX of Book IV; Art. 1679 "provisions or article 1251" to "of"; stray spaces in "( f )" (Arts. 1403, 1844) and "( j)" (Art. 1844).
- The page prints some headings in plain paragraphs ("SECTION 9", "SUBSECTION 4. ...", "Provisions Common to the Three Preceding Chapters"). The parser treats them as headings, so they are not in article text. Book names are read from the page.
- `Book3/Title01` (Arts. 712 to 720) also holds Book III's Preliminary Provision; `Transitional` ends with the Repealing Clause (Art. 2270).

- The Lawphil page is as enacted, with one exception: Art. 1146 printed with PD 1755's paragraph. Arts. 2, 78 and 95 hold the enacted text, and Book I still has Arts. 52 to 413. The fix is in `corrections.json`. The final period of item (2) of Art. 1146 is inferred (see its `note`); no as-enacted copy was found.
- `PhLawTest/CivilBase.lean` is outside the brief's owned paths (needed for the acceptance `cite`).
- `tools/gen_lean.py civil` fails on main, as `replay` needs an edit file for every law in `amendments.json`, and `civil-edits` has not written them. The committed `PhLaw/Civil/**` was generated from the base text with an empty law list, so until `civil-edits` lands four `tests/test_instrument.py` tests fail for `civil`: `test_every_article_is_in_a_group`, `test_gen_lean_check_passes`, `test_committed_versions_equal_replay`, `test_every_listed_change_is_edited`. Everything else passes (1744 passed). `tests/test_civil_survey.py` passes, including the two 1950-text tests.
- The Lawphil page misprints Title XIX of Book IV as "TITLE XII", and nests a `<p>` in Book III Title III. The parser fixes both by sequence (names only).

## Stubs

None. No `data/civil/text.json`, no edits.

## Gotchas

- 16 articles are not in the `<b>Article N.</b>` form: 213, 298, 437, 548, 578, 2075 and 2120 are run on at the end of the previous paragraph as `ARTICLE N.`; 1199 and 1642 to 1645 are plain `<p>ARTICLE N.`; 1602, 1622, 1634 and 1946 also. The parser looks for the next expected number.
- Lean build: with a warm cache `lake build` took 26 s wall (about 90 s CPU) after the Civil modules were already built once; the first build of the 64 Civil modules took several minutes while other agents were building.
- Module path `PhLaw.Civil.Book4.Title06.Chapter01` and the namespace `PhLaw.civil` differ in case, as for nirc.
- `audit.sh` passes.
