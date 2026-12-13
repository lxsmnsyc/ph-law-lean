---
id: const-martial-law
title: Art. VII Sec. 18 puts no cap on extensions
status: active
priority: should
type: feature
milestone: constitution
size: M
risk: low
verify: lake build PhLaw.Findings.ConstMartialLaw && uv run pytest -q tests/test_findings.py tests/test_readme.py
owns:
  - PhLaw/Const/MartialLaw.lean
  - PhLaw/Findings/ConstMartialLaw.lean
  - data/findings/const-martial-law.json
  - docs/roadmaps/v1/nodes/const-martial-law/**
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

# Art. VII Sec. 18 puts no cap on extensions

## Goal

Model the martial law and habeas corpus rules of Art. VII Sec. 18 of the 1987 Constitution as a state machine over days, and prove what the wording allows: the first proclamation lasts at most 60 days, but Congress may extend it "for a period to be determined by the Congress" with no limit on the length or the number of extensions, so any number of days is reachable by lawful steps. Record the results as findings.

## Context

- Text: `PhLaw.const.art7.sec18` (generated, `PhLaw/Const/Part07Art7.lean`; source `data/const/text.json`, id `art7.sec18`). Quote it with `cite <name> : const.art7.sec18 says "..."`, as `PhLaw/Findings/Fossils.lean` does.
- Finding format: the frozen contract `docs/roadmaps/v1/contracts/finding-format.md`. `category` must be one of the six listed there (this is most likely `model`; a gap in the wording is not a `contradiction`). Look at an existing findings file such as `data/findings/nirc-tax.json` and its Lean file `PhLaw/Findings/NircTax.lean` for the shape: a module docstring that states the model's choices and limits, `cite`s, theorems, and a JSON entry per claim naming its Lean file.
- Rules to model, each with a `cite`: proclamation or suspension "for a period not exceeding sixty days", only "in case of invasion or rebellion, when the public safety requires it"; the report "within forty-eight hours"; Congress, voting jointly by a majority of all its Members, may revoke, and the President may not set the revocation aside; extension "upon the initiative of the President" and "for a period to be determined by the Congress, if the invasion or rebellion shall persist and public safety requires it"; Congress convenes within twenty-four hours if not in session; Supreme Court review decided "within thirty days from its filing"; anyone arrested "shall be judicially charged within three days".

## Steps

- [ ] `PhLaw/Const/MartialLaw.lean`: a state (in force or not, day count, days left, conditions such as `rebellionPersists`), steps (proclaim with `d ≤ 60`, report, revoke, extend by `d` days, expire, day passes) and a predicate `Lawful` on step sequences that follows only the wording. Keep the model small; state each choice in a docstring.
- [ ] Theorems, by `decide` or plain proofs (no `native_decide`):
  - the first proclamation alone never keeps it in force more than 60 days;
  - for every `n`, a lawful sequence keeps it in force more than `n` days (no cap), and the same with each extension at most 60 days (so even a Congress that copies the first limit has no cap on the count);
  - after a revocation, no lawful step brings it back except a new proclamation, which again needs the invasion or rebellion condition;
  - extension needs the President's initiative and the persisting condition.
- [ ] `PhLaw/Findings/ConstMartialLaw.lean`: the `cite`s and the finding theorems (or import them from the model module).
- [ ] `data/findings/const-martial-law.json`: one entry per claim, kind `lean`, naming its theorem. Statements say what the wording allows and nothing about how a court reads it.
- [ ] Run `python3 tools/gen_root.py`, `uv run python tools/audit_axioms.py` (see how earlier nodes kept `Audit.lean` current) and `uv run python tools/readme.py`.

## Acceptance

- [ ] Every rule the model uses has a `cite` that compiles.
- [ ] The no-cap theorem and the 60-day theorem hold for all `n`, not samples.
- [ ] `data/findings/const-martial-law.json` passes `tests/test_findings.py`, and README.md and FINDINGS.md are regenerated.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`

## Sizing

M: one small model, four or five theorems, one findings file.

## Notes for the worker

- Wording only. No case law. Do not name the 2017 Mindanao proclamation or Lagman v. Medialdea in findings: they are not in the text.
- Habeas corpus suspension and martial law follow the same timing rules; model them as one proclamation kind with a tag, or say why not.
- The 48-hour report and the 30-day review do not end the proclamation in the text. Model them as duties, not as stops, and say so.
- Generated files `PhLaw.lean` and `Audit.lean`: regenerate, never hand-merge.
