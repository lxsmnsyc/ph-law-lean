# Outcome: edits-pre1986

## Decide at review

1. **PD 970, Arts. 138 and 142.** The decree gives no article text. Each article keeps its PD 942 text and gains five closing paragraphs: "The penalty of " plus the penalty clause of Sec. 1, then the decree's four acts. The only added words are "The penalty of ". The alternatives were replacing the article, which deletes its existing offense, or writing no edit, which leaves a listed law unapplied. The text is in force from 1976-07-24 to 1981-01-16.
2. **Partial changes are spliced into the text in force.** Ten laws quote only a paragraph or a subsection. See "Judgment calls" and the table in `log.md`.
3. **Real-word errors are kept as printed.** These are listed under "Gotchas". `replay` may want to check them against the consolidated edition.

## Built

- `data/rpc/edits/pre/<law id>.json` for all 61 laws in `data/rpc/amendments.json` with `effective` before 1986-02-25. 123 edits: 112 `replace`, 4 `insert`, 7 `repeal`. 56 entries in `corrections`.
- `tools/extract_pre1986.py`. `write` rebuilds every file from the saved pages and gives the same bytes on each run. `dump ID` prints a page's cleaned paragraphs. `show [ID...]` prints the edits. Per-law settings (OCR fixes, partial splices, heading splits) sit in `CONFIG` in the same file.
- `log.md` in this folder lists the words changed by each partial law and the PD 970 reasoning.

### Edits per law

`(h)` marks a `replace` that also sets `heading`.

| Law | Edits | Corrections |
| --- | --- | --- |
| act3999 | replace 329 | 0 |
| act4000 | replace 48 | 0 |
| act4117 | replace 80 (first paragraph only) | 1 |
| ca52 | replace 150 (h) | 1 |
| ca157 | replace 315 (adds 2(e)) | 0 |
| ca202 | replace 139, 142, 154 (h) | 7 |
| ca217 | replace 61, 70 (h), 71 (h) | 10 |
| ca99 | replace 80 | 2 |
| ca235 | replace 195 | 0 |
| ca264 | replace 143 (h), 144, 145 | 1 |
| ca273 | replace 310 | 2 |
| ca417 | replace 302, 310 | 6 |
| ca578 | replace 152 (h) | 1 |
| eo44 | replace 114 | 0 |
| ra12 | replace 146, 295 (h), 296, 306 | 0 |
| ra18 | replace 62 (last paragraph), 267 (h), 268, 270, 271, 294 (cases 2, 4, 5), 299 (first paragraph) | 0 |
| ra47 | replace 80 (first paragraph) | 0 |
| ra120 | replace 310 | 0 |
| ra172 | replace 188 (h), 189 (h) | 0 |
| ra373 | replace 295 (h) | 0 |
| ra379 | replace 177 (h) | 0 |
| ra384 | replace 365 (fifth paragraph) | 0 |
| ra1060 | replace 217 | 1 |
| ra1083 | replace 125 | 0 |
| ra1084 | replace 267 | 0 |
| ra1289 | replace 360 | 0 |
| ra1790 | replace 365 | 1 |
| ra1956 | replace 186 | 2 |
| ra1978 | replace 152 (h) | 0 |
| ra2060 | replace 190 | 1 |
| ra2632 | replace 335 (h) | 0 |
| ra4111 | replace 335 | 0 |
| ra4202 | replace 163 | 0 |
| ra4363 | replace 360 | 1 |
| ra4661 | replace 90 | 0 |
| ra4885 | replace 315 (paragraph 2(d)) | 0 |
| ra5438 | replace 14 (subparagraph 20) | 0 |
| ra5465 | replace 39 | 1 |
| ra5467 | replace 321, 326; insert 326-A, 326-B | 5 |
| ra6127 | replace 29 (h) | 0 |
| ra6425 | repeal 190, 191, 192, 193, 194 | 0 |
| pd38 | replace 135, 136, 137, 138, 140, 142, 177, 178, 179 (h) | 1 |
| pd299 | replace 152 (h) | 0 |
| pd483 | repeal 197 | 0 |
| pd767 | replace 294 (case 2) | 0 |
| pd942 | replace 135 (h), 136, 137, 138, 140, 141, 142; insert 142-A | 2 |
| pd960 | replace 201 (h) | 1 |
| pd969 | replace 201 (h) | 0 |
| pd970 | replace 138, 142 (appended paragraphs) | 0 |
| pd1179 | repeal 80 | 0 |
| pd1404 | replace 125 (h) | 2 |
| bp71 | replace 310 | 0 |
| bp85 | replace 29 | 0 |
| pd1744 | replace 320 | 0 |
| bp92 | replace 340 | 0 |
| pd1834 | replace 135 (h), 136, 138, 140, 141 (h), 142, 143 (h), 144, 146, 147; insert 142-B | 1 |
| bp186 | replace 341 | 0 |
| pd1974 | replace 136, 138, 141, 142, 142-B, 143, 144, 146, 147 | 3 |
| bp871 | replace 210, 211 | 0 |
| bp873 | replace 152 (h) | 1 |
| pd1996 | replace 135, 140, 142-B, 146 | 2 |

## Judgment calls

- **Partial changes.** Act 4117, CA 157, RA 18 (Arts. 62, 294, 299), RA 47, RA 384, RA 4885, RA 5438 and PD 767 quote only part of an article. The script splices the quoted part into the text in force and writes the whole article. `log.md` lists the words changed.
- **RA 18, Art. 299.** "The first paragraph" is read as the opening sentence plus its subdivisions (a) and (b), because the law quotes all of them. They replace the first nine paragraphs of the text in force. The last four stay.
- **RA 4885, Art. 315.** The law quotes the opening line of paragraph 2 as "Sec. 2." and then 2(d). Only 2(d) is replaced.
- **CA 157, Art. 315.** Subsection (e) goes after 2(d) and before paragraph 3.
- **PD 767, Art. 294.** The page prints case 2 without its number. "2. " is added. The capitalized proviso is kept as printed.
- **PD 970.** See "Decide at review", item 1.
- **Headings.** `heading` is set only when the words differ from the heading in force, ignoring case and punctuation. Printed headings that differ only in dashes or capitals are left out.
- **Art. 142-B.** PD 1834 prints no heading. The insert has `"heading": ""`.
- **RA 1060, Art. 217.** The page prints "Presumption of malversation." after the heading's dash. That phrase is treated as part of the heading, which then matches the heading in force.
- **RA 4363.** Took effect only if a Press Council was organized within 30 days. Written because the survey lists it.
- **Corrections.** Only garbled tokens ("titterancex", "Rechisifin", "rtnme. nr", "6/000") and one-letter slips with a certain intended word ("as in individual", "province of city", "penalty or prision") are corrected. Each correction is in the file's `corrections`.

## Text not found cleanly

- **PD 1974 and PD 1996** come from ChanRobles. Lawphil has no PD after PD 1912. The ChanRobles copies have more transcription errors than the Lawphil pages.
- **CA 202, CA 217, CA 417 and RA 5467** had the most OCR damage (7, 10, 6 and 5 corrections).
- **RA 2632 and RA 4111** print Art. 335 with no quotation marks. The block ends at "Section 2.".
- **PD 969** amends PD 960 Sec. 1, which holds the Art. 201 text. Only the Art. 201 text is taken.

## Deviations

- None. Only `data/rpc/edits/pre/`, `tools/extract_pre1986.py` and this folder changed.

## Stubs left

- None.

## Gotchas

- **Real-word errors kept as printed:** PD 1974 Art. 142-B "shall use or follow the use" (PD 1834 has "allow"). PD 1974 Art. 142 "disturb the people of the community" (other texts have "peace"). CA 417 Art. 310 "The maximum period the penalty" (missing "of"). PD 1834 Art. 138 "shall be imposed any person" (missing "upon"). CA 578 "preceeding".
- **Spelling as printed**, including "prision correctional" and "prision correcional". The 1930 base text keeps "correctional" too.
- **`corrections` entries carry no `field` key**, because `tests/test_edit_format.py` allows only `article`, `from` and `to`. Five entries fix headings (CA 202 Art. 154, CA 264 Art. 143, PD 942 Art. 137, RA 5467 Art. 326-B, BP 873 Art. 152). Contract v2 allows `field`, so the test and the contract disagree.
- **A `from` is unique in the cleaned page text**, not in the raw HTML. The raw HTML encodes quotes as entities and splits lines.
- **Partial edits copy the text in force**, so they carry the 1930 base corrections from `data/rpc/corrections.json`. If `replay` changes the base, rerun `uv run python tools/extract_pre1986.py write`.

## Proposed learnings

- Run `tools/extract_pre1986.py write` after any change to `data/rpc/versions/1932-01-01.json` | partial edits embed the text in force | `data/rpc/edits/pre/` | yes, a test can rerun the script and compare bytes
- Add `field` to the allowed correction keys in `tests/test_edit_format.py` | contract v2 allows it | `tests/` | yes

## Verification

- `uv run pytest -q`: 255 passed (second and third runs). The first run failed `tests/test_dump.py::test_dump_rejects_missing_date` on a Lean object file. That test does not read `data/rpc/edits/`.
- `uv run pytest -q tests/test_edit_format.py`: 62 passed.
- `uv run python tools/extract_pre1986.py write` run twice: same SHA-1 over all 61 files.
- Each edit was compared word by word with the text in force before it. Every difference was read by hand.

## Size

- Estimated M, actual M.
- Risk estimated medium, measured medium. The pre-1986 sources are OCR copies with transcription errors, and 10 laws needed splices into the text in force.

## Landed

- On `main`, 2026-12-11. Review clean. Open for `replay`: PD 970 gives Arts. 138 and 142 two penalties for overlapping acts, and lowers Art. 138 from reclusion temporal minimum to prision mayor.
