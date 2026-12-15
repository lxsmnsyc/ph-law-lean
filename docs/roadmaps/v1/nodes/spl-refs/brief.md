---
id: spl-refs
title: Special penal law references, fossils and typo findings
status: done
spent: 417264
priority: should
type: feature
milestone: special-penal
size: M
risk: low
added: 2026-12-15
verify: uv run pytest -q tests/test_refs_check.py tests/test_numbering.py tests/test_findings.py
owns:
  - data/findings/spl-refs.json
  - PhLaw/Findings/SplRefs.lean
  - data/findings/spl-typos.json
  - PhLaw/Findings/SplTypos.lean
shared:
  - data/refs/**
  - PhLaw/Refs/**
  - PhLaw/Numbering/**
  - tools/gen_refs.py
  - tools/gen_numbering.py
  - tests/test_refs_check.py
  - tests/test_numbering.py
  - data/findings/refs-check.json
  - tests/test_spl_survey.py
  - tests/test_spl_text.py
  - data/ra9165/corrections.json
  - data/ra10175/corrections.json
  - data/bp22/corrections.json
  - data/ra3019/corrections.json
  - data/pd1612/corrections.json
  - data/ra9262/corrections.json
  - data/ra9165/versions/**
  - data/ra10175/versions/**
  - data/bp22/versions/**
  - data/ra3019/versions/**
  - data/pd1612/versions/**
  - data/ra9262/versions/**
  - PhLaw/Ra9165/**
  - PhLaw/Ra10175/**
  - PhLaw/Bp22/**
  - PhLaw/Ra3019/**
  - PhLaw/Pd1612/**
  - PhLaw/Ra9262/**
  - data/ra9165/sources/**
  - data/ra10175/sources/**
  - data/bp22/sources/**
  - data/ra3019/sources/**
  - data/pd1612/sources/**
  - data/ra9262/sources/**
  - PhLaw.lean
  - Audit.lean
  - README.md
  - FINDINGS.md
  - tools/audit_axioms.py
depends_on:
  - on: spl-text
    kind: hard
    why: the six instruments
---

# Special penal law references, fossils and typo findings

## Goal

Add the six special penal laws to the reference and numbering checks, and record findings about their references and their printed text.

## Context

- Follow `labor-refs` and `labor-typos` as built (archived outcomes: `git log --all --oneline -- docs/roadmaps/v1/nodes/labor-refs/outcome.md`). Use `PhLaw/Kernel/Ref.lean` and `PhLaw/Kernel/Numbering.lean` with `tools/gen_refs.py` and `tools/gen_numbering.py`.
- References to check: sections of the same law, RPC articles (each law's supplementary-application clause, and RPC penalty names), and references to repealed laws, such as RA 6425 (the Dangerous Drugs Act of 1972, repealed by RA 9165). A reference to a repealed law that a law still in force makes is a fossil finding.
- Typo findings: words that differ between copies of the same sentence. Correct in `data/<id>/corrections.json` only with two other copies of that sentence; otherwise record a finding that names the copies. Cite only saved copies.
- Read the outcomes of `spl-survey` and `spl-text` (in `docs/roadmaps/v1/nodes/`).
- Leads from earlier nodes:
  - RA 10175 Sec. 8 still names Sec. 4(c)(1), which RA 11930 repealed.
  - The E-Library copy of RA 9262 Sec. 39 lacks the Commission on Human Rights, which Lawphil prints.
  - RA 3019 Sec. 3 "haying" and "tendency" (a chanrobles copy confirmed both as slips; it was not kept).
  - RA 9262 Sec. 3 "rap,", RA 9165 Sec. 21 "Provider, further".
  - Lawphil drops words the E-Library prints (BP 22 Sec. 2 "five", RA 3019 Sec. 7 "first").
- `tests/test_spl_survey.py` allows only the laws' own pages under `data/<id>/sources/`. To keep a third copy (chanrobles, legaldex) for a typo check, widen that test to allow named extra copies; it is a shared path for this node.
- No case law. Every Lean finding is a theorem or a `cite`; every Read finding quotes text a `cite` checks (`contracts/finding-format.md`).

## Acceptance

- [ ] Every reference in the six laws resolves or has a finding.
- [ ] Findings in `data/findings/spl-refs.json` and `data/findings/spl-typos.json` follow `finding-format`, with Lean backing in `PhLaw/Findings/`.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
