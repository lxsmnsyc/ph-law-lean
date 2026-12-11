---
id: constitution-text
title: 1987 Constitution as a Lean text
status: active
priority: must
type: feature
milestone: v1
size: M
risk: low
verify: lake build PhLaw.Const && uv run pytest -q tests/test_const.py
owns:
  - tools/constitution.py
  - data/const/**
  - PhLaw/Const/**
  - PhLaw/Const.lean
  - tests/test_const.py
shared: [PhLaw.lean]
depends_on:
  - on: kernel
    kind: behavior
    via: lean-text-api
---

# 1987 Constitution as a Lean text

## Goal

Fetch, hash and parse the English text of the 1987 Constitution into `data/const/text.json`, and generate one Lean constant per section named `const.art<N>.sec<M>`, plus `const.preamble` and `const.ordinance.sec<M>` for the Ordinance appended to it.

## Steps

- [ ] Get the Lawphil copy and, if possible, the Official Gazette copy (403 to `curl`, ask the orchestrator for a browser fetch). Diff them and record each difference in `outcome.md`.
- [ ] Use the Official Gazette copy when it can be fetched, Lawphil otherwise.

## Acceptance

- [ ] Articles I to XVIII, the Preamble and the Ordinance are present. Section counts per Article match the source.
- [ ] `tests/test_const.py` round-trips the text through `lake exe dump const` and checks the SHA-256 in `data/const/text.json`.
- [ ] Footnotes and editorial notes from the source are not in the text. Typos in the source are kept.

## Sizing

M: one parser and one generated module, same shape as `statutes`.
