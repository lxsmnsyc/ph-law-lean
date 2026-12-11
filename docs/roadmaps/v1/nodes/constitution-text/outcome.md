# Outcome: constitution-text

Phase 1 and phase 2 done. `lake exe dump const` prints `data/const/text.json` byte for byte.

## Built

- `tools/constitution.py`: `fetch`, `parse`, `lean`, `scan`.
- `data/const/text.json`: 311 entries `{id, heading, text}`, heading empty. Ids: `preamble`, `art<N>.sec<M>`, `ordinance.sec1` to `ordinance.sec4`. Article IX parts use `art9A` to `art9D`.
- `data/const/source.json`: URL, SHA-256 of both HTML pages, SHA-256 of `text.json`, section count, Ordinance source.
- `data/const/sources/cons1987.html` and `wikisource1987.html`, each with a `.sha256`: the fetched pages.
- `data/const/corrections.json`: digitization fixes only.
- `tests/test_const.py`: hashes, section counts, id order, text hygiene, corrections, generated Lean equals the generator output, and a dump round trip that skips until `PhLaw/Dump.lean` and `PhLaw/Const.lean` exist.
- `PhLaw/Const/Part<NN><Name>.lean` (24 modules, `Part00Preamble` to `Part22Ordinance`) and `PhLaw/Const.lean` (imports them). Each module registers its provisions with `register_instrument "const"`. The `Part<NN>` prefix makes module order equal document order, which is `dump` order.
- `PhLawTest/ConstCite.lean`: 5 `cite`s, including `const.art3.sec19` "Neither shall death penalty be imposed".

Sections per part (matches the source):

| Part | Sections | Part | Sections |
|---|---|---|---|
| Preamble | 1 | Art. X | 21 |
| Art. I | 1 (unnumbered in source) | Art. XI | 18 |
| Art. II | 28 | Art. XII | 22 |
| Art. III | 22 | Art. XIII | 19 |
| Art. IV | 5 | Art. XIV | 19 |
| Art. V | 2 | Art. XV | 4 |
| Art. VI | 32 | Art. XVI | 12 |
| Art. VII | 23 | Art. XVII | 4 |
| Art. VIII | 16 | Art. XVIII | 27 |
| Art. IX-A | 8 | Ordinance | 4 |
| Art. IX-B | 8 | Art. IX-C | 11 |
| Art. IX-D | 4 | Total | 311 |

## Needs browser fetch

- Official Gazette copy (https://www.officialgazette.gov.ph/constitutions/1987-constitution/) returns 403 to curl. No diff against Lawphil was made. Lawphil is the source for now.
- Ordinance: Lawphil's copy is truncated (Metropolitan Manila only, one section). The Ordinance in `text.json` comes from Wikisource (https://en.wikisource.org/wiki/Constitution_of_the_Philippines_(1987), oldid 15445136, 12 October 2025, saved as `data/const/sources/wikisource1987.html`). It is complete: Sec. 1 (all regions), Sec. 2 (COMELEC minor adjustments), Sec. 3 (new provinces and cities), Sec. 4 (appended to the Constitution, plebiscite). That is 4 sections, not 2. ChanRobles pages and the SC E-Library did not have it. Compare it with the Official Gazette copy in the browser fetch. Wikisource is a volunteer transcription, so it is not an official text.

## Corrections

Digitization fixes only, listed in `data/const/corrections.json`. 13 text corrections and 2 markup fixes.

- Markup: Art. XV Sec. 3 had a truncated `</l` that swallowed the next `<li>`. Fixed, so the list is (1) to (4).
- Markup: Art. III Sec. 2 ended with a stray fragment `<br /><nd private sectors, ...` (the end of Sec. 8). Removed before parsing.
- art7.sec10 `Article V1` to `Article VI` (2 places), art18.sec7 `V1` to `VI`, art18.sec23 `XV1` to `XVI`, art11.sec8 `1X-A` to `IX-A`.
- art12.sec2 `as may provided by law` to `as may be provided by law`, `the nations marine wealth` to `the nation's marine wealth`.
- Split compounds: art9C.sec3 `pre- proclamation`, art9D.sec2 `post- audit`, art14.sec4 `sub section` to `subsection`, ordinance.sec1 `Quirino 2- A`, `Daan- bantayan`.
- `scan` now also prints hyphen-space and split-word candidates. The remaining split-word hits (`be held`, `No dated`, `San Benito`) are real word pairs.
- No Lawphil watermark text was found in the parsed words.
- Left as in the source: `Paz M. Guazon Street` in the Ordinance (the same sentence has `Guanzon`), `Anda-lucia`, `N-City Boundary`, `Quezon Cityl;`, `Second Distict`, `Jetafe`, `entitiled` (Ordinance Sec. 3), and the run-on `PASIG, one (1) PARANAQUE, one (1)`. Lawphil and Wikisource agree on these, so they are probably in the print.

## List markers

The generator numbers each `<ol>` item `(1)`, `(2)`, and `(a)` for `<ol type=a>`, from the source's list structure. 40 sections have lists. Art. VIII Sec. 5 and Art. IX-D Sec. 2 nest `(a)` to `(e)` under a numbered item. Unnumbered continuation paragraphs inside a list (Art. IX-C Sec. 2, XIV Sec. 4, XVI Sec. 11) stay unmarked. Art. XV Sec. 3 was off by one until the markup fix above. Art. VI Sec. 5 has 4 items, which matches the official text.

## Deviations

- The brief and GOAL put the SHA-256 in `data/const/text.json`. The contract says `dump` output equals the data file byte for byte, and `dump` cannot print a source hash. So `text.json` holds only `{articles}` and the hashes are in `data/const/source.json`.
- The Ordinance comes from Wikisource, not Lawphil (see above).
- Art. I has one unnumbered paragraph. Id `art1.sec1` is an invention of this node.

## Stubs left

- None.

## Gotchas

- The page has unclosed `<table>` and `<p>` tags. Parse changes need a rerun of `tests/test_const.py`.
- `(n)` prefixes on list items are added by the generator. The source has none.

## Phase 2

- Browser fetch of the Official Gazette copy and a diff against `text.json`.

## Verification

- `lake build`: passes (87 jobs, about 17 s from cold for the Const modules). `uv run pytest -q`: 25 passed, 1 skipped. `bash tools/audit.sh`: ok.

## Size

- Estimated M, actual M. Risk estimated low, measured low.

## Landed

- Commit `840f698` on `main`, 2026-12-11.
