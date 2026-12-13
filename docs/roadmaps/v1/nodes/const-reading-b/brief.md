---
id: const-reading-b
title: Reading findings, Articles X to XVIII and the Ordinance
status: active
priority: should
type: feature
milestone: constitution
size: M
risk: low
verify: lake build PhLaw.Findings.ConstReadingB && uv run pytest -q tests/test_findings.py tests/test_readme.py
owns:
  - PhLaw/Findings/ConstReadingB.lean
  - data/findings/const-reading-b.json
  - docs/roadmaps/v1/nodes/const-reading-b/**
shared:
  - PhLaw.lean
  - Audit.lean
  - README.md
  - FINDINGS.md
depends_on:
  - on: constitution-text
    kind: hard
    why: needs the generated Constitution text (done)
  - on: const-reading-a
    kind: hard
    why: reads its rejected-candidates list so the two readings do not repeat or contradict each other
---

# Reading findings, Articles X to XVIII and the Ordinance

## Goal

Read every section of Articles X to XVIII and the Ordinance of the 1987 Constitution and list the places where two rules cannot both be followed as written, references that point to the wrong place, offices or bodies named that the text itself shows no longer exist or were replaced, and typos in the source text. Each finding is a `cite`-checked quote set in `data/findings/const-reading-b.json`.

## Context

- Text: `data/const/text.json` and `PhLaw/Const/Part*.lean` (`PhLaw.const.art<N>.sec<M> : Provision`). Quote with `cite <name> : const.art3.sec19 says "..."` (see `PhLaw/Findings/Fossils.lean`).
- Already covered, do not repeat: internal references (`data/const/references.json`, none broken), Art. VII Sec. 18 (`data/findings/const-martial-law.json`), Art. XVII (`data/findings/const-amendment.json`), spent and transitory text (`data/const/sunsets.json`, `data/findings/const-sunsets.json`), the Constitution against the RPC (`data/findings/fossils.json`), and the source-text fixes already applied in `data/const/corrections.json`.
- Also read `data/findings/const-reading-a.json` and the rejected-candidates list in the outcome of `const-reading-a` (read it from git: `git log --all -- docs/roadmaps/v1/nodes/const-reading-a/outcome.md`), and `data/const/sunsets.json`.
- The RPC reading nodes are a model of the work: `data/findings/reading-book1.json` and `PhLaw/Findings/ReadingBook1.lean`. Finding format: `docs/roadmaps/v1/contracts/finding-format.md` (category one of `contradiction`, `reference`, `typo`, `fossil`; never a new category).

## Steps

- [ ] Read every section in range. Note candidates in `log.md` as you go.
- [ ] Keep a candidate only if it rests on two quotes that conflict as written, or on one quote and a fact the text itself proves (another quote, a count, a date). Mark it Read, or Lean when a theorem proves more than the presence of the quotes (a count, an absence, a date comparison).
- [ ] `PhLaw/Findings/ConstReadingB.lean`: a `cite` per quote and any theorems. `data/findings/const-reading-b.json`: one entry per finding.
- [ ] Typos: compare against the official text where you can only by quoting; a typo finding states the printed word and the word the context needs, and does not change `data/const/text.json`.
- [ ] Run `python3 tools/gen_root.py`, `uv run python tools/audit_axioms.py` and `uv run python tools/readme.py`.

## Acceptance

- [ ] Every section in range was read (say so in `outcome.md` with the section count).
- [ ] Every quote is a `cite` that compiles; findings pass `tests/test_findings.py`; README.md and FINDINGS.md regenerated.
- [ ] `outcome.md` lists every rejected candidate with its reason, so later readers do not repeat it.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: a reading pass over about 150 sections and one findings file.

## Notes for the worker

- Wording only. No case law, no events outside the text, no claim about how a court reads a provision. A statement that rests on a reading says "Reading:" and names it.
- Zero findings is an acceptable result if nothing holds up; say so and list the rejected candidates.
- Generated files `PhLaw.lean` and `Audit.lean`: regenerate, never hand-merge.
