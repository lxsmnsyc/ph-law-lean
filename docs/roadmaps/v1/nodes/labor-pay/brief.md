---
id: labor-pay
title: Labor standards pay rules as Lean functions
status: done
spent: 200953
priority: should
type: feature
milestone: labor
size: M
risk: low
added: 2026-12-14
verify: lake build PhLaw.Labor.Pay PhLawTest.LaborPay
owns:
  - PhLaw/Labor/Pay.lean
  - PhLawTest/LaborPay.lean
  - data/findings/labor-pay.json
  - PhLaw/Findings/LaborPay.lean
shared:
  - PhLaw.lean
  - Audit.lean
  - tools/audit_axioms.py
  - README.md
  - FINDINGS.md
depends_on:
  - on: labor-edits-b
    kind: hard
    why: cites today's text
  - on: labor-renumber
    kind: hard
    why: one node at a time
---

# Labor standards pay rules as Lean functions

## Goal

Model the Labor Code's pay rules as computable Lean functions with proved properties, cited to today's text: overtime (Art. 87), night shift differential (Art. 86), holiday pay (Art. 94), service incentive leave (Art. 95), separation pay (Arts. 298 and 299 in the new numbering, 283 and 284 in the old) and retirement pay (Art. 302, old 287, as amended by RA 7641, with its "one-half month salary" of 22.5 days). Build `contracts/labor-pay-model.md` exactly. Findings the model exposes go in `data/findings/labor-pay.json`.

## Acceptance

- [ ] The contract's Interface, examples and theorems, with `cite`s on 2019-10-01.
- [ ] Findings follow `finding-format`.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- `PhLaw/Labor/` holds generated modules; check `tools/gen_lean.py labor --check` stays clean with `Pay.lean` there, or report it.
- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
