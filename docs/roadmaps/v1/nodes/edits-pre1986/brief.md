---
id: edits-pre1986
title: Extract edits, laws effective before 1986-02-25 (Acts, CAs, RAs, PDs, BPs)
status: active
priority: must
type: feature
milestone: v1
size: M
risk: medium
verify: uv run pytest -q tests/test_edit_format.py
owns: [tools/extract_pre1986.py, data/rpc/edits/pre/**]
depends_on:
  - on: amendments-survey
    kind: hard
    why: needs the frozen list of laws to extract
---

# Extract edits, laws effective before 1986-02-25 (Acts, CAs, RAs, PDs, BPs)

## Goal

For each law in `data/rpc/amendments.json` effective before 1986-02-25 (Acts, CAs, RAs, PDs, BPs), write `data/rpc/edits/pre/<law id>.json` in the `edit-format` contract.

## Acceptance

- [ ] One file per law in range. `tests/test_edit_format.py` passes on them.
- [ ] Each `replace` and `insert` text is copied from the law's own "to read as follows" text, with OCR fixes listed in the file's `corrections` field.
- [ ] `outcome.md` lists laws whose edits needed judgment (partial word changes, unclear article numbers).

## Sizing

M: many laws, but each is a short extraction with one pattern.

## Notes for the worker

- Only write files for laws in your date range, under `data/rpc/edits/pre/`.
