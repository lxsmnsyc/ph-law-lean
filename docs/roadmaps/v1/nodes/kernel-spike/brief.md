---
id: kernel-spike
title: Measure text encodings in the Lean kernel
status: active
priority: must
type: spike
spike: true
milestone: v1
size: S
risk: low
owns: [spike/**]
depends_on:
  - on: scaffold
    kind: hard
    why: needs the Lake package
---

# Measure text encodings in the Lean kernel

## Goal

Find a text encoding and a history representation for which `decide +kernel` checks a quote against an article on a date fast enough, and a replay of about 300 edits is provable. Write the numbers and the choice in `outcome.md`.

## Steps

- [ ] Time a kernel-checked substring proof for at least three encodings (for example `List UInt8`, a base-256 `Nat`, `String` with a custom decidable instance) on a 10,000-byte text with quotes of 20, 200 and 2,000 bytes.
- [ ] Time the elaboration of a 10,000-byte literal per encoding.
- [ ] Time a kernel proof that replaying 300 whole-text replacements over 400 articles ends in a given final state.

## Acceptance

- [ ] `outcome.md` has a table of encoding, case and seconds, measured with `lake env lean` on this machine, and names the choice.

## Sizing

S: time-boxed. Uncertainty is high, which is why it is a spike.

## Notes for the worker

- `native_decide` is not allowed, so do not measure it.
