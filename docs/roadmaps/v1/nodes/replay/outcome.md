# Outcome: replay

## Gate decisions (user, 2026-12-11)

| Art. | Decision | Where it is applied |
| --- | --- | --- |
| 2 | Add "only": "shall be enforced not only within". Both digital copies of the 1930 text lost the word. | `data/rpc/corrections.json`, `source: corpusjuris-act3815` |
| 295 | RA 373 is a partial change. The RA 12 sentence on the leader of the band stays. | `CONFIG["ra373"]` in `tools/extract_pre1986.py` |
| 27, 62, 210, 321 | Keep our text. The edition readings are edition errors. | Notes in `JUDGED` |
| PD 970, Arts. 138 and 142 | Keep the appended paragraphs. | See "Finding leads" |

Still open for the user:

- **Art. 135.** Our text follows RA 6968: reclusion temporal (maximum) for a coup participant in government service, prision mayor (maximum) for others. Lawphil, the Supreme Court E-Library copy (saved as `data/rpc/sources/laws/elib-ra6968.html`) and the ChanRobles RA 6968 page all read this way. The Corpus Juris, UMN and the saved ChanRobles consolidated page (`chanrobles-book2.html`) swap the two penalties. No signed scan was found: the Official Gazette page returns 403 and no PDF path guessed for it exists. The entry stays in `DECIDE`.

## Finding leads

- **history, PD 970 (Arts. 138 and 142).** From 1976-07-24 to 1981-01-16 each article carries two penalties for overlapping acts. One is in the PD 942 text, the other in the PD 970 paragraphs appended to it. PD 970 calls its penalty an increase, but for Art. 138 it lowers the penalty from reclusion temporal in its minimum period to prision mayor. PD 1834 replaces both articles on 1981-01-16.
- **typo, Art. 236.** RA 10951 as signed (`og-ra10951.pdf`) reads "duties and powers of any public officer or employment". The heading says "Anticipation of duties of a public office" and the same sentence goes on to "suspended from such office or employment". Our text keeps "officer" as the law prints it.

## Built

- `tools/replay.py`: applies the 83 laws in `effective` order, ties by law id, to `data/rpc/versions/1932-01-01.json`. Writes 77 files, `data/rpc/versions/1932-12-05.json` to `2022-08-23.json`. Deterministic. Headings carry forward unless an edit sets one. A bad edit raises `ReplayError`.
- `tools/compare.py`: parses the saved edition, compares it word by word with our versions, checks each word difference against a witness, and writes `data/rpc/compare.json`. Per-article judgments sit in `JUDGED`, each with a digest of the word differences it judged. A changed digest marks the article `unclassified`, and the test fails. Gate questions sit in `DECIDE`.
- `data/rpc/sources/consolidated/`: the edition and two witnesses, each with a `.sha256` file, and `urls.txt`. Untrusted data, parsed as text only.
  - `corpusjuris-act3815.html`: the consolidated edition.
  - `elib-act3815.html`: Supreme Court E-Library copy of the 1930 text.
  - `umn-rpc.html`: University of Minnesota consolidated text, about 2004.
- `data/rpc/sources/laws/og-ra10951.pdf`: the signed RA 10951 scan from the Official Gazette. `data/rpc/sources/laws/elib-ra6968.html`: the Supreme Court E-Library copy of RA 6968. Both are in `SHA256SUMS` and `urls.txt`.
- `tests/test_replay.py`: 21 tests.
  - Every edit applies and shows in the version of its date.
  - Replay is deterministic and the committed versions equal a fresh replay.
  - Every listed change has an edit of the matching kind.
  - Restores, inserts and heading carry-forward behave.
  - Bad edits, edits with a missing key and laws on or before the base date raise `ReplayError`.
  - `compare.json` equals a fresh run, and the saved sources match their hashes.

## Differences (`data/rpc/compare.json`)

260 articles differ in words. All have cause `consolidated`.

| Kind | Articles |
| --- | --- |
| Edition holds an older text and lacks a later law (mostly RA 10951) | 42 |
| Edition misprints or restyles words, the witness prints our words | 164 |
| Judged one by one in `JUDGED` (each word of ours checked on the law's saved page) | 54 |

127 of the 260 also lack a later law. 119 articles match the edition: 117 in force and 2 repealed in both.

What the comparison shows, and what it does not:

- No difference in the text the edition holds (to about 2002) comes from our data.
- The later text of the 127 articles that lack a later law (mostly RA 10951) is not checked by the comparison. Only the four RA 10951 spots read on the signed scan are checked.

## Fixes made upstream

Gate decisions:

- Art. 2: correction "not within" to "not only within" in `data/rpc/corrections.json`, regenerated with `uv run python tools/parse_base.py`.
- Art. 295: `CONFIG["ra373"]` splices the RA 373 paragraph over the first paragraph of the RA 12 text. `data/rpc/edits/pre/ra373.json` now keeps the leader sentence.

Found by checking the open RA 10951 items against the Official Gazette scan. The edition predates RA 10951, so it could not show them. Each fix is in `RA10951_FIXES` in `tools/extract_post1986.py` with `source: og-ra10951`:

- Art. 9: "in accordance with abovementioned article" to "in accordance with the abovementioned article".
- Art. 148: "Any persons who" to "Any person or persons who".
- Art. 236: "public office or employment" to "public officer or employment". The signed law prints "officer", repeating the consolidated editions' typo. This replaces the earlier fix to "office".
- Art. 278: "under twelve years (12) years of age" to "under twelve (12) years of age".

## Open items resolved or classified

- **Art. 236.** Resolved: "officer", as the signed law prints. See the typo finding lead.
- **RA 10951 E-Library-only hits.** Art. 9, 148 and 278 fixed. Art. 26, 299 and 315 hits match ours in the scan. The E-Library gap fills (Arts. 129, 140, 147, 149, 153, 166, 170, 171, 311, Art. 288 heading) all match the scan. Hits in EO 62, EO 214, EO 272, RA 8353 and RA 11648 are not checked: no signed copy was saved.
- **Art. 81.** Correct as is. RA 9346 bars the death penalty without amending the text. Both editions print the lethal injection text.
- **PD 970.** Kept as appended (gate decision). See the history finding lead.

## Deviations

- Edited `tools/extract_post1986.py` (owned by `edits-post1986`) so rerunning it reproduces `data/rpc/edits/post/ra10951.json`. The orchestrator asked for this.
- Edited `tools/extract_pre1986.py` (owned by `edits-pre1986`) for the Art. 295 gate decision.
- Edited `tests/test_base.py` (owned by `corpus-base`) so a base correction may carry `source`, as edit-format v2.1 allows.
- Added files under `data/rpc/sources/consolidated/` and `data/rpc/sources/laws/` (`og-ra10951.pdf`, `elib-ra6968.html`, `SHA256SUMS`, `urls.txt`). These paths are not in `owns`.
- The edition is The Corpus Juris, not a Lawphil or ChanRobles page. Lawphil has no consolidated page and ChanRobles predates 1993.

## Stubs left

- None.

## Gotchas

- `compare.json` holds the full text of both sides for each difference, so it is large (565 kB). Rerun `uv run python tools/compare.py` after any change to edits or versions. `tests/test_replay.py` fails until you do.
- Rerun `uv run python tools/replay.py` after any edit file changes. The test compares the committed versions byte for byte.
- The UMN witness shares errors with the edition. It only confirms our text, never the edition's.
- `tools/compare.py` reads `JUDGED` by article id and digest. After a text change in a judged article, rerun `compare.py`, read the new hunks in `compare.json`, and update the note and digest.
- The Art. 2 correction `source` is `corpusjuris-act3815`, a stem under `data/rpc/sources/consolidated/`, not under `data/rpc/sources/laws/`.

## Proposed learnings

- Check a law's text against its signed Official Gazette scan before choosing between two web copies | Lawphil and E-Library both had errors in RA 10951, and the scan settled four | `data/rpc/sources/laws/` | no
- Do not count a second web copy as a witness until you test whether it shares errors with the first | UMN and The Corpus Juris share most errors | `tools/compare.py` | no

## Verification

- `uv run pytest -q`: 407 passed.
- `uv run python tools/parse_base.py`, `uv run python tools/extract_pre1986.py write` and `uv run python tools/extract_post1986.py`: rerun after the fixes, output equals the committed files.
- `uv run python tools/replay.py` run twice: same bytes.

## Size

- Estimated M, actual M.
- Risk estimated medium, measured medium. No current consolidated edition exists online, so the comparison covers pre-2002 text, and the RA 10951 text was checked only at the open spots.

## Landed

- On `main`, 2026-12-11. Gate passed: the user ruled on Arts. 2, 295, 27, 62, 135, 210, 321 and PD 970. Art. 135 kept: Lawphil, the Supreme Court E-Library and ChanRobles copies of RA 6968 agree; only consolidated editions swap the penalties.
