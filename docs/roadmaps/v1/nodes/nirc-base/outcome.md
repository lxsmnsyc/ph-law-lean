# Outcome: nirc-base

## Built

- `data/nirc/versions/1998-01-01.json`: the National Internal Revenue Code of 1997 as enacted by RA 8424. 292 sections, ids `"1"` to `"292"` in order, each with `heading` and `text`. 9 sections hold tables (24, 25, 27, 28, 35, 84, 99, 117, 149), as `a | b` rows. Secs. 121, 122 and 127 had dot-leader rows, now `label | rate`.
- `data/nirc/instrument.json`: `id` `nirc`, `unit` `Section`, `base` `{law: ra8424, effective: 1998-01-01, source: sources/ra8424.html}`, 26 groups: `Title01` ... `Title14` (one module per Title) except Title II (62 sections), which is `Title02/Chapter01` ... `Title02/Chapter13`. Every section is in one group; each group is one contiguous run. Each group has a `title`. Written by `tools/parse_nirc.py` (do not edit by hand).
- `data/nirc/corrections.json`: 18 fixes (`article` is the section id; `field` `text`; `from` occurs once).
- `data/nirc/sources/ra8424.html` and its line in `data/nirc/sources/SHA256SUMS` (sha256 dd0a3681e10da1e5bb913c4d3b7f248d9ee35193899e0323d4d21586b918bf26).
- `tools/parse_nirc.py`: `uv run python tools/parse_nirc.py` rewrites the version file and `groups`. `--raw` skips corrections. API: `parse(bytes)`, `groups(sections, structure)`, `apply_corrections(sections, list)`.
- `tests/test_nirc_base.py` (11 tests).
- Generated: `PhLaw/Nirc.lean`, `PhLaw/Nirc/Edits.lean`, 26 title modules under `PhLaw/Nirc/`; `PhLaw.lean` and `Audit.lean` regenerated (Audit has 443 names). Lean names are `PhLaw.nirc.sec1` ... `PhLaw.nirc.sec292`, with the three theorems `replay_ok`, `history_ok`, `listed_ok` (hold with no amending law).
- `data/nirc/amendments.json` as `{"laws": []}`, because `replay.py` and `gen_lean.py` need the file. `nirc-survey` owns it.

### Section id scheme for `nirc-edits`

- Ids are the section number as printed in the Code, as a string: `"1"` ... `"292"`. There are no suffixed ids (`24-A`) in the 1997 text; amending laws that insert them use ids such as `"24-A"` as in `edit-format`.
- The page also holds RA 8424's own eight sections (short title, state policy, repealing clause, effectivity). They are not in the data; do not confuse them with Code Secs. 1 to 8.
- Odd cases:
  - Sec. 22 heading is "Definitions" and Sec. 142 heading is "Wines," (no final period on the page; kept).
  - Secs. 6 and 25 (and others) open with only a heading and a dash; their text starts at the next paragraph.
  - Sec. 84's table row `P 200,000 | 550,000 | 0 | 5% | P 200,000` prints 550,000 on the page. The next row starts at 500,000, so 550,000 looks like a source typo. Not fixed.
  - Paragraph indent (`<dir>`) is not kept. Sub-lettering `(A)`, `(1)`, `(a)` stays in the text, one paragraph per line.
  - Spacing before punctuation (`filing , the`, `;in`) as on the page, kept. Variant spellings kept: "philanthrophic" (Sec. 101, 34), "exciseable", "exerciseable", "intervivos", "co partnership".
  - Amending laws quote the Code with their own typography. Edits are whole-text `replace`; do not expect byte equality with this base outside the changed text.

## Deviations

- Effectivity: the brief expects RA 8424 Sec. 291 to set it. Sec. 291 of the Code is "Repealing Provisions". The date comes from RA 8424 Sec. 8 (the Act's own, "Effectivity"): "This Act shall take effect on January 1, 1998." So `1998-01-01`, as expected.
- `tools/gen_lean.py` changed in two lines (empty `steps` and `listed` write `[]`). The brief says not to. The base text alone cannot build otherwise: with no amending law the generator wrote unclosed lists. `rpc` and `act4103` `--check` pass. Change request: `docs/roadmaps/v1/contracts/instrument-layout.change-request.md`. The orchestrator may drop the patch if the merged branch always has a law.
- `data/nirc/amendments.json` committed as `{"laws": []}`. Both this branch and `nirc-survey` add it: resolve the add/add conflict by taking `nirc-survey`'s file, then run `uv run python tools/replay.py nirc`, `uv run python tools/gen_lean.py nirc`, `python3 tools/gen_root.py`, `python3 tools/audit_axioms.py` and `lake build`.
- `data/nirc/sources/SHA256SUMS` is also written by `nirc-survey`. It has one line per saved page, sorted; merge by keeping both sets of lines.
- Files outside the brief's owned paths: `PhLaw/Nirc.lean`, `PhLaw/Nirc/**`, `PhLaw.lean`, `Audit.lean` (generated, expected), `tools/gen_lean.py` (above), `data/nirc/amendments.json` (above), the change request file.
- Group split rule is mine (the brief says "per Title, or per Chapter where a Title is large"): split by Chapter if the Title has more than 50 sections. Only Title II does. Title VI (44 sections, 8 chapters) is one module.

## Stubs left

- `data/nirc/amendments.json` is empty (`nirc-survey` replaces it). `PhLaw.nirc.steps` and `listed` are empty until edits exist (`nirc-edits`).

## Gotchas

- The page is cp1252 and uses mixed-case tags (`<TABLE>`, `</TABLE>`). A case-sensitive table split swallows most of the page.
- `tests/conftest.py` runs `lake build` and `lake build dump` before every test run, so even `pytest tests/test_nirc_base.py` waits for a build (about 4 min from a cold worktree, 20 s warm).
- `<CITE>1avvphil.net</CITE>` watermark sits inside Secs. 26, 40 and 42. The parser removes it; a new source page may carry more.
- 18 corrections are misspellings the page prints (not all are OCR). Words left alone are listed in `log.md`.
- Re-running the parser rewrites `groups` in `instrument.json`; do not hand-edit them.

## Proposed learnings

- `gen_lean.py` must accept an instrument with no amending law | the NIRC base cannot build without it | `tools/` | yes (`gen_lean.py nirc --check` plus `lake build` with an empty `amendments.json`)

## Verification

- Brief verify `uv run pytest -q tests/test_nirc_base.py`: 11 passed (run as part of the full suite).
- `uv run python tools/gen_lean.py nirc` (wrote 28 files), `--check` for `nirc`, `rpc`, `act4103`: pass.
- Acceptance 3, cite: scratch Lean file (deleted) with `cite ... nirc.sec1 at 1998-01-01 says "This Code shall be known as the National Internal Revenue Code of 1997."` and `cite ... nirc.sec24 at 2026-01-01 says "P22,500+25% of the excess over P140,000"` compiles; `#history nirc.sec24` prints one version from `ra8424`.
- `PhLaw.Nirc` and its 26 modules, built from clean: 7.9 s wall, 22 s user.
- `lake build`: passes (221 jobs). `uv run pytest -q --ignore=tests/test_roundtrip.py`: 506 passed. `uv run pytest -q tests/test_roundtrip.py`: 84 passed in 100 s. `bash tools/audit.sh`: ok, 443 names.
- No `sorry`, `native_decide`, custom axiom or Mathlib.

## Size

- Estimated M, actual M.
- Risk estimated medium, measured medium: the parser was easy, but the pipeline could not take a one-version instrument without a two-line generator patch and an empty `amendments.json`, and both overlap with `nirc-survey` at merge.

## Landed

- On `main` as 3f9625c, 2026-12-12. Fresh review clean. The 2-line `tools/gen_lean.py` fix for an instrument with no amending laws was accepted as a bug fix; `instrument-layout` does not change. `data/nirc/amendments.json` is a placeholder (`{"laws": []}`) until `nirc-survey` lands.
