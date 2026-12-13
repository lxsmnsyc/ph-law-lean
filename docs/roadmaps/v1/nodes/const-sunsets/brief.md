---
id: const-sunsets
title: Spent and transitory provisions of the Constitution
status: active
priority: should
type: feature
milestone: constitution
size: M
risk: low
verify: lake build PhLaw.Findings.ConstSunsets && uv run pytest -q tests/test_findings.py tests/test_readme.py tests/test_const_sunsets.py
owns:
  - data/const/sunsets.json
  - PhLaw/Const/Sunsets.lean
  - PhLaw/Findings/ConstSunsets.lean
  - data/findings/const-sunsets.json
  - tests/test_const_sunsets.py
  - docs/roadmaps/v1/nodes/const-sunsets/**
shared:
  - PhLaw.lean
  - Audit.lean
  - README.md
  - FINDINGS.md
depends_on:
  - on: constitution-text
    kind: hard
    why: needs the generated Constitution text (done)
---

# Spent and transitory provisions of the Constitution

## Goal

Classify every section of Art. XVIII (Transitory Provisions, 27 sections) of the 1987 Constitution, and every other section with a dated or one-time rule, as `spent`, `partly-spent` or `live`, judged from the wording against a fixed "as of" date. Count in Lean the words of the spent text and their share of the whole Constitution. Record the results as findings.

## Context

- Text: `data/const/text.json` (311 provisions, ids `art<N>.sec<M>`, `art18.sec1` to `art18.sec27`, `ordinance.sec<M>`), generated into `PhLaw/Const/Part*.lean` as `PhLaw.const.art18.sec<M> : Provision`. Quote with `cite <name> : const.art18.sec27 says "..."` (see `PhLaw/Findings/Fossils.lean`). `PhLaw/Kernel/Cite.lean` registers the provisions per instrument (`register_instrument`, `instrumentEntries`).
- `data/const/references.json` lists every internal cross-reference (from node `const-refs`), useful to see which live sections point at spent ones.
- Newest examples of a model-plus-findings node: `PhLaw/Const/Amendment.lean`, `PhLaw/Findings/ConstAmendment.lean`, `data/findings/const-amendment.json`. Follow their shape: docstrings state every model choice, and each finding statement says exactly what its theorem or quotes show.
- Finding format: `docs/roadmaps/v1/contracts/finding-format.md`. Use category `fossil` for spent text.

## Steps

- [ ] `data/const/sunsets.json` (internal generated or hand-written data, not a public format): one entry per classified section with `id`, `status`, `basis` (the quoted words that show it), and `rule_left` (what rule, if any, the section still sets).
- [ ] Classification basis, in this order: (1) a date or period the text itself states that ends before the "as of" date (a named constant, `2026-12-13`, stated in the docstring); (2) a one-time act the text itself describes as done once ("the first elections", "shall be held on the second Monday of May, 1992"); (3) otherwise `live`. Events outside the text (that an election was held, that a law was passed) are not evidence: a section whose spending depends on one is `live` in the Lean count and may be a Read finding that says so.
- [ ] Candidates outside Art. XVIII: Art. VI Sec. 5(2) (sectoral seats "for three consecutive terms after the ratification"), Art. X Sec. 18 (organic acts "within eighteen months"), Art. VII Sec. 4 and Sec. 5 terms, and any other section with a year or a "first" rule. Search the text for years and "first", "within", "until".
- [ ] `PhLaw/Const/Sunsets.lean`: the classification as Lean data over the registered provisions, a word count on the Lean `Text` (count words in Lean, not Python), and theorems for the spent word count and its share of the whole text (as an exact fraction or a floor percentage), checked by `decide` or `decide +kernel` (never `native_decide`).
- [ ] `PhLaw/Findings/ConstSunsets.lean`: a `cite` for each basis quote and the finding theorems. `data/findings/const-sunsets.json`: one entry per claim.
- [ ] `tests/test_const_sunsets.py`: every id exists, every basis quote is a substring of its section, every Art. XVIII section is classified.
- [ ] Run `python3 tools/gen_root.py`, `uv run python tools/audit_axioms.py` and `uv run python tools/readme.py`.

## Acceptance

- [ ] All 27 Art. XVIII sections classified; each other dated section found is classified.
- [ ] The spent word count and share are theorems over the Lean text.
- [ ] Every basis quote is a `cite` that compiles; findings pass `tests/test_findings.py`; README.md and FINDINGS.md regenerated.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: 27 sections plus a handful of others, one Lean word count, one findings file.

## Notes for the worker

- A section that names a past date is not spent by that fact alone. Say what rule it still sets (`partly-spent` with `rule_left`).
- Wording only. No case law, no claim about events the text does not state.
- Art. VII Sec. 18 and Art. XVII are covered by other findings; do not repeat them.
- Generated files `PhLaw.lean` and `Audit.lean`: regenerate, never hand-merge.
