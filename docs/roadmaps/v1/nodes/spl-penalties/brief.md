---
id: spl-penalties
title: Special penal law penalties as Lean data, against the RPC scale and the ISL
status: done
spent: 429894
priority: should
type: feature
milestone: special-penal
size: M
risk: medium
added: 2026-12-15
verify: uv run pytest -q tests/test_findings.py
owns:
  - PhLaw/Spl/**
  - PhLaw/Spl.lean
  - PhLawTest/SplPenalties.lean
  - data/findings/spl-penalties.json
  - PhLaw/Findings/SplPenalties.lean
shared:
  - PhLaw.lean
  - Audit.lean
  - README.md
  - FINDINGS.md
  - tools/audit_axioms.py
depends_on:
  - on: spl-refs
    kind: hard
    why: one node at a time; and the texts its cites quote
---

# Special penal law penalties as Lean data, against the RPC scale and the ISL

## Goal

Model the penalty clauses of the six special penal laws as Lean data, tied by `cite` to their text, and prove where they meet the RPC penalty scale (`PhLaw/Penalty/`) and the Indeterminate Sentence Law (`PhLaw.act4103`, `PhLaw/Isl.lean`).

## Context

- Interface: `contracts/spl-penalty-model.md` (public; the orchestrator drafts it before this node starts). Build exactly that interface.
- Two kinds of penalty clause: those written in RPC terms (PD 1612's *prisión mayor* and others, RA 10175 Sec. 6's "one degree higher", RA 9262's *prisión correccional* and others) and those written in years and pesos (RA 9165, BP 22, RA 3019). Model both; RPC terms map to `PhLaw.Penalty`.
- Act No. 4103 Sec. 1 gives two rules: one for offenses under the RPC, one for offenses under special laws. Which rule applies to a special law that uses RPC penalty names is a reading question: model both and record a finding; do not use case law.
- RA 10951 (2017) adjusted the RPC's peso amounts and value brackets. PD 1612 and others tie penalties to the value of property; findings compare those brackets with the RPC's after RA 10951.
- Read the outcomes of `spl-text` and `spl-refs`. Lead from the spl-refs review: RA 11930 Sec. 44 also repealed RA 9775, yet RA 10175 Secs. 4(c)(2) and 8 still name RA 9775 for the penalty of child pornography: a penalty clause that points at a repealed law is a finding here.
- RA 9346 bars death. RA 9165's death penalties are a finding through `PhLaw.ra9346`.

## Acceptance

- [ ] Every penalty clause of the six laws today is modeled, each with a `cite`.
- [ ] Findings in `data/findings/spl-penalties.json` follow `finding-format`, each proved in `PhLaw/Findings/SplPenalties.lean`.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
