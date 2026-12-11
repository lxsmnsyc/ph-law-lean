---
id: reading-book2b
title: Reading findings, Book Two, Arts. 246 to 367
status: active
priority: must
type: feature
milestone: v1
size: M
risk: low
verify: lake build PhLaw.Findings.ReadingBook2b
owns: [PhLaw/Findings/ReadingBook2b.lean, data/findings/reading-book2b.json]
depends_on:
  - on: gen-lean
    kind: hard
    why: needs the full generated text and history, not the stub
---

# Reading findings, Book Two, Arts. 246 to 367

## Goal

Read every article of Book Two, Arts. 246 to 367 as in force today and list contradictions between two rules in force, broken cross-references (including references to repealed or renumbered articles), and typos in the enacted text.

## Acceptance

- [ ] `data/findings/reading-book2b.json`: one entry per finding with kind (contradiction, reference, typo), the articles, one sentence, and the exact quotes.
- [ ] Every quote is a dated `cite` in `PhLaw/Findings/ReadingBook2b.lean`. Entries are marked Read, or Lean when a theorem proves more than presence.
- [ ] Rejected candidates are in `outcome.md` with the reason.

## Sizing

M: about a third of the code, one module and one JSON file.

## Notes for the worker

- Use no case law as evidence.
- Death penalty, age and obsolete names belong to `fossils`. Skip them.
