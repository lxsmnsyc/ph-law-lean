---
id: civil-edits
title: Civil Code edits and replayed history
status: done
priority: should
type: feature
milestone: civil
size: M
risk: medium
gate: true
added: 2026-12-13
spent: 292000
verify: uv run pytest -q tests/test_instrument.py tests/test_civil_base.py tests/test_civil_survey.py tests/test_civil_edits.py
owns:
  - data/civil/edits/**
  - data/civil/printed/**
  - data/civil/versions/**
  - PhLaw/Civil/**
  - PhLaw/Civil.lean
  - PhLawTest/Civil*.lean
  - tests/test_civil_edits.py
shared:
  - data/civil/sources/SHA256SUMS
  - data/civil/sources/*.html
  - PhLaw.lean
  - Audit.lean
depends_on:
  - on: civil-survey
    kind: hard
    why: extracts the laws the survey lists
  - on: civil-base
    kind: hard
    why: edits apply to the parsed 1950 text and its article ids
---

# Civil Code edits and replayed history

## Goal

Write `data/civil/edits/<law>.json` for each of the 7 laws in `data/civil/amendments.json`, run `tools/replay.py civil` and `tools/gen_lean.py civil`, so `PhLaw.civil.replay_ok`, `history_ok` and `listed_ok` hold. Then compare today's text with an unofficial consolidated edition and list every difference with its cause. The orchestrator reviews the differences (gate).

## Context

- Read the outcomes of `civil-survey` and `civil-base` first: `nodes/civil-survey/outcome.md`, `nodes/civil-base/outcome.md`. They hold the rulings below and the source gotchas.
- Formats: `contracts/edit-format.md` (v2.2), `contracts/instrument-layout.md` (v3). Edits are full text; a `repeal` has no text.
- The 7 laws and 306 changes: EO 209 repeals 254 Book I articles; RA 11057 repeals 2093-2123 and 2140-2141 only; PD 603 repeals 334-348; RA 6268 (Art. 78), RA 6514 (Art. 95), PD 1755 (Art. 1146) and EO 200 (Art. 2) replace one article each.
- EO 200: Sec. 1 gives the rule on effectivity but no text "to read" for Art. 2. Decide Art. 2's new text, state the choice and the reason for the second sentence in a `note` on the edit and in `outcome.md`.
- RA 6268's effective date (1969-06-18) is before its 1971 approval, by its own Sec. 2. The history shows that on purpose; say so in `outcome.md`.
- PD 1755 Art. 1146: the 1950 text is in `data/civil/versions/1950-08-30.json` after `civil-base`'s correction. The edit gives the full amended text.
- Consolidated edition: the Lawphil RA 386 page is as enacted, so it is not a consolidated edition. Find one (for example the Chan Robles or the Official Gazette Civil Code page, through the browser if `curl` gets 403). Save it under `data/civil/sources/` with `tools/survey.py civil fetch` and compare it with today's text, as `tools/compare_nirc.py` did for the NIRC. A difference that is a typo in either copy is listed, not fixed.
- Before this node, `tests/test_instrument.py` fails 4 civil tests because the edit files are missing. They must pass after it.

## Acceptance

- [ ] One edit file per law in `amendments.json`; every listed change is edited, and nothing else.
- [ ] `uv run python tools/replay.py civil` writes one version per effective date; `uv run python tools/gen_lean.py civil --check` passes.
- [ ] `PhLaw.civil.replay_ok`, `history_ok` and `listed_ok` compile, and a test `cite`s Art. 1146 at a date before and after PD 1755.
- [ ] `outcome.md` lists every difference from the consolidated edition with its cause, and the EO 200 decision.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: 7 small edit files (mostly repeals) and one comparison. The risk is the comparison source.

## Notes for the worker

- Build on branch `feat/civil-base`, not `main`: `civil-base` lands together with this node. Your branch is `feat/civil-edits`, made with `git reset --hard feat/civil-base`.
- The machine has 8 GB of RAM. Run one `lake build` at a time, in the foreground.
- Do not edit `data/civil/amendments.json`, `instrument.json` or `versions/1950-08-30.json`. If one is wrong, say so in `outcome.md` under Deviations.
- Never bypass the commit hooks.
