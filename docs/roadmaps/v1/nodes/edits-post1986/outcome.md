# Outcome: edits-post1986

## Built

- `data/rpc/edits/post/<law id>.json`: 22 files, 164 edits, one per law in `data/rpc/amendments.json` with `effective` on or after 1986-02-25. Every article and action matches the list.
- `tools/extract_post1986.py`: deterministic. `uv run python tools/extract_post1986.py` rewrites all 22 files.

| Law | Edits |
| --- | --- |
| EO 62 | replace 235 |
| EO 191 | replace 125 (restore) |
| EO 187 | repeal 142-A, 142-B; replace 135, 136, 137, 138, 140, 141, 142, 143, 144, 146, 147, 177, 178, 179 (restores) |
| EO 214 | replace 29 |
| EO 272 | replace 125 |
| RA 6968 | replace 134, 135, 136; insert 134-A |
| RA 7659 | replace 27, 47, 62, 81, 83, 114, 122, 123, 246, 248, 255, 267, 294, 320, 335; insert 211-A |
| RA 7890 | replace 286 |
| RA 8177 | replace 81 |
| RA 8353 | insert 266-A, 266-B, 266-C, 266-D; repeal 335 |
| RA 8293 | repeal 188, 189 |
| RA 10159 | replace 39 |
| RA 10158 | replace 202 |
| RA 10592 | replace 29, 94, 97, 98, 99 |
| RA 10655 | repeal 351 |
| RA 10667 | repeal 186 |
| RA 10951 | replace 97 articles, 9 to 365 |
| RA 11362 | insert 88-a after 88 |
| RA 11594 | replace 183, 184 |
| RA 11648 | replace 266-A, 337, 338 |
| RA 11862 | repeal 202 |
| RA 11926 | replace 155, 254 |

## Judgment calls

Details are in `log.md`.

- **Restores.** Written as full-text `replace` with the heading. Nine articles (135, 136, 137, 138, 140, 141, 147, 178, 179) come from the 1930 text. Six (125, 142, 143, 144, 146, 177) come from the `edits-pre1986` files.
- **Partial changes.** RA 11648 Art. 266-A (built on the RA 8353 text, with the new paragraph placed after d) and RA 11926 Art. 155 (built on the RA 10951 text, not the 1930 text).
- **Faithful where nothing supports a change.** Typos that both pages print ("lestierro", "religions", "or any crime") stay. Where E-Library differs and the 1930 text agrees with it, the E-Library word is a correction with `source`. The hits kept as Lawphil are in `log.md`.
- **RA 10951.** 63 corrections, 38 of them from the E-Library copy. A scripted word diff of all 97 articles against it found the rest. The arbiter is the text in force before RA 10951. Peso amounts: 199 amounts in words match their numerals.
- **RA 10951 gaps.** A second copy (Supreme Court E-Library, `elib-ra10951.html`, SHA-256 `dc9dd7df...2170`, in `SHA256SUMS` and `urls.txt`) fills Arts. 129 ("Two hundred thousand pesos" and "any other offense"), 147 ("of said"), 149 ("pesos"), 153 ("more than three", "these persons"), 170 ("period and a fine not exceeding One million two hundred thousand pesos"), 171 ("his official position", "imitating"), 236 ("public officer or employment"), 311 ("the National Library or the") and the Art. 288 heading (closing bracket). Each correction carries `"source": "elib-ra10951"`; the heading one also `"field": "heading"`. No gap is left. The E-Library copy has its own errors, so only these spots were taken from it.
- **RA 8353 Art. 266-B heading.** "Penalties." from `elib-ra8353` (heading correction). The official ADB PDF could not be read here (no PDF tool), so only E-Library confirms it.

## Needs pre-1986 text

Nothing is missing. The six restores that depend on pre-1986 laws (Arts. 125, 142, 143, 144, 146, 177) read the text and heading from `data/rpc/edits/pre/` (`ra1083`, `ca202`, `ca264`, `ra12`, `ra379`), so they equal the `edits-pre1986` text. The other nine restores use the 1930 text, which holds only if no pre-1986 edit changes those articles before PD 38, PD 942 and PD 1834. The list shows none.

## For the replay gate

- The hits kept as Lawphil are listed in `log.md`.

## Deviations

- Edited `tests/test_edit_format.py` on the coordinator's decision. A correction may now carry `field` (`text` or `heading`) and `source`, and a file may carry a top-level `source`, as edit-format v2 says.
- Added `data/rpc/sources/laws/elib-ra10951.html` with its hash and URL.
- The throwaway comparison scripts stayed in the scratch folder.

## Stubs left

- None.

## Gotchas

- RA 10951 Art. 140: the section says "Article of the same Act" with no number. The quote is Art. 140, and the file uses 140.
- RA 11926 Art. 155 and RA 11648 Art. 266-A depend on the earlier file in this folder (RA 10951, RA 8353). Replay them in date order.
- EO 187 restores Art. 142, although its title restores 147 only. Both are in the file.
- The Lawphil pages hold a stray `"` at the start or end of some articles. The script strips them. Check any new law with `extract_post1986.py` for `"` in the output.
- Art. 266-A (RA 11648): the order of "As used in this Act ..." and item 2) is a reading, not stated in the law.

## Proposed learnings

- Compare each Lawphil page with the E-Library page, word by word, before choosing corrections | the two pages differ in several laws and each has errors the other lacks | `data/rpc/sources/laws/` | no
- Keep a typo that both pages print | the published law may contain it, and `replay` reports it against the consolidated edition | `data/rpc/edits/` | no

## Verification

- `uv run pytest -q`: 247 passed (after `git rebase main`).
- Every `from` in `corrections` occurs once on its saved page (scripted).
- Article ids and actions of the 22 files equal `data/rpc/amendments.json` (scripted).

## Size

- Estimated M, actual M.
- Risk estimated medium, measured medium. The text is copied, but RA 10951 has 97 articles from one page with transcription defects, and the restores depend on pre-1986 work.

## Landed

- On `main`, 2026-12-11, after two review rounds. Arbiter for Lawphil vs E-Library differences: the text in force just before the law. Art. 236 "office" comes from that text, not from either page.
