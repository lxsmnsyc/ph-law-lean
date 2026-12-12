---
id: nirc-post2021
title: Add RA 12001 and check the post-2021 slip leads
status: done
priority: should
type: fix
milestone: tax
size: M
risk: medium
added: 2026-12-13
spent: 464000  # worker 281k incl. fix round, review 183k
verify: uv run pytest -q tests/test_instrument.py tests/test_nirc_survey.py tests/test_nirc_compare.py tests/test_nirc_merge.py
owns:
  - data/nirc/amendments.json
  - data/nirc/printed/**
  - data/nirc/edits/**
  - data/nirc/sources/**
  - data/nirc/versions/**
  - data/nirc/corrections.json
  - data/nirc/compare.json
  - data/findings/nirc-typos.json
  - PhLaw/Findings/NircTypos.lean
  - PhLaw/Nirc/**
  - PhLaw/Nirc.lean
  - tools/extract_nirc_c.py
  - tools/merge_nirc.py
  - tests/test_nirc_survey.py
  - tests/test_nirc_edits_c.py
shared:
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
depends_on:
  - on: nirc-edition-check
    kind: hard
    why: its outcome lists the slip leads and the missing law, and it owns compare.json until it lands
---

# Add RA 12001 and check the post-2021 slip leads

## Goal

Two gaps that `nirc-edition-check` found, compared with the AAC edition (current to 2026-08-01):

1. RA 12001 (Real Property Valuation and Assessment Reform Act, 2024) is not in `data/nirc/amendments.json`. Its Sec. 38 expressly repeals NIRC Sec. 6(E) and modifies other provisions. Add it, with an edit for each section whose text it changes, and rerun the pipeline.
2. About 45 sections changed by laws after 2021 hold one-word slips that the saved Lawphil pages print and the edition spells right ("Ju.ne 303", "2024" for 2034, "slaes"). Check each against a scan of the law (rule R1 in `nirc-typos/outcome.md`): a confirmed Lawphil slip is fixed in the data with the scan saved; a slip the scan also prints is a typo finding added to `data/findings/nirc-typos.json`.

## Context

- Leads: `nodes/nirc-edition-check/outcome.md` (the list of `law` sections of post-2021 laws, the RA 12001 and RA 12312 notes).
- How scans were found before: `nodes/nirc-typos/outcome.md` (Lawphil `pdf/` links, House and Senate pages, ADB copies).
- RA 12312 repeals RA 11590 as a whole. The `amendment-list` contract does not list a repeal of an amending law with no express revival, so Sec. 125-A keeps its text; `nirc-refs` reports it as a fossil. Do not add RA 12312.
- A modification that changes how a section applies without changing its words is not an edit. Read RA 12001 Sec. 38 and add edits only for text it repeals or rewrites. Record the rest in `outcome.md`.
- Pipeline: extractor, `tools/merge_nirc.py`, `tools/replay.py nirc`, `tools/gen_lean.py nirc`, `tools/compare_nirc.py`, `lake build`. Each has `--check` except replay.

## Acceptance

- [ ] RA 12001 is in `amendments.json` with its date and changes, its page saved with `SHA256SUMS`, its edits applied; `PhLaw.nirc.replay_ok`, `history_ok` and `listed_ok` hold.
- [ ] Every post-2021 slip lead is a data fix with a saved scan, a typo finding, or listed in `outcome.md` with the reason (for example no scan found).
- [ ] `compare.json` regenerated; the Sec. 6 entry and the fixed sections change as expected.
- [ ] `uv run python tools/audit_axioms.py` and `uv run python tools/readme.py` rerun. Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`.

## Sizing

M: one law through an existing pipeline, plus a batch of second-copy checks like `nirc-typos`.

## Notes for the worker

- Findings in `PhLaw/Findings/NircRefs.lean`, `NircHistory.lean` and `NircTypos.lean` cite NIRC text and count versions. A new law changes the history counts in `NircHistory.lean` (laws, versions per law, section 6). Fix those theorems and their statements in `data/findings/nirc-history.json` as a deviation, and say so in the outcome.
- Never bypass the commit hooks.
