# Log: edits-post1986

## Method

- `tools/extract_post1986.py` reads the saved pages in `data/rpc/sources/laws/`, strips the Lawphil markers, and writes `data/rpc/edits/post/<law id>.json`. `uv run python tools/extract_post1986.py` rewrites all 22 files.
- Text is copied from the Lawphil page of each law. The E-Library page (`elib-<id>.html`) was compared word by word for the 15 laws that have one.
- Rule for corrections: where Lawphil differs from E-Library and the text in force just before the law supports the E-Library word, the E-Library word is taken as a correction with `source: elib-<law>`. Obvious single-character errors of the Lawphil page are fixed without a source. A Lawphil reading stays when no other text supports a change, and when both pages print the same odd word.
- The arbiter is the text in force just before the law: the 1930 text plus the edits in `data/rpc/edits/pre/` and the earlier `post/` files, replayed in order from `amendments.json`. A scripted word-by-word diff of every edit against its E-Library page (all 97 articles of RA 10951, and every other law with an E-Library page) found each difference. Each was judged by the rule; the hits kept as Lawphil are listed below.
- Checks run: the article ids and actions of every file equal the entry in `data/rpc/amendments.json`; every `from` occurs once in the page; a dictionary scan of all new words; for RA 10951, each peso amount in words equals its numeral (199 amounts, no mismatch).

## Restores (EO 187, EO 191)

Each restore is a `replace` with the heading and full text of the article as it stood before the amendatory decrees. The headings are always written, because the decrees changed some.

| Article | Restored to | Taken from |
| --- | --- | --- |
| 125 (EO 191) | RA 1083 (1954) | `data/rpc/edits/pre/ra1083.json` |
| 142 | CA 202 (1936) | `pre/ca202.json`; heading from the 1930 text |
| 143, 144 | CA 264 (1938) | `pre/ca264.json`. Art. 143 heading: "Acts tending to prevent the meeting of the Assembly and similar bodies." |
| 146 | RA 12 (1946) | `pre/ra12.json` |
| 177 | RA 379 (1949) | `pre/ra379.json`, heading "Usurpation of authority or official functions." |
| 135, 136, 137, 138, 140, 141, 147, 178, 179 | 1930 text | `data/rpc/versions/1932-01-01.json` text and heading. No listed law changes them before PD 38, PD 942 and PD 1834. |

The script reads the pre-1986 edit files, so the restored text is the same as the `edits-pre1986` text.

## Partial changes

- RA 11648 Sec. 1 changes Art. 266-A (1) and (1)(d), adds a paragraph and elides the rest with "x x x". The file holds the RA 8353 text of 266-A with these changes:
  - Line 1) reads "By a person who shall have carnal knowledge of another person".
  - Item d) is the new d), "under sixteen (16) years of age" with the two provisos.
  - The paragraph "As used in this Act, non-abusive shall mean ..." follows d), where the law's quote puts it. Item 2) of RA 8353 comes after it. Whether the law means this order is not stated. Nothing else changes.
  - The heading is the one RA 11648 prints, "Rape; When and How Committed."
- RA 11926 Sec. 1 changes the first line and item 1 of Art. 155 and elides the rest. The base is the RA 10951 text of Art. 155, not the 1930 text. Words changed: "(₱40,000)" is printed "(P40,000)", and item 1 drops "firearm," ("any rocket, firecracker, or other explosives"). Items 2 to 4 are the RA 10951 text.
- RA 10159 Art. 39: the page ends the quote with a note, "(As amended by Republic Act No. 5465 ...)". Removed through a correction.

## Dropped marks

- Lawphil marker strings such as `1aшphi1` and `ℒαwρhi৷` are removed on load. They are not recorded as corrections.
- RA 6968 Art. 134 has an opening quote inside the line (`– "he crime`). The correction fixes both the missing "T" and the closing quote.
- RA 10951 Art. 242: the page splits the sentence in two paragraphs ("before the question of" / "jurisdiction is decided"). The correction joins them.
- RA 10951 Art. 268: the page runs two paragraphs together (`therein."The same penalty`). The correction splits them.
- RA 10951 Art. 266 ends with a stray `’`. Removed through a correction.

## RA 10951 corrections from the E-Library copy

The Lawphil page drops words and misprints others. The Supreme Court E-Library copy (`elib-ra10951.html`, `https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/2/78880`) fills them. Each such correction carries `"source": "elib-ra10951"`; the Art. 288 heading one also `"field": "heading"`.

- First pass (gaps): Arts. 129, 147, 149, 153, 170, 171, 236, 311 and the Art. 288 heading. Art. 236 reads "public office or employment" (the text in force and the 1930 text), not E-Library's "public officer"; that fix has no `source`. Art. 170 reads "prision correccional in its maximum period and a fine not exceeding One million two hundred thousand pesos (P1,200,000)", not the text a guess from the 1930 pattern would give.
- Rule pass (E-Library word, text in force before RA 10951 agrees): Art. 9 "for the commission"; Art. 26 "pesos"; Art. 114 "acts of treason"; Art. 140 "a sedition", "a fine"; Art. 147 "purpose"; Art. 150 the clause "restrain another from attending as a witness, or who shall induce disobedience" (CA 52, the text in force, has it); Art. 153 "Articles 131 and 132", "arresto menor"; Art. 163 "makes"; Art. 166 "obligations", "document", item 3 "prision mayor"; Art. 176 "sections"; Art. 180 "suffer"; Art. 181 "to prisión correccional"; Art. 187 "less by more than three"; Art. 201 "public order"; Art. 221 "such delivery"; Art. 229 "pesos (₱100,000)"; Art. 231 "issued"; Art. 235 "damage caused"; Art. 237 "of prisión"; Art. 266 "from one (1) to nine (9) days"; Art. 290 "persons"; Art. 299 "forced open"; Art. 315 "(a) By altering".
- Beyond the list the coordinator named, the full diff added seven: Art. 26 "pesos", Art. 153 "Articles", Art. 166 "obligations" and "document", Art. 229, Art. 266 "days", Art. 315 "By".
- Other laws: EO 62 "damage caused" and EO 272 "the cause" (E-Library; I had wrongly claimed both pages print the typo), RA 10159 "correccional" twice (E-Library and the 1930 text), RA 8353 Art. 266-B heading "Penalties.".

## Hits kept as Lawphil, with the reason

The E-Library copy is itself OCR text with many errors. These differences stay as Lawphil prints them.

- E-Library typo or OCR garbage, no support elsewhere: RA 10951 Arts. 114 "over act", 136, 148 "correcccional", 149 "prsion" and "of their agents", 153 "iterruption", 166, 201 "owners/ operators", 209 "attorney-at4aw", 213, 218, 221 "ease", 244, 268 "nest", 281, 287, 302 "root", 309, 315 "eases", 347 "pub he"; EO 62 "handling or a prisoner".
- E-Library only, the text in force does not agree: Art. 9 "the abovementioned"; Art. 148 "Any person or person" and "lays hand"; Art. 278 "twelve (12) years" (in force: "twelve years of age"); Art. 299 "pick locks"; Art. 315 "herein below"; EO 62 "correctional"; EO 272 "such persons"; EO 214 omits "the" in "with the full time" and "with" in "with four-fifths"; RA 8353 Art. 266-B "shall be reclusion perpetua to death" (Lawphil "shall become"), "afflicted with human"; RA 11648 "another person sixteen (16)".
- Art. 26 "if it be less": E-Library omits "it". The 1930 text has it.
- Art. 315 item "3.": E-Library lacks the "3." numeral. Kept.
- Where both pages print the same odd word, the file keeps it: RA 7890 "religions act", RA 10592 Art. 29 "lestierro", EO 214 "or any crime", RA 10159 "fight felony", RA 11594 "That is the person", RA 6968 "D′ÉTAT".
- RA 8353 Art. 266-C: E-Library "or the party shall not be" is wrong (Lawphil "penalty" is right).

## Other judgment calls

- RA 6968 Art. 134-A: the page prints "Art. 134-A. Coup D′ÉTAT. – How committed. –". The heading is "Coup D′ÉTAT. – How committed."
- RA 7659 Art. 27: the page's text starts with the reclusion perpetua duration and drops the 1930 paragraph about pardon after thirty years. The file keeps the page. `replay` should compare.
- RA 7659 Art. 114: the closing quote is misplaced after the first paragraph on the page. All three paragraphs are kept.
- RA 7659 Art. 62 and Art. 47 have no opening quote on the page. They are read to the next "Section".
- RA 11362: the page numbers the article "88a". The file uses id `88-a`, after `88`.
- RA 8353 Art. 335 is a `repeal`, from the official text. See `amendments-survey` outcome.
- EO 214 and EO 272 have no heading separator on the page. Headings are set by hand in the script.
