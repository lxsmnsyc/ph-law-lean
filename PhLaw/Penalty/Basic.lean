/-!
# Penalty model: types and tables

Penalties of the Revised Penal Code (Act No. 3815) as in force today.
The tables (`range`, `period`, `scale1`, `scale2`, `art70Scale`) are plain
data so that other modules can prove facts by unfolding them.

Day counting: one month is 30 days and one year is 360 days. A range
"from 12 years and 1 day to 20 years" is the closed interval of days
[12 * 360 + 1, 20 * 360]. Art. 70's 40-year cap uses the same unit.

Accessory penalties are out of scope. Penalties of scale 2 appear only as
rungs of the graduated scale of Art. 71.
-/

namespace PhLaw.Penalty

inductive Divisible where
  | reclusionTemporal
  | prisionMayor
  | prisionCorreccional
  | arrestoMayor
  | arrestoMenor
  | destierro
  deriving DecidableEq, Repr

inductive Indivisible where
  | death
  | reclusionPerpetua
  deriving DecidableEq, Repr

/-- The three periods of a divisible penalty, lightest first. -/
inductive Period where
  | minimum
  | medium
  | maximum
  deriving DecidableEq, Repr

/-- Durations in days. One month is 30 days and one year is 360 days. -/
structure Days where
  n : Nat
  deriving DecidableEq, Repr

/-- `days y m d` is `y` years, `m` months and `d` days. -/
@[reducible] def days (y m d : Nat) : Days := ⟨y * 360 + m * 30 + d⟩

/-- A penalty. The first four constructors are the contract; the rest
cover what Arts. 61, 63 and 71 need to name. -/
inductive Penalty where
  | div (p : Divisible)
  | indiv (p : Indivisible)
  | fine (pesos : Nat)
  /-- One divisible penalty from period `lo` up to period `hi` (`lo` is the lighter). -/
  | divPeriods (p : Divisible) (lo hi : Period)
  /-- Periods of two or more divisible penalties, heaviest period first. -/
  | spanning (heavy light : Divisible × Period)
  /-- Two indivisible penalties, as in "reclusion perpetua to death". -/
  | indivPair (lesser greater : Indivisible)
  | censure
  | perpetualAbsoluteDisqualification
  | temporaryAbsoluteDisqualification
  | suspension
  deriving DecidableEq, Repr

/-- Art. 27: the duration of each divisible penalty, as closed day ranges. -/
@[reducible] def range : Divisible → Days × Days
  | .reclusionTemporal => (days 12 0 1, days 20 0 0)
  | .prisionMayor => (days 6 0 1, days 12 0 0)
  | .prisionCorreccional => (days 0 6 1, days 6 0 0)
  | .arrestoMayor => (days 0 1 1, days 0 6 0)
  | .arrestoMenor => (days 0 0 1, days 0 0 30)
  | .destierro => (days 0 6 1, days 6 0 0)

/-- Art. 76 table, as printed. The minimum period of arresto mayor reads
"From 1 to 2 months", so it starts at day 30, one day before Art. 27's range. -/
@[reducible] def period : Divisible → Period → Days × Days
  | .reclusionTemporal, .minimum => (days 12 0 1, days 14 8 0)
  | .reclusionTemporal, .medium => (days 14 8 1, days 17 4 0)
  | .reclusionTemporal, .maximum => (days 17 4 1, days 20 0 0)
  | .prisionMayor, .minimum => (days 6 0 1, days 8 0 0)
  | .prisionMayor, .medium => (days 8 0 1, days 10 0 0)
  | .prisionMayor, .maximum => (days 10 0 1, days 12 0 0)
  | .prisionCorreccional, .minimum => (days 0 6 1, days 2 4 0)
  | .prisionCorreccional, .medium => (days 2 4 1, days 4 2 0)
  | .prisionCorreccional, .maximum => (days 4 2 1, days 6 0 0)
  | .arrestoMayor, .minimum => (days 0 1 0, days 0 2 0)
  | .arrestoMayor, .medium => (days 0 2 1, days 0 4 0)
  | .arrestoMayor, .maximum => (days 0 4 1, days 0 6 0)
  | .arrestoMenor, .minimum => (days 0 0 1, days 0 0 10)
  | .arrestoMenor, .medium => (days 0 0 11, days 0 0 20)
  | .arrestoMenor, .maximum => (days 0 0 21, days 0 0 30)
  | .destierro, .minimum => (days 0 6 1, days 2 4 0)
  | .destierro, .medium => (days 2 4 1, days 4 2 0)
  | .destierro, .maximum => (days 4 2 1, days 6 0 0)

/-- Art. 71, scale no. 1, heaviest first. The pesos of the fine are not
part of a scale, so the entry carries 0. -/
@[reducible] def scale1 : List Penalty :=
  [ .indiv .death, .indiv .reclusionPerpetua, .div .reclusionTemporal,
    .div .prisionMayor, .div .prisionCorreccional, .div .arrestoMayor,
    .div .destierro, .div .arrestoMenor, .censure, .fine 0 ]

/-- Art. 71, scale no. 2, heaviest first. -/
@[reducible] def scale2 : List Penalty :=
  [ .perpetualAbsoluteDisqualification, .temporaryAbsoluteDisqualification,
    .suspension, .censure, .fine 0 ]

/-- Art. 70, the scale of severity for successive service, heaviest first. -/
@[reducible] def art70Scale : List Penalty :=
  [ .indiv .death, .indiv .reclusionPerpetua, .div .reclusionTemporal,
    .div .prisionMayor, .div .prisionCorreccional, .div .arrestoMayor,
    .div .arrestoMenor, .div .destierro,
    .perpetualAbsoluteDisqualification, .temporaryAbsoluteDisqualification,
    .suspension, .censure ]

end PhLaw.Penalty
