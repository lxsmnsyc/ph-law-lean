---
id: lgc-edits
title: Local Government Code edits and the replayed history
status: done
spent: 313308
priority: should
type: feature
milestone: local-gov
size: L
risk: medium
added: 2026-12-15
verify: uv run pytest -q tests/test_lgc_edits.py && uv run python tools/gen_lean.py lgc --check
owns:
  - data/lgc/edits/**
  - data/lgc/printed/**
  - data/lgc/versions/**
  - tests/test_lgc_edits.py
  - PhLawTest/LgcEdits.lean
shared:
  - data/lgc/amendments.json
  - data/lgc/sources/**
  - data/lgc/instrument.json
  - data/lgc/corrections.json
  - data/dates-check.json
  - PhLaw/Lgc.lean
  - PhLaw/Lgc/**
  - PhLaw.lean
  - Audit.lean
  - README.md
  - tests/test_lgc_survey.py
  - tests/test_lgc_base.py
depends_on:
  - on: lgc-base
    kind: hard
    why: the base text the edits apply to
---

# Local Government Code edits and the replayed history

## Goal

Write the edits of every law in `data/lgc/amendments.json`, replay them, and generate the history, so `PhLaw.lgc.replay_ok`, `history_ok` and `listed_ok` prove today's text.

## Context

- Formats: `contracts/edit-format.md`; partial amendments (`x x x`) go in `data/lgc/printed/` as evidence and are filled to full text in `data/lgc/edits/` from the version before, as `nirc-merge` and `spl-text` did. Read the outcomes of `lgc-survey` and `lgc-base`, and the archived `labor-edits-a`/`labor-edits-b` outcomes.
- An amending law that changes only part of a section (one paragraph, one item) still produces a full-text edit of that section. A slip in an amending law's own text is recorded in that edit file's corrections only with two other copies of the same sentence.
- Orchestrator decisions after the survey review:
  - RA 11032 (Ease of Doing Business) says "Section 152(c) is hereby amended accordingly" without restating the text. There is no new text to replay, and writing one would invent it. Remove the `ra11032` entry from `data/lgc/amendments.json` and its expectations from `tests/test_lgc_survey.py`, keep its saved pages, and say so in `outcome.md`; `lgc-tax` records it as a finding.
  - RA 11054 (Bangsamoro Organic Law) amends Secs. 25, 129, 289, 290, 297 and 442 only where inconsistent: implied, left out, as the survey did.
  - RA 11683's effective date is its approval date (no publication found); keep the `missing` dates-check entry.
- From `lgc-base`: `gen_lean.py lgc --check` needs the edits. Remove the TEMPORARY test `test_base_lean_modules_are_the_generated_base_text` in `tests/test_lgc_base.py` and the `lgc` skip in `tests/test_instrument.py` (both marked). Check RA 8553's Sec. 41(b) edit against the Act's own wording.
- Fix the amendment list where reading the laws shows an error (a missed section, a wrong action), and say so in `outcome.md`.
- Keep every module near 1 GB peak RSS; the `Edits` module may need splitting (see how `PhLaw/Labor/` and `tools/gen_lean.py` chunk edits).

## Acceptance

- [ ] Every law in `amendments.json` has its edits; `tests/test_lgc_edits.py` checks each edit's new text is printed in the amending law.
- [ ] `lake build` proves `replay_ok`, `history_ok` and `listed_ok` for `lgc`; `PhLawTest/LgcEdits.lean` cites amended sections at today's date.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
