---
id: labor-edits-a
title: Labor Code edits, 1975 to 1986, and the amendment list fixes
status: done
spent: 491475
priority: should
type: feature
milestone: labor
size: L
risk: high
added: 2026-12-15
verify: uv run pytest -q tests/test_labor_edits.py
owns:
  - data/labor/edits/pd*.json
  - data/labor/edits/bp*.json
  - tests/test_labor_edits.py
  - PhLawTest/LaborEdits.lean
shared:
  - data/labor/amendments.json
  - data/labor/versions/**
  - data/labor/corrections.json
  - data/labor/sources/SHA256SUMS
  - data/labor/sources/*
  - data/dates-check.json
  - tests/test_labor_survey.py
  - tests/test_labor_base.py
  - tests/test_instrument.py
  - PhLaw.lean
  - Audit.lean
  - PhLaw/Labor.lean
  - PhLaw/Labor/**
depends_on:
  - on: labor-base
    kind: hard
    why: edits apply to the parsed 1974 text
---

# Labor Code edits, 1975 to 1986, and the amendment list fixes

## Goal

Make `data/labor/amendments.json` replayable on the 1974-11-01 base, and write `data/labor/edits/<law>.json` for every law effective from 1975 to 1986-01-26 (PD 626 to PD 2018, 19 laws, about 215 changes). Replay with `tools/replay.py labor` and generate Lean with `tools/gen_lean.py labor`, so the kernel proves the replay from 1974 to the last version of this period.

## Context

- Read the outcomes of `labor-survey` and `labor-base` first, including the reviewer's note added to the labor-base outcome. Format: `contracts/edit-format.md`, full text only. Model: `data/civil/edits/`, `data/family/edits/`, `tests/test_family_edits.py`.
- Fix the list before writing edits. Record every change to `amendments.json` and why in `outcome.md`:
  - Drop `pd570a`. `labor-base` folded it into the base, as the Family Code base folds in EO 227. Say so in `instrument.json`'s `base` if it does not already, and keep its `data/dates-check.json` entry consistent (the dates test must still pass).
  - Five ids that later laws touch exist in the base under another id: 21 (`35-a`), 22 (`33`), 94 (`209-y`), 172 (`167-b`), 247 (`249-a`). Map those changes onto the base id. Where the edit format needs the article to move to its pre-2015 id, model that as the format allows (repeal plus insert with the same words, or the format's own move, if any) and say which.
  - The other 20 base-missing ids that a law "amends" first are inserts in effect; set the action to `insert` where the law's text creates the article.
  - The 72 legacy 1974 ids with no later counterpart must leave the text when the law that replaced them takes effect (PD 626 rewrote Book IV Title II; PD 850 and others reorganised). Add `repeal` entries with evidence. A legacy id with no law that removed it stays, and is listed in `outcome.md` as a lead for `labor-refs`.
  - RA 10396's insert of 228 clashes with a base id. Resolve the id (for `labor-edits-b` to apply) and record it.
- Laws effective on the same day (PD 1691, PD 1692, PD 1693, BP 70 on 1980-05-01; PD 1367 and PD 1368 on 1978-05-01) need an order. Use the order the replay tool takes and check no two touch the same article that day, or explain.
- The edits for 1986-10-13 onward are `labor-edits-b`. Leave `amendments.json` entries for those laws in place but replayable; `tests/test_instrument.py` keeps `labor` skipped until `labor-edits-b` lands, if the replay needs every law's edits.
- Keep each generated module near 1 GB peak RSS or less, and report CPU and RSS per module that changed.

## Acceptance

- [ ] `amendments.json` validates, and every change on it applies to an id that exists (or is created) at that date.
- [ ] Every law from PD 626 to PD 2018 has its edits, and the replay writes every version of this period.
- [ ] A Lean test proves the replay of this period. A pytest checks the replay against the edits.
- [ ] Every change to the list, and every legacy id left in the text, is in `outcome.md` with the reason.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
