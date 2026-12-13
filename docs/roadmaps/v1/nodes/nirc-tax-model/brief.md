---
id: nirc-tax-model
title: Income tax schedules as Lean functions
status: done
priority: should
type: feature
milestone: tax
size: M
risk: low
added: 2026-12-12
spent: 230000
verify: lake build PhLaw.Nirc.IncomeTax PhLaw.Findings.NircTax && uv run pytest -q tests/test_findings.py
owns:
  - PhLaw/Nirc/IncomeTax.lean
  - PhLaw/Findings/NircTax.lean
  - data/findings/nirc-tax.json
  - PhLawTest/IncomeTax.lean
shared:
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
provides: [tax-model]
depends_on:
  - on: nirc-typos
    kind: hard
    why: nirc-typos settles whether the Sec. 24 table rows are the law's print or Lawphil slips, which the model cites
---

# Income tax schedules as Lean functions

## Goal

Build the `tax-model` contract: the six Sec. 24(A)(2) schedules as data in `PhLaw/Nirc/IncomeTax.lean`, `tax` and `scheduleFor`, each row checked against its version's text, the `covers`, `continuous` and `monotone` theorems per schedule, and the comparison findings in `data/findings/nirc-tax.json`.

## Context

- Contract: `contracts/tax-model.md` (public, approved by the user before this node starts).
- Text: `nirc.sec24` in the versions dated 1998-01-01 (s1998 to s2000), 2008-06-17 (s2008) and 2018-01-01 (s2018, s2023). Check which later versions still print the same table.
- `nirc-typos` outcome: which slips in Sec. 24 (the "P5000,000" row, the "₱5,000,000" row) are the law's and which were fixed in the data.
- Style: `PhLaw/Penalty/` (tables as reducible data, each cited).

## Acceptance

- [ ] The interface of `contracts/tax-model.md`, names as written.
- [ ] `monotone` is proved for all incomes, not checked on samples. No `native_decide`.
- [ ] `PhLawTest/IncomeTax.lean` checks a few known values (for example `tax s2023 1_000_000 = some 15_250_000`).
- [ ] The comparison findings are theorems (proof `lean`), and give exact crossover incomes.
- [ ] `uv run python tools/audit_axioms.py` and `uv run python tools/readme.py` rerun. Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`.

## Sizing

M: one model module, one findings module, one test file.

## Notes for the worker

- A general lemma (sorted rows, continuity at the edges, rates at least 0) gives `monotone` for every schedule; prove it once with `omega`.
- If the contract is wrong, write `contracts/tax-model.change-request.md`. The design is public, so a change goes back to the user.
- Never bypass the commit hooks.
