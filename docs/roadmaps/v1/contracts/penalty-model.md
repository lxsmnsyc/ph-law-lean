---
name: penalty-model
version: 3
status: draft
audience: internal
defined_by: penalty-model
---

# Contract: penalty-model

## Purpose

Computable penalties of the RPC as in force today. Used by `isl` and `fossils`.

## Interface

```lean
namespace PhLaw.Penalty
inductive Divisible | reclusionTemporal | prisionMayor | prisionCorreccional | arrestoMayor | arrestoMenor | destierro
inductive Indivisible | death | reclusionPerpetua
inductive Period | minimum | medium | maximum
inductive Penalty
  | div (p : Divisible) | indiv (p : Indivisible)
  | fine (pesos : Nat)
  | divPeriods (p : Divisible) (lo hi : Period)  -- e.g. prision mayor in its medium and maximum periods
  | spanning (heavy light : Divisible × Period)  -- Art. 61 blocks across two penalties
  | indivPair (lesser greater : Indivisible)     -- e.g. reclusion perpetua to death
  | censure | perpetualAbsoluteDisqualification | temporaryAbsoluteDisqualification | suspension
structure Days where n : Nat                   -- durations counted in days, 1 month = 30, 1 year = 360
def range : Divisible → Days × Days            -- Art. 27
def period : Divisible → Period → Days × Days  -- Art. 76 table
def scale1 : List Penalty                      -- Art. 71 scale 1, as data
def scale2 : List Penalty                      -- Art. 71 scale 2, as data
def lowerDegree : Penalty → Option Penalty     -- one step down its scale; Art. 61 for compound penalties (two periods lower to two periods)
def apply : Penalty → (aggravating mitigating : Nat) → Penalty  -- Art. 64
def threeFold : List Days → Days               -- Art. 70
end PhLaw.Penalty
```

## Behavior

- The tables (`range`, `period`, `scale1`, `scale2`) are plain data in this contract's module and are reducible, so `isl` can prove facts by unfolding them.
- `apply` on an indivisible penalty follows Art. 63. On a divisible one, Art. 64.
- Accessory penalties are out of scope for v1.
- Each definition cites the article text it models with `cite` in the same file.
- Day counting is a choice of the model, stated in the README. Art. 70's 40-year cap uses the same unit.

## Changes

- v1: initial.
- v2: constructors for Art. 61 blocks, indivisible pairs, censure, disqualifications and suspension. `scale1` and `scale2` end with `fine 0`. A `match` on `Penalty` needs a wildcard case. From the `penalty-model` change request.
- v3: `lowerDegree` of a penalty of two periods returns the two periods below it (Art. 61 rules 4 and 5), not three. From the `isl` change request.
