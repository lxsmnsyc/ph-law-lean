---
id: labor-edits-b
title: Labor Code edits, 1986 to today, and the replayed history
status: done
spent: 892866
priority: should
type: feature
milestone: labor
size: L
risk: high
added: 2026-12-15
verify: uv run pytest -q tests/test_labor_edits.py tests/test_instrument.py && uv run tools/gen_lean.py labor --check
owns:
  - data/labor/edits/eo*.json
  - data/labor/edits/ra*.json
  - data/labor/text.json
shared:
  - data/labor/amendments.json
  - data/labor/versions/**
  - data/labor/corrections.json
  - data/labor/sources/SHA256SUMS
  - data/labor/sources/*
  - data/dates-check.json
  - tests/test_labor_edits.py
  - tests/test_labor_survey.py
  - tests/test_instrument.py
  - PhLawTest/LaborEdits.lean
  - PhLaw.lean
  - Audit.lean
  - PhLaw/Labor.lean
  - PhLaw/Labor/**
  - README.md
  - tools/readme.py
depends_on:
  - on: labor-edits-a
    kind: hard
    why: continues the replay from the last version of 1986
---

# Labor Code edits, 1986 to today, and the replayed history

## Goal

Write `data/labor/edits/<law>.json` for the 22 laws from EO 47 (1986-10-13) to RA 11360 (2019-10-01), plus EO 126 (below). Replay the whole list with the repo tools, `tools/replay.py labor` and `tools/gen_lean.py labor`, with no driver that trims the list, so the kernel proves the replay from 1974 to today. Compare today's text with Lawphil's consolidated copy and explain every difference.

## Context

- Read the `labor-edits-a` outcome first: the id map for this period (holiday pay 94, grievance 260, strikes 263 and others), RA 10396's Art. 228 (BP 130 repealed PD 850's text there; use `replace`), and the driver it used. Format: `contracts/edit-format.md`, full text. Model: `data/labor/edits/pd*.json`.
- Laws after 2015 (RA 10741, RA 10757, RA 10789, RA 11360) print DOLE's 2015 numbers. Map them to the pre-2015 ids by heading, as `amendment-list` v4 says, and say how in each entry's `evidence`.
- RA 10151 inserts the night-worker chapter as `155-A` to `155-H`; RA 10789's Art. 302-A is `287-A`. RA 10361 repeals and replaces Book III Chapter III (domestic workers); check its express repealing clause.
- Remove the `labor` skip from `tests/test_instrument.py` so `test_gen_lean_check_passes`, `test_committed_versions_equal_replay` and the others run for labor. Retire any scratch driver in the `labor-edits-a` node folder from the build path (leave it as history).
- Compare with `https://lawphil.net/statutes/presdecs/pd1974/pd_442_1974.html` (saved as `data/labor/sources/pd442.html`). Every difference is a missed law, a misprint, or an unclear amendment left as a lead for `labor-refs`, written in `outcome.md`.
- README: change the Labor Code row from "Base text of 1974 only" to the full history, and add a `labor-history` block rendered by `tools/readme.py`, like `family-history`.
- Keep each module near 1 GB peak RSS or less; report CPU and RSS for the replay root and any module that changed.

## Notes from labor-survey (decided 2026-12-14)

- EO 126 Sec. 19(c) changes the ECC's composition in Art. 176 without naming the article; the Lawphil page marks Art. 176 "as amended by Section 19 [c], Executive Order No. 126". Treat it as `176 amend` and add the entry to `data/labor/amendments.json` with that evidence.
- PD 1391 raises the NLRC from seven to ten members and names no article. It stays out of the edits as an implied change; `labor-refs` takes it as a lead.
- PD 570-A Sec. 18's repeal of old Art. 81 has no id in the pre-2015 numbering; settle it when the base is parsed.

## Acceptance

- [ ] Every law in `amendments.json` has its edits; `tools/replay.py labor` writes every version, and `tools/gen_lean.py labor --check` passes in pytest with no labor skip.
- [ ] A Lean test proves the replay from the 1974 base to today. Today's text read back from Lean equals the latest version JSON, byte for byte.
- [ ] Every difference from Lawphil's consolidated text is explained in `outcome.md`.
- [ ] README covers the Labor Code history.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. The full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
