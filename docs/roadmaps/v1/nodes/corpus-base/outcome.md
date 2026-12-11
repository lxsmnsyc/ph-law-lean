# Outcome: corpus-base

## Built

- `tools/fetch_base.py`: downloads the Lawphil page for Act No. 3815 to `data/rpc/sources/act3815.html` and writes its SHA-256 to `data/rpc/sources/act3815.html.sha256`. Source hash: `7d2778e9b6ce20e20bd77beb9b5cae2f739006f9e3f82ab8fd09ad73239a1229`. The page is kept as the original windows-1252 bytes.
- `tools/parse_base.py`: reads the saved page and writes `data/rpc/versions/1932-01-01.json` (`date` 1932-01-01, from Art. 1). `--raw` skips corrections. Output is deterministic and re-running gives the same bytes.
- `data/rpc/corrections.json`: 38 corrections, each `{article, field, from, to}`, where `field` is `heading` or `text`.
- `tests/test_base.py`: checks the source hash, ids `0` to `367` in order, that each correction's `from` occurs once in its article field, that the committed file equals raw parse plus corrections, that parsing twice gives equal output, NFC text, and the Art. 25, Art. 76, Art. 61 and Art. 367 rules below.
- Article count: 368 entries. The Preliminary Article has id `"0"` and heading `Preliminary Article.`. Arts. 1 to 367 follow. No lettered or `bis` ids exist in the 1930 text.

## How headings were split from text

- Each article opens with `<p class="jn"><b>Article N.</b> <i>Heading.</i>-Text`. The heading is the italic part. The text starts after the `-` that follows `</i>`.
- Art. 1 has no italics. It is split at the first `.-`.
- Headings that hold a dash (for example "Fine-When afflictive, correctional or light penalty.") keep it, because the split is at the end of the italics.
- Every later `<p>` of an article, including the items inside `<dir>`, is appended with `\n`.
- A centered line (class `c` or `cb`) that starts with BOOK, TITLE, CHAPTER or SECTION is a division heading. It ends the current article, and the centered lines right after it (the division's name) are dropped. Other centered lines are article content: "SCALE", "PRINCIPAL PENALTIES" and "ACCESSORY PENALTIES" in Art. 25 are kept.
- A `<table>` inside an article becomes one line per row, cells joined by " | ". Art. 76 holds the duration table: a title line, a header row and five penalty rows. Empty rows are skipped.
- The table "TABULATION OF THE PROVISIONS OF THIS CHAPTER" follows Art. 61 (source line 343). Decision: it is a chapter summary, not part of Art. 61, because it restates the rules of Arts. 50 to 57 for the whole chapter. It is not in any article. If a later node wants it, it is in the source page.
- The line "Approved, December 8, 1930." ends the page. It is not article text and is dropped from Art. 367.
- Text is whitespace-collapsed, tags stripped, entities unescaped, NFC. Quotes are ASCII as in the source.

## Corrections (38)

Each fixes a digitization error. Heading fixes are marked. Every `from` was checked against the surrounding sentence.

1. Art. 12: "irresponsbile" to "irresponsible".
2. Art. 21: "be imposed. be punishable" to "be punishable". The source had a stray fragment.
3. Art. 29: "who nave undergone" to "who have undergone".
4. Art. 67 (heading): "imposed token not" to "imposed when not".
5. Art. 76: "From 6 years and 1 From 6 years and day to 12 years." to "From 6 years and 1 day to 12 years." (repeated fragment in the table).
6. Art. 80: "shall I commit" to "shall commit".
7. Art. 80: "htm" to "him".
8. Art. 95: ", tional pardon shall incur" to " shall incur".
9. Art. 130 (heading): "ivithout" to "without".
10. Art. 150: "200 mittee, and refusal to to 1,000" to "200 to 1,000".
11. Art. 179: "penalty ot arresto" to "penalty of arresto".
12. Art. 187 (heading): "ohter" to "other".
13. Art. 197: "both,contes shall" to "both, shall".
14. Art. 216: "sjhatl" to "shall".
15. Art. 219 (heading): "accounts accounts" to "accounts".
16. Art. 230: "pri-vate" to "private" (line-break hyphen).
17. Art. 237: " : and a fine" to ": and a fine".
18. Art. 242: "isfor distiualifici decided" to "is decided".
19. Art. 252: "arres-to" to "arresto" (line-break hyphen).
20. Art. 252: "aftray" to "affray".
21. Art. 265: "inj uries" to "injuries".
22. Art. 266: "inj uries" to "injuries".
23. Art. 271: "500 pesos r shall" to "500 pesos shall".
24. Art. 279: "imposition ot the" to "imposition of the".
25. Art. 294: "commisison" to "commission".
26. Art. 295: "penalites" to "penalties".
27. Art. 295: "by .entering" to "by entering".
28. Art. 300: "mentioned m the next" to "mentioned in the next".
29. Art. 303 (heading): "uninhabitted" to "uninhabited".
30. Art. 315: "medium and.maximum" to "medium and maximum".
31. Art. 323: "clearly v exclude" to "clearly exclude".
32. Art. 325: "bave" to "have".
33. Art. 333: "inter-course" to "intercourse" (line-break hyphen).
34. Art. 334: "her in .any other" to "her in any other".
35. Art. 352: "sect, ny. or civil" to "sect, or civil".
36. Art. 357: "underthe" to "under the".
37. Art. 365: "1a", Cyrillic "sh", "phi1" to empty. It is the Lawphil watermark in a `<cite>` tag, not statute text.
38. Art. 366 (heading): "latvs" to "laws".

Method: a scan of every parsed word against the macOS word lists (`/usr/share/dict/words`, `web2a`, `propernames`) with common suffix stripping, a scan for words one letter off a frequent word, and scans for stray single letters, doubled words, stray punctuation and hyphens inside words.

## Doubtful spots left unchanged

- Art. 266 "illtreat" (may be enacted for "ill-treat"), Art. 80 "incorregible", Art. 14 "alevosia", Art. 81 "anaesthetized". These look like enacted spellings.
- Hyphenated compounds such as "trade-mark", "non-compliance" and "here-under" are kept. Only the three hyphens in corrections 16, 19 and 33 were judged line breaks.
- A scan cannot find an OCR error that yields another real word, other than ones found by reading headings and the near-word scan ("token", "nave").

## Deviations

- Added `data/rpc/sources/act3815.html.sha256`, which holds the recorded hash. It is not in the owned list.
- The Preliminary Article is in the version file with id `"0"`, because the edit-format id pattern needs a number. Later nodes must not use id `0` for another article.
- Table rows use " | " as the cell separator. The orchestrator chose this and is updating the contract.
- `corrections.json` entries carry a `field` key (`heading` or `text`), which the contract is being updated to allow.

## Stubs left

- None.

## Gotchas

- Source is windows-1252. The parser decodes strictly, so a changed page fails loudly.
- One `<p>` (the Preliminary Article) has no closing tag. The splitter cuts on the next `<p`.
- Corrections run on the parsed text, not on HTML. A `from` string must occur once in its article field.

## Proposed learnings

- Run a parser with `--raw` and diff before adding a correction | keeps correction traces honest | `tools/` | yes (`tests/test_base.py`)

## Verification

- `lake build`: passes.
- `uv run pytest -q`: 14 passed, 2 skipped. `tests/test_edit_format.py` passes on the version file.
- Parser run twice: same bytes.

## Size

- Estimated M, actual M.
- Risk estimated medium, measured medium. The first pass dropped Art. 25's scale and Art. 76's table, so structure outside plain paragraphs needed a review.

## Landed

- Commit `ac16fba` on `main`, 2026-12-11.
