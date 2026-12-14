---
id: labor-refs
title: Labor Code references, fossils and reading findings
status: done
spent: 410703
priority: should
type: feature
milestone: labor
size: M
risk: medium
added: 2026-12-14
verify: lake build PhLaw.Findings.LaborRefs PhLaw.Refs.Labor PhLaw.Numbering.Labor && uv run pytest -q tests/test_findings.py tests/test_refs_check.py tests/test_numbering.py
owns:
  - PhLaw/Findings/LaborRefs.lean
  - data/findings/labor-refs.json
shared:
  - tools/gen_refs.py
  - tools/gen_numbering.py
  - PhLaw/Refs/**
  - PhLaw/Numbering/**
  - PhLaw/Refs.lean
  - PhLaw/Numbering.lean
  - data/refs/**
  - tests/test_refs_check.py
  - tests/test_numbering.py
  - tools/audit_axioms.py
  - README.md
  - FINDINGS.md
  - PhLaw.lean
  - Audit.lean
  - data/labor/sources/SHA256SUMS
  - data/labor/sources/*
  - data/labor/corrections.json
depends_on:
  - on: labor-renumber
    kind: hard
    why: reads the renumbering map and today's text
---

# Labor Code references, fossils and reading findings

## Goal

Findings on the Labor Code's own text, in the style of `civil-refs` and `family-refs`: references to repealed, renumbered or missing articles; provisions other laws or later amendments made inoperative or out of date (fossils); and reading findings where two articles conflict. Extend `refs-check` (`tools/gen_refs.py`) and `numbering-proofs` (`tools/gen_numbering.py`) to cover `labor`, so its references and numbering are proved like the other instruments'.

## Context

- Read the outcomes of `labor-edits-b` (including the orchestrator notes) and `labor-renumber`, and the archived `labor-survey`, `labor-base` and `labor-edits-a` outcomes (`git log --all --oneline -- docs/roadmaps/v1/nodes/<id>/outcome.md`, then `git show <commit>:<path>`). Their leads include:
  - EO 111 Sec. 5's printed numbers read by subject (238, 240, 237-a).
  - PD 1391 (NLRC from seven to ten members, names no article): check today's Art. 213 against it.
  - BP 130's repeal of printed Art. 266 (id 265) that no listed law creates.
  - Art. 94(c)'s list of holidays (fossil against later holiday laws, which are not Code text).
  - "Ministry of Labor" left in Arts. 283 and others after the 1987 renaming.
  - The Lawphil differences listed as leads (Art. 167, RA 6715 Arts. 110, 247, 262-B).
- Do not duplicate `labor-renumber`'s findings (`data/findings/labor-renumber.json`: Art. 302 in Arts. 287 and 287-A, Art. 237's "Article 284"). Link to them where a reference fails.
- `labor-pay` (pending the user's design approval) will own the Art. 93 and 94 holiday conflict and the "less than ten" against "not more than ten" small-establishment finding. Leave those two to it.
- `gen_numbering.py`: the Labor Code's ids have lower-case legacy suffixes (all repealed by 2019) and letter suffixes such as `155-A`; list each numbering exception with its reason. `gen_refs.py`: read "Article N" and "Art. N" in today's text; references to other laws (RA, PD, the Social Security Act) are counted, not proved. Cross-instrument references from other instruments to the Labor Code (search the RPC, NIRC, Civil Code, Family Code, RA 9344 text) resolve against the pre-2015 ids.
- No case law. Findings follow `contracts/finding-format.md`, each with dated `cite`s; Read findings quote text a `cite` checks.
- Keep each new or changed module near 1 GB peak RSS; report CPU and RSS.

## Acceptance

- [ ] `labor` is covered by `PhLaw/Refs/` and `PhLaw/Numbering/`, generated, with pytest checks like the other instruments'.
- [ ] Every failing reference is linked to a finding.
- [ ] Each lead above is a finding or is rejected in `outcome.md` with the reason.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
