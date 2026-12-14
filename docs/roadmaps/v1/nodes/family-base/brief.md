---
id: family-base
title: List the Family Code's amending laws and parse its 1988 text
status: done
spent: 347000
priority: should
type: feature
milestone: civil
size: M
risk: medium
added: 2026-12-14
verify: uv run pytest -q tests/test_family_base.py
owns:
  - data/family/amendments.json
  - data/family/instrument.json
  - data/family/versions/1988-*.json
  - data/family/corrections.json
  - tools/parse_family.py
  - tests/test_family_base.py
shared:
  - data/family/sources/SHA256SUMS
  - data/family/sources/*.html
  - PhLaw.lean
  - PhLaw/Family.lean
  - PhLaw/Family/**
depends_on:
  - on: instrument-pipeline
    kind: contract
    via: instrument-layout
---

# List the Family Code's amending laws and parse its 1988 text

## Goal

Add the Family Code of the Philippines as instrument `family`. Do two things:

- Parse its text as in force on its effective date (EO 209 as amended by EO 227) into `data/family/versions/<effective>.json`.
- Write `data/family/amendments.json` with every later law that changed its text.

After this node, `tools/gen_lean.py family` generates the base text with no edits, and `lake build` passes.

## Context

- Layout: `contracts/instrument-layout.md` (v3). Text format: `contracts/edit-format.md`. List format: `contracts/amendment-list.md`.
- How the Civil Code did it:
  - `tools/parse_civil.py`, `data/civil/corrections.json`, `data/civil/amendments.json`, `tests/test_civil_survey.py` and `tests/test_civil_base.py`.
  - The archived outcomes: `git show 8ee5b81^:docs/roadmaps/v1/nodes/civil-survey/outcome.md` and the same path for `civil-base`.
- About 257 articles. Use one module per Title.
- Base text:
  - EO 209 (1987-07-06) was amended by EO 227 (1987-07-17) before it took effect. The base is EO 209 with EO 227 applied, not EO 209 alone.
  - Show EO 227's changes in `outcome.md`, article by article, so the base text can be checked.
  - Effective date: Art. 257 says one year after publication. 1988-08-03 is the usual date. Give the publication evidence in `instrument.json`'s `base`.
- Survey leads to confirm or reject, from the amendatory clause of each law:
  - RA 6809 (age of majority, 1989; Arts. 234, 236, 237?)
  - RA 8533 (Art. 39)
  - RA 9255 (Art. 176)
  - RA 9858 (Art. 177)
  - RA 10572 (Arts. 14 and 96? check)
  - RA 8552 and RA 8043 (adoption; did they repeal Arts. 183 to 193 expressly?)
  - RA 11642 (Domestic Administrative Adoption, 2022)
  - RA 7610
  - RA 9262
  - PD 603
- The rules of the earlier surveys on express repeal, implied repeal, restore and effective dates apply. Only express changes to the text are edits. Implied repeals and laws that change how the code applies go to `outcome.md` as leads for `family-refs`.
- Sources:
  - Lawphil: https://lawphil.net/executive/execord/eo1987/eo_209_1987.html and the EO 227 and RA pages.
  - Save each page with `uv run tools/survey.py family fetch <id> <url>`.
  - Check that the EO 209 page is the as-enacted text and not a consolidated one. If it is consolidated, say so and find an as-enacted copy.
  - Official Gazette, Chan Robles and the Senate library refuse automated access. The Supreme Court E-Library (`elibrary.judiciary.gov.ph`) answers `curl`. Do not use a browser.

## Acceptance

- [ ] `data/family/amendments.json` validates against `amendment-list`, sorted by `effective`. Each entry's `evidence` says where the law and its changed articles were found.
- [ ] `data/family/versions/<effective>.json` holds every article in order, with heading and text, and validates against `edit-format`.
- [ ] `data/family/instrument.json` validates. Every article is in exactly one group, and each group is one contiguous run.
- [ ] Every saved page is in `SHA256SUMS`, and `survey.py family verify` passes.
- [ ] `uv run tools/gen_lean.py family`, `python3 tools/gen_root.py` and `lake build` pass with the base text alone. A test `cite`s one article.
- [ ] Every OCR or misprint fix is in `data/family/corrections.json` with its source.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: one parser, two data files and about ten saved pages.

## Notes for the worker

- Change no code in `tools/replay.py`, `tools/gen_lean.py`, `tools/survey.py` or `PhLaw/Kernel/`. If the pipeline cannot take the Family Code as it is, write `contracts/instrument-layout.change-request.md`.
- Do not write edits (`data/family/edits/`): that is `family-edits`.
- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
