---
id: nirc-base
title: Parse the 1997 NIRC text
status: done
priority: should
type: feature
milestone: tax
size: M
risk: medium
spent: 255000
added: 2026-12-12
verify: uv run pytest -q tests/test_nirc_base.py
owns:
  - data/nirc/instrument.json
  - data/nirc/versions/1998-01-01.json
  - data/nirc/corrections.json
  - tools/parse_nirc.py
  - tests/test_nirc_base.py
shared:
  - data/nirc/sources/SHA256SUMS
  - data/nirc/sources/ra8424.html
depends_on:
  - on: instrument-pipeline
    kind: contract
    via: instrument-layout
---

# Parse the 1997 NIRC text

## Goal

Parse the National Internal Revenue Code of 1997 (RA 8424) as enacted into `data/nirc/versions/<effective>.json`, and write `data/nirc/instrument.json` with its unit (`Section`), base law and module groups (one per Title, or per Chapter where a Title is large). After this node, `tools/gen_lean.py nirc` can generate the base text with no edits.

## Context

- Layout: `contracts/instrument-layout.md` (v2). Steps: "Adding a new instrument" in `nodes/instrument-pipeline/outcome.md`.
- Text format: `contracts/edit-format.md`. Tables (tax brackets) are one line per row, cells joined by ` | `, header first.
- Section ids as printed, with suffixes: `"24"`, `"148"`, `"22"`; inserted later sections such as `"24-A"` do not exist yet in the 1997 text.
- How rpc did it: `tools/parse_base.py` and `data/rpc/corrections.json` (OCR fixes with `from` and `to`, each `from` occurring once in the source).
- Source: https://lawphil.net/statutes/repacts/ra1997/ra_8424_1997.html. RA 8424 Sec. 291 sets its effectivity; the file date in `versions/` is that date (expected 1998-01-01; check it).

## Acceptance

- [ ] `data/nirc/versions/<effective>.json` holds every section of RA 8424 in order, with heading and text, and validates against `edit-format`.
- [ ] `data/nirc/instrument.json` validates; every section is in exactly one group, and each group is one contiguous run.
- [ ] `uv run python tools/gen_lean.py nirc` and `lake build` pass with the base text alone, and `cite` works on one section (a test in `tests/test_nirc_base.py` or a scratch check recorded in the outcome).
- [ ] Every OCR fix is in `data/nirc/corrections.json`.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: one parser and one data file. The NIRC has about 300 sections and many tables.

## Notes for the worker

- Do not write `data/nirc/text.json`.
- Change no code in `tools/replay.py`, `tools/gen_lean.py` or `PhLaw/Kernel/`. If the pipeline cannot take the NIRC as it is, write `contracts/instrument-layout.change-request.md`.
- `nirc-survey` writes to `data/nirc/sources/` at the same time. Save the base page with `uv run python tools/survey.py nirc fetch ra8424 <url>`.
