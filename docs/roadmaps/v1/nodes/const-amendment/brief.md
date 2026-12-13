---
id: const-amendment
title: Art. XVII vote counts, joint or separate
status: active
priority: should
type: feature
milestone: constitution
size: M
risk: low
verify: lake build PhLaw.Findings.ConstAmendment && uv run pytest -q tests/test_findings.py tests/test_readme.py
owns:
  - PhLaw/Const/Amendment.lean
  - PhLaw/Findings/ConstAmendment.lean
  - data/findings/const-amendment.json
  - docs/roadmaps/v1/nodes/const-amendment/**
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

# Art. XVII vote counts, joint or separate

## Goal

Model the ways Art. XVII of the 1987 Constitution lets amendments be proposed and ratified, and prove what the phrase "upon a vote of three-fourths of all its Members" (Sec. 1(1)) allows under each of its two readings: the two chambers voting jointly as one body, or each chamber separately. Record the results as findings.

## Context

- Text: `PhLaw.const.art17.sec1` to `sec4` (`PhLaw/Const/Part20Art17.lean`, source `data/const/text.json`). Chamber sizes: `art6.sec2` (Senate of twenty-four) and `art6.sec5` (House of "not more than two hundred fifty members, unless otherwise fixed by law"). Quote with `cite <name> : const.art17.sec1 says "..."`, as `PhLaw/Findings/Fossils.lean` does.
- Finding format: the frozen contract `docs/roadmaps/v1/contracts/finding-format.md`. `category` must be one of the six it lists (most likely `model`. The unclear phrase itself may be one Read finding that quotes it and names both readings). The newest example of a model-plus-findings node is `PhLaw/Const/MartialLaw.lean`, `PhLaw/Findings/ConstMartialLaw.lean` and `data/findings/const-martial-law.json`. Follow their shape and their care: the statement says exactly what the theorem proves, and the docstring states every model choice.
- Note the contrast with Art. VII Sec. 18, which says "voting jointly" outright; Art. XVII Sec. 1 does not say "jointly" or "separately". Cite both phrases.

## Steps

- [ ] `PhLaw/Const/Amendment.lean`: chamber sizes `s` and `h` as parameters, votes `vs ≤ s` and `vh ≤ h`, and `passesJoint` and `passesSeparate` for a fraction (three-fourths, two-thirds, majority) "of all its Members". Use exact integer arithmetic (`4 * votes ≥ 3 * total`), and state it.
- [ ] Theorems (for all sizes, not samples, unless named as an instance; no `native_decide`):
  - joint reading: whenever `4 * h ≥ 3 * (s + h)`, a joint three-fourths vote passes with zero Senators voting yes;
  - instance with `s = 24` and `h = 250`, the sizes the text itself names (the House size is "unless otherwise fixed by law": keep the instance a named constant, say in the docstring and the finding that law has since changed it, and do not use any later number);
  - separate reading: with `s = 24`, any 7 Senators voting no block a proposal, whatever the House does; and under the joint reading with `s = 24, h = 250`, all 24 Senators voting no do not block it;
  - Sec. 1 against Sec. 3: every count that reaches three-fourths reaches two-thirds, and there are counts that reach two-thirds (to call a convention) but not three-fourths (to propose directly), under either reading;
  - Sec. 2: the people's initiative needs at least 12% of all registered voters and at least 3% in every district, as a predicate on a list of districts; prove that meeting 3% in every district does not imply 12% overall and the converse, and model the five-year rule (no initiative within five years of ratification, at most once every five years) with a theorem on years;
  - Sec. 4: a plebiscite falls 60 to 90 days after approval (Sec. 1) or after COMELEC certification (Sec. 2); a short theorem that the window has 31 days.
- [ ] `PhLaw/Findings/ConstAmendment.lean`: the `cite`s for every rule the model uses, and the finding theorems (or imports).
- [ ] `data/findings/const-amendment.json`: one entry per claim. Statements describe the wording only.
- [ ] Run `python3 tools/gen_root.py`, `uv run python tools/audit_axioms.py` and `uv run python tools/readme.py`.

## Acceptance

- [ ] Every rule the model uses has a `cite` that compiles.
- [ ] The joint-reading theorem holds for all chamber sizes meeting its condition; the blocking theorems hold for all House sizes and all vote counts.
- [ ] `data/findings/const-amendment.json` passes `tests/test_findings.py`, and README.md and FINDINGS.md are regenerated.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: one small arithmetic model, about eight theorems, one findings file.

## Notes for the worker

- Wording only. No case law, no claim about which reading is right or how Congress has voted. Name no court decision or event.
- Do not use a House size from outside the text. 250 is the size the text names; say that law may fix another.
- Revision and amendment follow the same vote rule in Sec. 1. Do not model the difference between them.
- Generated files `PhLaw.lean` and `Audit.lean`: regenerate, never hand-merge.
