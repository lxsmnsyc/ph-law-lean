---
id: fossils
title: Text the outside laws and later amendments left behind
status: active
priority: must
type: feature
milestone: v1
size: M
risk: low
verify: lake build PhLaw.Findings.Fossils
owns: [PhLaw/Findings/Fossils.lean, data/findings/fossils.json]
depends_on:
  - on: gen-lean
    kind: hard
    why: needs the full generated text and history, not the stub
  - on: statutes
    kind: hard
    why: the findings compare RPC text with the outside laws
  - on: constitution-text
    kind: hard
    why: the findings compare RPC text with the Constitution
---

# Text the outside laws and later amendments left behind

## Goal

Prove, with dated `cite`s against the RPC text, the Constitution and the outside laws, where the RPC still says something another law has overridden or that no longer exists.

## Acceptance

- [ ] Death penalty: every article today that still names "death" as a penalty, against RA 9346 Sec. 1. A theorem counts them.
- [ ] Death penalty from 1987-02-02 to 1993-12-31: RPC text on those dates against `const.art3.sec19`, and the restoration by RA 7659.
- [ ] Constitution against RPC: Art. III Sec. 13 (bail and reclusion perpetua), Sec. 19 (cruel punishment), Sec. 22 (ex post facto) against the RPC articles they touch. Each pair is a finding only when the wording conflicts.
- [ ] Age: Art. 12 exemptions by age today, against the age in RA 9344 Sec. 6.
- [ ] Offices and places that no longer exist ("Philippine Islands", "Insular", "Governor-General" and others found in the current text), each with a `cite`.
- [ ] RA 9346 Sec. 3 names the Indeterminate Sentence Law as "Act No. 4180". The law is Act No. 4103. Cite both.
- [ ] Peso amounts in force today older than RA 10951, listed with the article and the year of the amount.
- [ ] `data/findings/fossils.json` lists each claim, its kind and its theorem name.

## Sizing

M: one module, search plus cites.
