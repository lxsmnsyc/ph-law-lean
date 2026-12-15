---
id: lgc-tax
title: Local tax limits as Lean functions, against the NIRC and the Constitution
status: active
priority: should
type: feature
milestone: local-gov
size: M
risk: medium
added: 2026-12-15
verify: uv run pytest -q tests/test_findings.py
owns:
  - PhLaw/Lgc/Tax.lean
  - PhLawTest/LgcTax.lean
  - data/findings/lgc-tax.json
  - PhLaw/Findings/LgcTax.lean
shared:
  - PhLaw.lean
  - Audit.lean
  - README.md
  - FINDINGS.md
  - tools/audit_axioms.py
  - tools/gen_lean.py
depends_on:
  - on: lgc-refs
    kind: hard
    why: one node at a time; and the texts its cites quote
---

# Local tax limits as Lean functions, against the NIRC and the Constitution

## Goal

Model the Code's local tax limits as computable Lean functions over today's text, with proved properties, and prove where they meet the NIRC (`PhLaw.nirc`, `PhLaw/Nirc/` tax model) and the Constitution's grant of taxing power (Art. X Sec. 5, `PhLaw.const`).

## Context

- Interface: `contracts/lgc-tax-model.md` (public; the orchestrator drafts it before this node starts). Build exactly that interface.
- Book II: Sec. 130 (fundamental principles), Sec. 133 (common limitations, including the bar on taxes the NIRC levies), Secs. 135 to 143 (provincial and municipal taxes, rate caps, the graduated business tax schedules), Sec. 151 (cities may exceed by 50%), Sec. 191 (adjustment of rates once every five years, not more than 10%), real property tax Secs. 232 to 235 and assessment levels Sec. 218, and the share in national taxes Sec. 284.
- Lead: RA 11032 Sec. 11 (new RA 9485 Sec. 11) says RA 7160 "Article IV, Section 152(c) is hereby amended accordingly" without restating it; the Code's Sec. 152(c) text is unchanged. Record what each text says as a finding.
- Every number is tied by `cite` to today's text. Where two sections give different answers, model both and record a finding. No case law (Mandanas and other rulings are out).

## Acceptance

- [ ] Every function in the contract exists, each with `cite`s.
- [ ] Findings in `data/findings/lgc-tax.json` follow `finding-format`, each proved in `PhLaw/Findings/LgcTax.lean`.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
