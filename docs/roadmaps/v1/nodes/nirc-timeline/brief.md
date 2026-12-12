---
id: nirc-timeline
title: NIRC history findings
status: done
priority: should
type: feature
milestone: tax
size: M
risk: low
added: 2026-12-13
spent: 195000  # worker 139k incl. rebase and fix round, review 56k
verify: lake build PhLaw.Findings.NircHistory && uv run pytest -q tests/test_findings.py
owns:
  - PhLaw/Findings/NircHistory.lean
  - data/findings/nirc-history.json
shared:
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
depends_on:
  - on: nirc-history
    kind: hard
    why: findings count over the replayed history
---

# NIRC history findings

## Goal

Timeline findings over the NIRC's 32 versions, proved in Lean like the RPC's `history` findings: which sections changed most often, which laws changed the most sections, sections never amended since 1997, sections repealed or inserted and by whom, and sections a later law restored or changed back. Results in `data/findings/nirc-history.json` (category `history`, proof `lean`) with `PhLaw/Findings/NircHistory.lean`.

## Context

- `PhLaw/Findings/History.lean` and `data/findings/history.json` do this for the RPC. Reuse its approach, not its code paths: the NIRC namespace is `PhLaw.nirc` (generated in `PhLaw/Nirc.lean`).
- `data/nirc/amendments.json` lists the laws and their changes. RA 11346 and RA 11467 share the 2020-01-01 version.
- Known shape: TRAIN (RA 10963), CREATE (RA 11534) and the 2024 to 2026 laws touch many sections; CREATE re-sectioned Titles XIII and XIV.

## Acceptance

- [ ] At least five history findings, each a theorem that proves more than a quote (counts, maxima, "only one", "never changed since"), checked with `decide +kernel` or a proof, never `native_decide`.
- [ ] Each statement says what is counted and on which dates.
- [ ] `uv run python tools/audit_axioms.py` and `uv run python tools/readme.py` rerun. Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`.

## Sizing

M: one Lean module of counts over the generated history, one JSON file.

## Notes for the worker

- Kernel reduction over the whole NIRC history can be slow. Measure one theorem first; if it is too slow, prove facts per section or per law.
- `PhLaw.lean`, `Audit.lean`, `README.md` and `FINDINGS.md` are generated. On a conflict, rerun the generator.
- Never bypass the commit hooks.
