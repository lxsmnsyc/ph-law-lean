---
id: nirc-refs
title: NIRC references, fossils and reading findings
status: done
priority: should
type: feature
milestone: tax
size: M
risk: low
added: 2026-12-13
spent: 365000  # worker 271k incl. rebase and fix round, review 94k
verify: lake build PhLaw.Findings.NircRefs && uv run pytest -q tests/test_findings.py
owns:
  - PhLaw/Findings/NircRefs.lean
  - data/findings/nirc-refs.json
shared:
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
depends_on:
  - on: nirc-history
    kind: hard
    why: findings read the replayed text and its history
---

# NIRC references, fossils and reading findings

## Goal

Findings on the NIRC as in force today (version 2026-04-09) in `data/findings/nirc-refs.json`, with `PhLaw/Findings/NircRefs.lean`: cross-references that point at a section that is repealed, absent, or was renumbered; fossils that amendments left behind; and wording that contradicts another rule in force or the Constitution's rule that taxation be uniform and equitable (Art. VI Sec. 28(1), `const` in this repo).

## Context

- References: a computed check is the strong form. A Lean function that finds "Section N" references in the text, and a theorem that lists the ones whose target is absent or repealed on a date, is a Lean finding. Known leads: CREATE moved old Secs. 291 and 292 to 312 and 313 (orchestrator decision); text that still says "Section 291" or "Section 292" may now point at the wrong section. Secs. 29, 35, 62 and 89 are repealed in the edition.
- Fossils: text an amendment left behind. Leads: RA 11590 (Sec. 125-A, offshore gaming) is repealed by RA 12312 but its text is still in the Code; renamed Titles and Chapters (RA 11346, RA 12253) whose old names stay in the group titles; RA 9238 Secs. 121 and 122.
- Reading leads from `nirc-merge` and `nirc-replay` (archived outcomes, `git show 3ba0589^:docs/roadmaps/v1/nodes/nirc-merge/outcome.md` and `.../nirc-replay/outcome.md`): RA 12253 Sec. 151-A(A) refers to rates for operations outside mineral reservations but prints no paragraph (2); RA 11467 Sec. 144 minors paragraph overlaps the kept minors paragraphs; RA 12066 Sec. 296 may keep a three-year review paragraph the law meant to drop; RA 12214 Sec. 25(A)(3); RA 9337 Secs. 111 and 117 dropped paragraphs; RA 11976 Sec. 34 lettering skips (L); RA 11976 Sec. 58(D) heading with no body.
- Typos and misprinted labels belong to `nirc-typos`. Skip them.
- The RPC modules `PhLaw/Findings/Fossils.lean` and `History.lean` show the style: helpers, then numbered sections of cites and theorems.

## Acceptance

- [ ] At least one computed reference finding (proof `lean`) over today's text, or `outcome.md` says why none holds.
- [ ] Each other finding has category `reference`, `fossil` or `contradiction`, its quotes as dated `cite`s, and one plain statement that describes the wording only (no case law, no claim about what a court would hold).
- [ ] Rejected leads are listed in `outcome.md` with the reason.
- [ ] `uv run python tools/audit_axioms.py` and `uv run python tools/readme.py` rerun. Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`.

## Sizing

M: one Lean module with one computed check, one JSON file.

## Notes for the worker

- `PhLaw.lean`, `Audit.lean`, `README.md` and `FINDINGS.md` are generated. On a conflict, rerun the generator.
- `nirc-typos` may correct a few Lawphil slips in the text while you work. Do not quote a known typo lead.
- Never bypass the commit hooks.
