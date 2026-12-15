---
name: labor-pay-model
version: 2
status: frozen
audience: public
approved: 2026-12-15
defined_by: labor-pay
---

# Contract: labor-pay-model

## Purpose

The Labor Code's pay rules, as computable Lean functions over today's text (2019-10-01), with proved properties and the places where two articles give different answers. Read by people who want to compute a statutory minimum and by findings. Article numbers are the pre-2015 ones the repo uses; the 2015 number is given beside each.

## Interface

```lean
namespace PhLaw.Labor.Pay

/-- Money is in centavos. A rate in the Code is "at least" a floor,
    so every function returns the statutory minimum, rounded up to the centavo. -/
abbrev Centavos := Nat

/-- Service in whole months. -/
abbrev Months := Nat

/-- Years of service as Arts. 283, 284 and 287 count them:
    a fraction of at least six months is one whole year. -/
def yearsCounted (m : Months) : Nat

/-- The kind of day the work falls on. -/
inductive Day where
  | ordinary | restDay | holiday | holidayOnRestDay
  deriving DecidableEq, Repr

/-- Art. 86 (new 86): night shift differential for `hours` worked between
    10 p.m. and 6 a.m., at least 10% of the hourly wage. -/
def nightDiff (hourly : Centavos) (hours : Nat) : Centavos

/-- Pay for the first eight hours on `d`, in percent of the regular wage.
    Arts. 93 and 94 (new 93 and 94) disagree on holidays, so both readings exist. -/
def dayRate93 : Day → Nat   -- 100, 130, 130, 150
def dayRate94 : Day → Option Nat   -- 100, none, 200, none

/-- Art. 87 (new 87): pay for `hours` worked beyond eight on `d`.
    Ordinary day: hourly × 125%. Rest day or holiday: the day's rate × 130%.
    Uses `dayRate93`, the article that covers every kind of day. -/
def overtime (d : Day) (hourly : Centavos) (hours : Nat) : Centavos

/-- Art. 94(a) (new 94): paid holiday, false in retail and service
    establishments regularly employing fewer than ten workers. -/
def holidayPaid (retailOrService : Bool) (workers : Nat) : Bool

/-- Art. 95 (new 95): service incentive leave days a year: 5 or 0. -/
def silDays (months : Months) (hasFiveDayLeave : Bool) (employees : Nat) : Nat

/-- Arts. 283 and 284 (new 298 and 299). -/
inductive Cause where
  | laborSaving | redundancy | retrenchment | closure | closureLosses | disease
  deriving DecidableEq, Repr

def separationPay (c : Cause) (monthPay : Centavos) (m : Months) : Centavos

/-- Art. 287 (new 302): "one-half month salary" is 15 days, plus 1/12 of the
    13th month pay, plus the cash value of at most 5 days of service incentive leave. -/
def halfMonth (daily thirteenth : Centavos) (sil : Nat) : Centavos

inductive Worker where
  | general | mining | jockey
  deriving DecidableEq, Repr

/-- Art. 287 and 287-A (new 302 and 302-A): may this worker retire under the
    Code's default rule, at this age and service, in this establishment? -/
def mayRetire (w : Worker) (age : Nat) (m : Months) (exemptSmall : Bool) : Bool

def retirementPay (daily thirteenth : Centavos) (sil : Nat) (m : Months) : Centavos

end PhLaw.Labor.Pay
```

```lean
#eval separationPay .redundancy 2_000_000 (12*7 + 7)   -- 16_000_000: 8 years × P20,000
#eval separationPay .retrenchment 2_000_000 (12*1)      -- 2_000_000: one month beats a half month
#eval retirementPay 50_000 (30*50_000) 5 (12*20)        -- 22_500_000: 22.5 days × P500 × 20 years
#eval dayRate93 .holiday                                -- 130
#eval dayRate94 .holiday                                -- some 200
```

## Design

- Centavos and whole months keep every function on `Nat`, so `decide` can check examples and bounded properties. Rates round up, because the Code sets floors ("at least", "no less than").
- `yearsCounted`: one helper, because Arts. 283, 284 and 287 use the same six-month rule word for word.
- `Day` and two rate tables: Art. 93(c) gives 30% more on a legal holiday (50% more when it is also the rest day), and Art. 94(b) gives twice the regular rate. The model does not pick one. It proves they differ, which becomes a reading finding. Art. 87's holiday overtime uses `dayRate93`, the only table that covers every kind of day; a theorem shows what it gives under Art. 94.
- `separationPay` follows Art. 283's two formulas (one month per year for labor-saving devices and redundancy; a half month per year for retrenchment and closure not due to serious losses), each with the one-month floor, and Art. 284's for disease. `closureLosses` gives 0: Art. 283 grants no separation pay for closure due to serious losses.
- `halfMonth` is the statutory definition in Art. 287 par. 4. With the usual inputs (13th month = 30 days, 5 leave days) it is 22.5 days, a theorem, not a constant.
- `mayRetire`: general workers at 60 to 65 with 5 years; mining workers at 50 to 60 with 5 years; jockeys at 55 (287-A). Retail, service and agricultural establishments with not more than ten workers are exempt (`exemptSmall`).
- Theorems: each function against its cited text (`cite` on 2019-10-01); `yearsCounted` bounds; separation monotone in service; redundancy ≥ retrenchment for the same inputs; `halfMonth` = 22.5 days with the usual inputs; `dayRate93 .holiday ≠ dayRate94 .holiday`.
- Findings candidates the model exposes: the Art. 93/94 holiday conflict; "less than ten" (Arts. 94, 95) against "not more than ten" (Art. 287) for small establishments.
- Prior art: the tax and succession models in this repo (floors in exact integers, one function per article, theorems against cites).

## Left out

- Wage orders and regional minimum wages: they are not Code text.
- The 13th month pay (PD 851) and service charges (Art. 96): not Code formulas, or not in the Code.
- Implementing rules (for example the 260% rate for a holiday on a rest day): not Code text. The model shows only what the Code says.
- Special non-working days: not in the Code.
- Coverage exclusions of Art. 82 (managerial employees, field personnel and others) are left to the caller; the functions assume a covered employee.
