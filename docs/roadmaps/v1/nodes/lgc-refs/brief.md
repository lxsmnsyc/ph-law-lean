---
id: lgc-refs
title: Local Government Code references, fossils and typo findings
status: todo
priority: should
type: feature
milestone: local-gov
size: M
risk: low
added: 2026-12-15
verify: uv run pytest -q tests/test_refs_check.py tests/test_numbering.py tests/test_findings.py
owns:
  - data/findings/lgc-refs.json
  - PhLaw/Findings/LgcRefs.lean
  - data/findings/lgc-typos.json
  - PhLaw/Findings/LgcTypos.lean
shared:
  - data/refs/**
  - PhLaw/Refs/**
  - PhLaw/Numbering/**
  - tools/gen_refs.py
  - tools/gen_numbering.py
  - tests/test_refs_check.py
  - tests/test_numbering.py
  - data/findings/refs-check.json
  - data/lgc/corrections.json
  - data/lgc/edits/**
  - data/lgc/versions/**
  - data/lgc/sources/**
  - PhLaw/Lgc/**
  - tools/parse_lgc.py
  - tests/test_lgc_survey.py
  - tests/test_lgc_base.py
  - tests/test_lgc_edits.py
  - PhLaw.lean
  - Audit.lean
  - README.md
  - FINDINGS.md
  - tools/audit_axioms.py
depends_on:
  - on: lgc-edits
    kind: hard
    why: the replayed history
---

# Local Government Code references, fossils and typo findings

## Goal

Add the Code to the reference and numbering checks, and record findings about its references and its printed text.

## Context

- Follow `labor-refs`, `labor-typos` and `spl-refs` as built (outcomes archived or under `nodes/`). Use `PhLaw/Kernel/Ref.lean`, `PhLaw/Kernel/Numbering.lean`, `tools/gen_refs.py`, `tools/gen_numbering.py`.
- References: sections of the Code, NIRC sections (Book II's local taxes name the NIRC), Constitution articles (Art. X), and repealed laws such as BP 337 (the 1983 Local Government Code) and PD 231 (the Local Tax Code), which Sec. 534 repealed. A reference by a law in force to a repealed law is a fossil finding.
- Typos: correct in `data/lgc/corrections.json` only with two other copies of the same sentence; otherwise a finding naming the copies. Cite only saved copies.
- Leads from `lgc-base`'s review: Sec. 143's figures differ between copies (E-Library "302.00", Lawphil "202.00"; Lawphil "19,000.00" and "6,000,000.00" where E-Library and Chan Robles print "19,800.00" and "6,500,000.00"); Sec. 472 "Title Two under Book II"; the E-Library page carries later amendments and edited wording in Secs. 468 to 490 (record which copy is consolidated).
- No case law. Lean findings are theorems or `cite`s; Read findings quote text a `cite` checks.

## Acceptance

- [ ] Every reference resolves or has a finding.
- [ ] Findings in `data/findings/lgc-refs.json` and `lgc-typos.json` follow `finding-format`, with Lean backing.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
