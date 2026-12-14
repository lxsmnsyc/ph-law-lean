---
id: labor-survey
title: List every law that changed the Labor Code text
status: done
spent: 410313
priority: should
type: feature
milestone: labor
size: M
risk: medium
added: 2026-12-14
verify: uv run pytest -q tests/test_labor_survey.py
owns:
  - data/labor/amendments.json
  - tests/test_labor_survey.py
shared:
  - data/labor/sources/SHA256SUMS
  - data/labor/sources/*.html
depends_on:
  - on: og-copy
    kind: hard
    why: one node at a time
---

# List every law that changed the Labor Code text

## Goal

Write `data/labor/amendments.json`: every law that changed the text of the Labor Code of the Philippines (PD 442) from its effectivity to today, with the articles each one changed, inserted or repealed. Save each amending law's page (not PD 442 itself, which `labor-base` saves) with `tools/survey.py labor fetch`.

## Context

- Format: `contracts/amendment-list.md`. `changes[].article` holds an article id in the code's original PD 442 numbering (`"282"`, `"217"`), with letter suffixes for inserted articles as the amending law names them (`"38-A"`). Amending laws cite the original numbers.
- The 2015 renumbering is not a law. RA 10151 Sec. 5 told DOLE to renumber, and DOLE Department Advisory No. 1, s. 2015 did it. It changes no text, so it is not an entry here. `labor-renumber` handles it. Note in `outcome.md` where it is published.
- PD 442 was signed 1974-05-01, and Art. 2 sets effectivity six months later. PD 570-A and others amended it before that date. Say in `outcome.md` which laws took effect on or before the code's own effectivity, so `labor-base` can choose its base text.
- The rules of the rpc, nirc and civil surveys apply: only express changes to the text are edits. Implied repeals, and laws that change how the code applies without amending its text (for example RA 6727's wage boards, if it does not amend text; RA 10361 on domestic workers, if it repeals Book III Chapter III expressly, it is an edit), are listed in `outcome.md` with the reason.
- Leads to confirm or reject, reading each amendatory clause: PD 570-A, PD 643, PD 823, PD 850, PD 865, PD 891, PD 1367, PD 1368, PD 1391, PD 1412, PD 1641, PD 1691, PD 1692, PD 1693, PD 1920, PD 2018, BP 70, BP 130, BP 227, EO 47, EO 111, EO 126, EO 247, EO 797, RA 6640, RA 6715, RA 6725, RA 6727, RA 7641, RA 7700, RA 7730, RA 8042, RA 9481, RA 10151, RA 10361, RA 10395, RA 10396, RA 10741, RA 11058, RA 11210. There are likely others; search the code's Lawphil page for "as amended by" notes.
- Each effective date follows the law's effectivity clause and publication, as `data/dates-check.json` records for the other instruments. Check each against `data/lexifina/laws.csv` and say where they differ.
- Source pages: Lawphil (`https://lawphil.net/statutes/presdecs/pd1974/pd_442_1974.html` for the code) and the Supreme Court E-Library. Official Gazette pages return 403 to `curl`.

## Acceptance

- [ ] `data/labor/amendments.json` validates against `amendment-list`, sorted by `effective`.
- [ ] Every listed law's page is saved under `data/labor/sources/` with its SHA-256 in `SHA256SUMS`, and `survey.py labor verify` passes.
- [ ] Each entry's `evidence` says where the law and its changed articles were found, and how the effective date was counted.
- [ ] Left-out laws and implied repeals are listed in `outcome.md` with the reason.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Notes for the worker

- Do not write `data/labor/text.json` or `data/labor/instrument.json`.
- 8 GB of RAM: run one `lake build` at a time, in the foreground.
- Never bypass the commit hooks.
