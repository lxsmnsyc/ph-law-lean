---
id: civil-refs
title: Civil Code references, fossils and reading findings
status: done
priority: should
type: feature
milestone: civil
size: M
risk: low
added: 2026-12-13
spent: 430000
verify: lake build PhLaw.Findings.CivilRefs && uv run pytest -q tests/test_findings.py
owns:
  - PhLaw/Findings/CivilRefs.lean
  - data/findings/civil-refs.json
shared:
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
depends_on:
  - on: civil-edits
    kind: hard
    why: findings read the replayed text and its history
---

# Civil Code references, fossils and reading findings

## Goal

Findings on the Civil Code as in force today (version 2018-08-17) in `data/findings/civil-refs.json`, with `PhLaw/Findings/CivilRefs.lean`: cross-references that point at a repealed article, fossils the repeals left behind, and wording that other laws changed without editing the text (implied repeals and suspensions).

## Context

- Format: `contracts/finding-format.md`. Style: `PhLaw/Findings/NircRefs.lean` (a computed reference check, then numbered sections of cites and theorems) and `data/findings/nirc-refs.json`.
- References: the strong form is computed. A Lean function finds "article N" / "articles N and M" references in today's text, and a theorem lists those whose target is repealed (Family Code, PD 603, RA 11057 repeals). Expect many in Books II to IV pointing at Book I family articles, and at Arts. 2093-2123 and 2140-2141.
- Leads, all in the outcomes: `nodes/civil-edits/outcome.md` ("Leads for civil-refs"), and the archived outcomes `git show 8ee5b81^:docs/roadmaps/v1/nodes/civil-survey/outcome.md` ("Implied repeals and suspensions") and the same path for `civil-base`. Main ones: Family Code vs Book I Titles VII, XII-XIV; RA 6809 age of majority vs "twenty-one years"; RA 9048 vs Arts. 376 and 412; Water Code Art. 100(a); Rent Control Act vs Art. 1673(1); RA 11057 Sec. 66(b) articles not repealed; Labor Code Art. 110 vs Art. 2244; Administrative Code Sec. 31 vs Art. 13; EO 200 and the kept second sentence of Art. 2; PD 1755 Art. 1146 Martial Law period; EO 209 Art. 254 "as amended".
- A law outside this repo cannot be `cite`d. Quote only the Civil Code side; name the other law and section in the statement. Such a finding is `proof: read`.
- Typo leads and the 1950 effectivity date belong to `civil-typos`. Skip them.

## Acceptance

- [ ] At least one computed reference finding (proof `lean`) over today's text, or `outcome.md` says why none holds.
- [ ] Each other finding has category `reference`, `fossil` or `contradiction`, its quotes as dated `cite`s, and one plain statement about the wording only (no case law, no claim about what a court would hold).
- [ ] Rejected leads are listed in `outcome.md` with the reason.
- [ ] `uv run python tools/audit_axioms.py` and `uv run python tools/readme.py` rerun. Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`.

## Sizing

M: one Lean module with one computed check, one JSON file.

## Notes for the worker

- `PhLaw.lean`, `Audit.lean`, `README.md` and `FINDINGS.md` are generated. On a conflict, rerun the generator.
- The machine has 8 GB of RAM. One `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
