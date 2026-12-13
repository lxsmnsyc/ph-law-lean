---
name: tax-model
version: 1
status: draft
audience: public
defined_by: nirc-tax-model
approved: 2026-12-13  # the user approved on 2026-12-13
---

# Contract: tax-model

## Purpose

The graduated income tax schedules of NIRC Sec. 24(A)(2) as computable Lean functions, for every version of the Code since 1998, with proved properties and comparisons between schedules. Read by people who want to compute or compare the tax, and by findings.

## Interface

```lean
namespace PhLaw.Nirc.IncomeTax

/-- One row of a schedule, as printed: income over `over` pesos
    (and not over `upTo`, when printed) pays `base` pesos
    plus `rate` percent of the excess over `excess` pesos. -/
structure Row where
  over   : Nat
  upTo   : Option Nat
  base   : Nat
  rate   : Nat
  excess : Nat

/-- One schedule and the taxable years it applies to. -/
structure Schedule where
  id    : String        -- "s1998", "s1999", "s2000", "s2008", "s2018", "s2023"
  text  : Date          -- the version of the Code that prints it
  years : Nat × Option Nat  -- first and last taxable year, none = open
  rows  : List Row

def schedules : List Schedule
def scheduleFor (year : Nat) : Option Schedule

/-- Tax in centavos on a taxable income in whole pesos.
    `none` when the income falls in no printed row. -/
def tax (s : Schedule) (income : Nat) : Option Nat

end PhLaw.Nirc.IncomeTax
```

```lean
#eval tax s2023 1_000_000      -- some 15_250_000  (P152,500.00)
#eval (scheduleFor 2024).map (·.id)  -- some "s2023"
```

## Design

- `Row`: one printed row, read field by field from the text. `over` and `excess` are separate on purpose: the 2008 print says "Over P5000,000 | P125,000+32% of the excess over P500,000", and a model that keeps one number would hide that slip.
- `Schedule`: the six distinct schedules the Code has printed.
  - `s1998`, `s1999`, `s2000`: the 1997 text, top rate 34%, 33% and 32% by its own proviso.
  - `s2008`: the table as RA 9504 reprints it.
  - `s2018`: TRAIN (a), 2018 to 2022.
  - `s2023`: TRAIN, 2023 onwards.
  - `text` names the dated version it is cited from. `years` says which taxable years it governs, as the text states them.
- `scheduleFor`: the schedule for a taxable year, from `years`.
- `tax`: exact arithmetic, no rounding. Bounds are whole pesos and rates whole percent, so `base * 100 + (income - excess) * rate` is the tax in centavos with nothing lost. It returns `none` for an income in no row, so a gap in a printed table is a fact Lean can state, not a crash or a guess.
- Every row is checked against the text of its version with `cite`, or with a theorem that the row, rendered in the text's format, is in the section.
- Proved properties, per schedule:
  - `covers`: every income has a row, or the exact gap is stated. The TRAIN (a) print may say "not over ₱5,000,000" before "Over ₱8,000,000". `nirc-typos` checks it against a second copy first.
  - `continuous`: at each bracket edge, the row below gives the next row's `base`.
  - `monotone`: a higher income never pays less tax, over all incomes, not only samples.
- Comparisons, as findings in `data/findings/nirc-tax.json` (category `model`):
  - The 2023 schedule taxes every income no more than the 2018 one, and less above P250,000.
  - The 2018 schedule against the 2000 one: the exact income where TRAIN starts to tax more. By hand this is above P11.8 million, before exemptions, which the model leaves out.
- Prior art: the RPC penalty model in this repo (tables as reducible data, each cited). BIR's online tax calculator computes the same tax but proves nothing and covers one year.

Left out:

- Personal and additional exemptions (Sec. 35 before TRAIN). Input is taxable income, after them.
- The 8% option (Sec. 24(A)(2)(b)), passive income (Sec. 24(B) to (D)), corporations, minimum wage earners, withholding, and centavo incomes. Each is a separate rule with its own text. Add one later as its own node.

## Behavior

- Tables are plain data, reducible, so theorems can unfold them with `decide +kernel`.
- `tax` on an income in no row is `none`. A row whose `over` and `excess` differ is modeled as printed.

## Changes

- v1: initial draft.
