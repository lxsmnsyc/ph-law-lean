---
id: nirc-replay
title: Replay the NIRC history and compare with a consolidated text
status: done
spent: 715000
priority: should
type: feature
milestone: tax
size: L
risk: medium
gate: true
added: 2026-12-12
story: nirc-history
owns:
  - data/nirc/versions/**
  - data/nirc/instrument.json
  - data/nirc/amendments.json
  - data/nirc/compare.json
  - data/nirc/sources/consolidated/**
  - PhLaw/Nirc/**
  - PhLaw/Nirc.lean
  - PhLaw.lean
  - tools/compare_nirc.py
  - tests/test_nirc_compare.py
  - tests/test_nirc_survey.py
verify: uv run pytest -q tests/test_instrument.py tests/test_nirc_compare.py
depends_on:
  - on: nirc-merge
    kind: hard
    why: replays the full-text edits it writes
---

# Replay the NIRC history and compare with a consolidated text

## Goal

Run the NIRC history through the pipeline (contract `instrument-layout` v3) and check today's text against an unofficial consolidated edition.

1. `uv run python tools/replay.py nirc` writes `data/nirc/versions/<date>.json`, one per amending law's date (32 laws). `uv run python tools/gen_lean.py nirc` writes `PhLaw/Nirc/**`, so `PhLaw.nirc.replay_ok`, `history_ok` and `listed_ok` hold. Then `python3 tools/gen_root.py`.
2. Settle the open structure items below, each in data, with the reason in `log.md`.
3. Write `tools/compare_nirc.py`, its own tool modeled on `tools/compare.py` (rpc; copy no code across nodes if it is simpler to write fresh). Compare today's replayed text with a consolidated edition saved under `data/nirc/sources/consolidated/` with `SHA256SUMS` (the BIR's annotated NIRC at bir.gov.ph, or the E-Library or another consolidated copy if the BIR page cannot be fetched). Write `data/nirc/compare.json`: one entry per section whose words differ, with both texts and a cause (`edition` for an error of the edition, `merge` for a fill that `nirc-merge` decided, `law` for a typo kept as printed, `extract` for our error, `unknown`).
4. Fix every `extract` cause in the owning data (`data/nirc/printed/`, `data/nirc/printed/merge.json`) only by rerunning the tools; if a fix needs a change to `printed/` or `merge.json`, make it minimal, rerun `tools/merge_nirc.py`, and record it under Deviations.

## Open structure items

- CREATE (RA 11534) renumbers old Secs. 291 and 292. Default: they become Secs. 312 and 313, modeled as the survey models a renumbering. `instrument.json` group Title14 widens to cover 291 to 313. The user confirms or changes this at the gate.
- RA 11256: its effective date may be 2019-07-02 instead of 2019-03-29. Read its effectivity clause and the publication date; fix `amendments.json` if needed.
- RA 11346 and RA 12253 rename chapters and titles. Group titles are not dated in the data. Leave them as they are and list them in the outcome as findings leads.

## Context

- `nodes/nirc-merge/outcome.md`: the merged edits, the judgement fills, leads.
- `nodes/nirc-survey/outcome.md`, `nodes/nirc-base/outcome.md`.
- How rpc did it: `tools/replay.py`, `tools/gen_lean.py`, `tools/compare.py`, `data/rpc/compare.json`.
- The kernel replay check got slow for long laws in rpc (RA 10951, 97 edits). If `decide +kernel` is too slow for nirc, use the witness approach rpc's gen_lean already uses; do not change `PhLaw/Kernel/`.

## Acceptance

- [ ] `tools/replay.py nirc` and `tools/gen_lean.py nirc --check` pass; one version file per date.
- [ ] `PhLaw.nirc.replay_ok`, `history_ok` and `listed_ok` hold; `lake build` passes.
- [ ] `tests/test_instrument.py` passes for every instrument, nirc included.
- [ ] `data/nirc/compare.json` lists every differing section with a cause; no `extract` cause is left. `tests/test_nirc_compare.py` checks the file's shape, that the saved edition matches `SHA256SUMS`, and that rerunning the tool rewrites the file byte for byte.
- [ ] Full check on the branch: `lake build && uv run pytest -q && bash tools/audit.sh`.
- [ ] Outcome lists for the gate: the 291/292 decision, every `unknown` and `merge` difference, and the count per cause.

## Notes for the worker

- Work on the story branch: `git reset --hard feat/nirc-history`, branch `feat/nirc-replay`.
- Keep the law's own typos as printed. A difference caused by one is `law`, not a fix.
- The full pytest is slow (about 10 minutes); run it in two halves if a single run is cut off.
- Add `nirc` to the instrument list in the repo `CLAUDE.md` if it is missing (one line; record it under Deviations).

## Gate decisions (2026-12-12, by the orchestrator; the user leaves legal data choices to it)

- CREATE old Secs. 291 and 292 become Secs. 312 and 313 with their 1997 text; Lean groups Title13 = 291 to 311, Title14 = 312 to 313.
- RA 11256 stays effective 2019-03-29: the publication date is not in any reachable source and no section text depends on it.
- The comparison covers the text up to 2021-12-10 (2022 FAOLEX copy of the BIR edition). Checking later sections is parked as `nirc-edition-check`.
