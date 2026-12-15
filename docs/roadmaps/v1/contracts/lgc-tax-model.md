---
name: lgc-tax-model
version: 2
status: frozen
audience: public
approved: 2026-12-15
defined_by: lgc-tax
---

# Contract: lgc-tax-model

## Purpose

The Local Government Code's limits on local taxes, as computable Lean functions over today's text (2024-07-05), with proved properties and the places where the Code meets the NIRC and the Constitution. Read by people who want the ceiling a province, city or municipality may levy, and by findings. Every function returns the statutory maximum: the Code sets ceilings, and the local ordinance picks the rate under them.

## Design

- **Usage**:

  ```lean
  open PhLaw.Lgc.Tax
  #eval rptCap .province              -- some 10000   (1% in parts per million)
  #eval rptCap .municipality          -- none         (outside Metro Manila it levies no basic tax)
  #eval businessCap .retailer .municipality 50_000_000   -- the Sec. 143(d) ceiling on P500,000 of sales
  #eval businessCap .retailer .city 50_000_000           -- the same, raised by Sec. 151 (the worker fills in both values from the text)
  #eval iraShare 3                    -- 40
  ```

- **Items**:
  - `Centavos`, `Ppm`: money in centavos; rates in parts per million, so the Code's "thirty-seven and a half percent (37 1/2%) of one percent (1%)" (3750 ppm) is exact.
  - `Lgu`: `province`, `municipality`, `mmMunicipality` (a municipality within Metropolitan Manila, which the real property sections treat like a city) and `city`.
  - `franchiseCap (newBusiness : Bool) : Ppm`: Sec. 137, of gross receipts, or of capital investment for a new business.
  - `professionalCap : Centavos`: Sec. 139, P300.
  - `amusementCap : Ppm`: Sec. 140(a) today. Its 1992 rate is a cited fact in a finding, not a parameter.
  - `BizClass`: the classes of Sec. 143 (a) to (h): manufacturers, wholesalers, essential-commodity sellers, retailers, contractors, banks and financial institutions, peddlers, and others.
  - `businessCap (c : BizClass) (lgu : Lgu) (gross : Centavos) : Option Centavos`: the annual business tax ceiling on the preceding year's gross sales or receipts. A municipality uses Sec. 143's schedules as printed, row by row; a city may go 50% higher (Sec. 151); a province levies no Sec. 143 tax (`none`). Rounding is up to the centavo, as for `labor-pay`. A sales figure in no printed row is `none`.
  - `cityRate (municipal : Nat) : Nat`: Sec. 151's ceiling, `municipal * 3 / 2` rounded down, and not applied to professional or amusement taxes.
  - `adjusted (rate : Nat) : Nat` and `mayAdjust (lastYear thisYear : Nat) : Bool`: Sec. 191, at most 10% above the Code's rate, not oftener than once every five years.
  - `rptCap : Lgu → Option Ppm`: Sec. 233, 1% for a province, 2% for a city or a Metro Manila municipality, `none` for another municipality. `sefRate : Ppm`: Sec. 235, 1%.
  - `PropClass` and `assessmentLevel (k : PropClass) (marketValue : Centavos) : Option Ppm`: Sec. 218's tables, row by row.
  - `rptDue (lgu : Lgu) (k : PropClass) (marketValue : Centavos) : Option Centavos`: the most a year's basic tax plus SEF levy can be: market value times assessment level times (`rptCap` + `sefRate`), rounded up.
  - `iraShare (year : Nat) : Nat`: Sec. 284, 30, 35, then 40 percent by year of effectivity, and the floor of 30 the proviso keeps.
  - Theorems: `businessCap_city_ge` (a city's ceiling is at least the municipality's), `businessCap_mono` (more gross, no lower ceiling, within each schedule), `rptCap_city_double` (a city's basic rate cap is twice a province's), `adjusted_le` (an adjusted rate is at most 110%), `iraShare_floor` (never under 30).

- **Follows**: `labor-pay-model` (ceilings as functions, rounding up, centavos) and `tax-model` (schedule rows read field by field, `none` for a gap in a printed table).
- **Why each part exists**: each function is one ceiling a local treasurer or taxpayer needs; `Lgu` exists because the same tax has a different ceiling by level; `Ppm` exists because the Code writes fractions of one percent.
- **Left out**:
  - Fees and charges (Secs. 147 to 155 other than Sec. 151's rate rule), community tax (Secs. 156 to 164), barangay taxes and idle land tax: later, if wanted.
  - Which taxes an ordinance actually levies, and rulings on the share in national taxes (case law, including the 2018 and 2019 rulings on the allotment base).
  - History: only today's text. The Code's history stays in the instrument; findings may cite older versions.

## Interface

```lean
namespace PhLaw.Lgc.Tax

abbrev Centavos := Nat
abbrev Ppm := Nat

inductive Lgu where
  | province | municipality | mmMunicipality | city
  deriving DecidableEq, Repr

inductive BizClass where
  | manufacturer | wholesaler | essential | retailer | contractor | bank | peddler | other
  deriving DecidableEq, Repr

inductive PropClass where
  | residential | agricultural | commercial | industrial | mineral | timberland
  | machinery | special
  deriving DecidableEq, Repr

def franchiseCap (newBusiness : Bool) : Ppm
def professionalCap : Centavos
def amusementCap : Ppm
def businessCap (c : BizClass) (lgu : Lgu) (gross : Centavos) : Option Centavos
def cityRate (municipal : Nat) : Nat
def adjusted (rate : Nat) : Nat
def mayAdjust (lastYear thisYear : Nat) : Bool
def rptCap : Lgu → Option Ppm
def sefRate : Ppm
def otherNircCap (lgu : Lgu) (gross : Centavos) : Option Centavos
def assessmentLevel (k : PropClass) (marketValue : Centavos) : Option Ppm
def landLevel : PropClass → Option Ppm
def machineryLevel : PropClass → Option Ppm
def rptDueAt (lgu : Lgu) (level : Ppm) (marketValue : Centavos) : Option Centavos
def rptDue (lgu : Lgu) (k : PropClass) (marketValue : Centavos) : Option Centavos
def iraShare (year : Nat) : Nat

theorem businessCap_city_ge (c : BizClass) (g m t : Nat) :
  businessCap c .municipality g = some m → businessCap c .city g = some t → m ≤ t
theorem businessCap_mono (c : BizClass)
    (hc : c = .manufacturer ∨ c = .wholesaler ∨ c = .bank ∨ c = .peddler) (lgu : Lgu)
    {g g' a b : Nat} (hg : g ≤ g') (ha : businessCap c lgu g = some a)
    (hb : businessCap c lgu g' = some b) : a ≤ b
theorem rptCap_city_double : rptCap .city = (rptCap .province).map (2 * ·)
theorem adjusted_le (r : Nat) : adjusted r * 10 ≤ r * 11
theorem iraShare_floor (y : Nat) : 30 ≤ iraShare y
end PhLaw.Lgc.Tax
```

## Behavior

- Every number is tied by `cite` to the section's text at 2024-07-05.
- Where two texts give different answers (Sec. 152(c) and RA 11032; Sec. 140's rate before and after RA 9640; the copies of Sec. 143's figures; Sec. 284's "national internal revenue taxes" against the Constitution's "national taxes" in Art. X Sec. 6), the model follows the Code's printed text and a finding states the difference. No case law.
- `businessCap` for a `PropClass` or sales row the text does not print returns `none`, never a guess.
- `businessCap .other` is `none`: Sec. 143(h) prints a figure only for a business already subject to a NIRC tax, and `otherNircCap` gives that 2%.
- `businessCap .retailer` is `none` in the barangays' range under the Sec. 143(d) proviso and Sec. 152(a): P30,000 or less for a municipality or Metro Manila municipality, P50,000 or less for a city.
- `businessCap .essential` is half of the largest of the (a), (b) and (d) figures, without the barangay proviso. The Code does not say which applies; a finding records it.
- `mmMunicipality` takes the city's 3/2 factor under Sec. 144. The 3/2 applies to the exact amount, rounded up to the centavo once, so a city's ceiling is never below a municipality's.
- `assessmentLevel` is Sec. 218(b)'s buildings table, the only one that varies by value; mineral, machinery and special are `none` there. `landLevel` is Sec. 218(a), `machineryLevel` Sec. 218(c), and `rptDueAt` computes the tax at any level. "Not over X" reads as "X or less".
- `businessCap_mono` holds for manufacturers, wholesalers, banks and peddlers only. The retailer ceiling halves just above P400,000, and the top contractor row is below the row under it; findings record both.
- `iraShare 0` is 30.

## Changes

- v1: initial.
- v2: from what `lgc-tax` found in the text: `otherNircCap`, `landLevel`, `machineryLevel`, `rptDueAt`; `businessCap_mono` restricted to the classes whose schedules rise; the `.other`, barangay-range and `.essential` rules; `mmMunicipality` under Sec. 144; the rounding rule; `iraShare 0`. `approved:` cleared until the user agrees.
