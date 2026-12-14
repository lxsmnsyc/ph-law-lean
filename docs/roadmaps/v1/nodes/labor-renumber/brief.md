---
id: labor-renumber
title: Map the Labor Code's 2015 renumbering
status: done
spent: 155279
priority: should
type: feature
milestone: labor
size: S
risk: medium
added: 2026-12-14
verify: uv run pytest -q tests/test_labor_renumber.py && lake build PhLaw.Renumbering.Labor
owns:
  - data/labor/renumbering.json
  - tools/gen_labor_renumbering.py
  - PhLaw/Renumbering/Labor.lean
  - PhLawTest/LaborRenumber.lean
  - tests/test_labor_renumber.py
  - data/findings/labor-renumber.json
  - PhLaw/Findings/LaborRenumber.lean
shared:
  - data/labor/sources/SHA256SUMS
  - data/labor/sources/*
  - tools/audit_axioms.py
  - PhLaw.lean
  - Audit.lean
  - README.md
  - FINDINGS.md
depends_on:
  - on: labor-edits-b
    kind: hard
    why: needs today's text and ids
---

# Map the Labor Code's 2015 renumbering

## Goal

Record DOLE Department Advisory No. 1, s. 2015 (made under RA 10151 Sec. 5) as an old-to-new article map in `data/labor/renumbering.json`, from a saved copy of the advisory. Prove in Lean that the map is one-to-one and covers every article of today's text that has text. Read the references that use numbers and say which ones the renumbering broke.

## Context

- Ids in this repo are the pre-2015 numbers (`contracts/amendment-list.md` v4). The `labor-edits-b` outcome lists the post-2015 laws that print the new numbers (RA 10741, RA 10757, RA 10789, RA 11360) and how they map; the map must agree with them, and a test checks it.
- Source: the advisory is on dole.gov.ph and bwc.dole.gov.ph (the `labor-survey` outcome); a renumbered edition of the code is also published by DOLE. Save the copy you use with `tools/survey.py labor fetch` and record which copy in `outcome.md`. If no copy can be fetched, stop and report.
- Lean: generate the map as a list of pairs; prove with `decide +kernel` that old ids are distinct, new ids are distinct, and the old ids equal today's live article ids. Follow `PhLaw/Numbering/` and `PhLaw/Refs/` for keys and slices; keep each module near 1 GB peak RSS.
- References: today's text of the Labor Code, and of other instruments here, that cite a Labor Code article by number. A reference written before 2015 uses old numbers; one written after uses new numbers. A reference whose number now names a different article in the other numbering is a candidate finding only when the text itself is ambiguous after 2015 (for example a post-2015 law that prints an old number, or an article whose printed text cites a number that the renumbering moved, such as Art. 237 "Subject to Article 284" and RA 10757 and RA 10789 printing "Article 302"). Findings follow `contracts/finding-format.md`, with `cite`s.
- Add the new theorems to `tools/audit_axioms.py`.

## Acceptance

- [ ] `data/labor/renumbering.json` covers every live article, from a saved copy of the advisory.
- [ ] Lean proves the map one-to-one and complete over today's text.
- [ ] A pytest checks the map against the post-2015 laws' printed numbers.
- [ ] Findings, if any, in `data/findings/labor-renumber.json` with Lean or Read proof.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
