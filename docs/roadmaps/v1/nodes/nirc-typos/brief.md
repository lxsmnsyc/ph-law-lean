---
id: nirc-typos
title: NIRC typo findings, with second-copy checks
status: done
priority: should
type: feature
milestone: tax
size: M
risk: medium
added: 2026-12-13
spent: 436000  # worker 340k incl. fix round, review 96k
verify: lake build PhLaw.Findings.NircTypos && uv run pytest -q tests/test_findings.py tests/test_nirc_merge.py tests/test_nirc_compare.py
owns:
  - PhLaw/Findings/NircTypos.lean
  - data/findings/nirc-typos.json
  - data/nirc/printed/**
  - data/nirc/edits/**
  - data/nirc/sources/**
  - data/nirc/versions/**
  - data/nirc/corrections.json
  - data/nirc/compare.json
  - PhLaw/Nirc/**
  - PhLaw/Nirc.lean
  - tools/extract_nirc_a.py
  - tools/extract_nirc_b.py
  - tools/extract_nirc_c.py
shared:
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
depends_on:
  - on: nirc-history
    kind: hard
    why: findings cite the replayed text that the story landed
---

# NIRC typo findings, with second-copy checks

## Goal

Turn the typo leads that the NIRC history nodes kept as printed into findings in `data/findings/nirc-typos.json`, each quote a dated `cite` in `PhLaw/Findings/NircTypos.lean`. Before a lead becomes a finding, check it against a second copy (E-Library `elibrary.judiciary.gov.ph`; the Official Gazette returns 403 to `curl`, try the browser). A lead the second copy shows to be a slip of the Lawphil page, not of the law, is fixed in the data instead (rule R1 below) and is not a finding.

## Context

- Leads, with the law that printed each: the "Leads for nirc-findings" sections of the archived outcomes, `git show 3ba0589^:docs/roadmaps/v1/nodes/<id>/outcome.md` for `nirc-edits-a`, `nirc-edits-b`, `nirc-edits-c`, `nirc-merge`, `nirc-replay`. Take only typos and misprinted labels here: wrong figures beside words ("Fifty-two pesos (P59.00)"), digit and punctuation slips ("P5000,000", "(P100.000.00)", "(] 80) days", "(B1R)"), heading slips ("Manufactures Oils", "Use of Lease", lower-case headings), misprinted labels (`(C)` for (CC), duplicate `(M)` in Sec. 34, `(a)` for (A)), the RA 10963 Sec. 181 page printing "Sec. 180", and the Sec. 84 table "550,000".
- New lead: RA 10963 Sec. 24(A)(2)(a), the 2018 to 2022 table, has a row "Over ₱2,000,000 but not over ₱5,000,000" and the next row "Over ₱8,000,000", so incomes from 5,000,000 to 8,000,000 have no row. Check it first: `nirc-tax-model` models this table.
- Lost words: RA 10963 Sec. 24(A)(2)(b) prints "holiday pay, pay received by" (the words "overtime pay, night shift differential pay and hazard pay" are missing). Same check.
- Leads about references, renumbering, dropped paragraphs and the Constitution belong to `nirc-refs`. Skip them.
- R1 (from `nirc-edits-a` review): a correction fixes a transcription error only. A change to numbers, punctuation, headings, capitals, or an added or removed word needs a second copy that prints the corrected form. Then the correction goes into the extractor's correction list with a `source`, the second copy is saved in `data/nirc/sources/` with `SHA256SUMS`, and the pipeline is rerun. Without that confirmation the printed form stays, and it is a typo finding of the law.
- Pipeline after a data fix: `uv run python tools/extract_nirc_<era>.py`, `tools/merge_nirc.py`, `tools/replay.py nirc`, `tools/gen_lean.py nirc`, `tools/compare_nirc.py`, then `lake build`. Each has `--check`.

## Acceptance

- [ ] Every typo lead above is either a finding (category `typo`, proof `read`, quotes cited at the date of the version that holds the slip), a data fix with a saved second copy, or listed as rejected in `outcome.md` with the reason.
- [ ] Each finding's statement says which copies print the slip ("Lawphil and the E-Library copy both print ...").
- [ ] `uv run python tools/audit_axioms.py` and `uv run python tools/readme.py` rerun, so `Audit.lean`, `README.md` and `FINDINGS.md` list the new names.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`.

## Sizing

M: one Lean module and one JSON file, plus a few data fixes through an existing pipeline.

## Notes for the worker

- The text in force holds the law's own slips, so cite the slip at a date where it is in force. A slip a later law replaced is cited at its own version's date.
- A data fix changes `data/nirc/versions/` and the generated Lean. Other findings modules cite that text; run the full `lake build` after a fix.
- `PhLaw.lean`, `Audit.lean`, `README.md` and `FINDINGS.md` are generated. On a conflict, rerun the generator.
- Never bypass the commit hooks.
