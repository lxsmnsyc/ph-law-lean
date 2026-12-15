# Outcome: lgc-tax

The Code's local tax ceilings are Lean functions over the text of 2024-07-05, with proved properties and ten findings. Interface: `contracts/lgc-tax-model.md` v1.

## Built

- `PhLaw/Lgc/Tax.lean` (namespace `PhLaw.Lgc.Tax`): `Centavos`, `Ppm`, `Lgu`, `BizClass`, `PropClass`, `franchiseCap`, `professionalCap`, `amusementCap`, `businessCap`, `cityRate`, `adjusted`, `mayAdjust`, `rptCap`, `sefRate`, `assessmentLevel`, `rptDue`, `iraShare`, with the contract's signatures. Theorems: `businessCap_city_ge`, `rptCap_city_double`, `adjusted_le`, `iraShare_floor`, and `businessCap_mono`. Every number has a `cite` to the 2024-07-05 text. The three business schedules, the retailer table and the Sec. 218 tables are cited as whole blocks, so a changed row breaks the build.
- `PhLawTest/LgcTax.lean`: the contract's usage lines (`rptCap .province = some 10000`, `rptCap .municipality = none`, `iraShare 3 = 40`) and checks on every schedule, edge and rounding. Retailer values filled from the text: `businessCap .retailer .municipality 50_000_000 = some 500_000` (1% of P500,000, P5,000.00) and `.city` `some 750_000` (P7,500.00).
- `PhLaw/Findings/LgcTax.lean` and `data/findings/lgc-tax.json`: 10 findings.
- Shared: `PhLaw.lean` (`gen_root.py`), `Audit.lean` and `tools/audit_axioms.py` (the audit now reads every theorem and `cite` of `PhLaw/Lgc/Tax.lean`, as it reads the pay model), `README.md`, `FINDINGS.md` (`tools/readme.py`).

## Deviations from the contract

Signatures are as in the contract. Additions and readings:

- `businessCap_mono` holds for manufacturers, wholesalers, banks and peddlers only (hypothesis `hc`). Retailers (Sec. 143(d)) and contractors (Sec. 143(e)) drop at one point each, and essential commodities follow the retailer, so each has a finding with a proved example instead.
- `businessCap .other` is `none`: Sec. 143(h) prints a figure only for a business subject to a NIRC tax. `otherNircCap lgu gross` (new) gives that 2%.
- `businessCap .retailer` is `none` in the barangays' range (gross P30,000.00 or less for a municipality and a Metropolitan Manila municipality, P50,000.00 or less for a city), by Sec. 143(d)'s proviso.
- `businessCap .essential` is one-half of the most of the manufacturer, wholesaler and retailer figures (Sec. 143(c) does not say which applies), without the barangay proviso.
- `mmMunicipality` gets the city's factor 3/2 for Sec. 143 by Sec. 144. The contract named the municipality's Sec. 143 only; Sec. 144 is in the text.
- `assessmentLevel` is the table for buildings and other structures (the one by value). `PropClass` has no land/building distinction, so `landLevel` and `machineryLevel` (new) hold the tables of Sec. 218(a) and (c). Mineral, machinery and special have no building table, so `assessmentLevel` gives `none`; special classes depend on the actual use, which `PropClass` does not hold. `rptDueAt lgu level marketValue` (new) takes the level directly.
- Sec. 218 "Not over X" is read as "X or less" (a bound that holds X).
- `iraShare` year 0 is 30 (the floor); `iraShare_floor` holds for every year.
- A city's ceiling is the exact amount times 3/2, rounded up once (so it is never below the municipality's), not the rounded municipal amount times 3/2.

## Findings (`data/findings/lgc-tax.json`)

1. `lgc-tax-sec152c-ra11032` (history, Lean): RA 11032 Sec. 11 says Sec. 152(c) "is hereby amended accordingly" and prints no text; the Code's 152(c) is the same in 1992 and 2024 and Sec. 152 has one version. RA 11032 is not an instrument, so the statement gives its words as the saved page `data/lgc/sources/ra11032.html` prints them, and no `cite` checks them. The `quotes` are the Code's 152(c).
2. `lgc-tax-amusement-rate` (history, Lean): Sec. 140(a) 30% in 1992, 10% from RA 9640 (2009-08-25).
3. `lgc-tax-ira-national-taxes` (contradiction, Lean): Sec. 284 "national internal revenue taxes" against Art. X Sec. 6 "national taxes".
4. `lgc-tax-nirc-bar-133` (model, Lean): Sec. 133(a), (h), (i) against Sec. 143(f), (h) and NIRC Secs. 106, 116, 121; the model reads Sec. 143 as the exception of 133(i), subtracts no NIRC tax, and proves the local 2% and 0.5% are under the NIRC 3% and 1%.
5. `lgc-tax-city-rpt-151-233` (contradiction, Lean): Sec. 151 gives a city 1.5% (150% of 1%); Sec. 233(b) gives 2%.
6. `lgc-tax-retail-cliff` (model, Lean): the retail rate applies to the whole gross, so the ceiling halves at P400,000.01.
7. `lgc-tax-contractor-cliff` (model, Lean): the top contractor rate on P2,000,000.00 is P10,000.00, under the row below (P11,500.00).
8. `lgc-tax-retail-barangay-range` (model, Lean): Sec. 143(d) proviso with Sec. 152(a).
9. `lgc-tax-essential-which` (model, Lean): Sec. 143(c) halves (a), (b) and (d) without saying which.
10. `lgc-tax-mm-144-151` (model, Lean): Sec. 144 and Sec. 151 give the same 50%.

## Gotchas

- Sec. 143's printed figures are used as saved (302.00, 19,800.00, 6,500,000.00 in 143(a)); `lgc-typo-sec143-figures` records the other copies' figures. The 143(a) top row is continuous with the table as saved (37.5% of 1% of P6,500,000.00 is P24,375.00).
- The wholesaler's last printed rate reads "(1 %)" with a space; the cite keeps it.
- RA 9485 and RA 11032 are not in the repo as instruments. Nothing in the Lean files quotes them.
- A `simp only [Nat.mul_one, ...]` on a goal holding `Option.getD (some ..) 0` and big literals hung elaboration; `rw [Option.getD_some]` and `ceilDiv_mono` avoid it. `Row.val` returns `Nat`, not `Centavos`, because `omega` does not see through the `abbrev` in a goal's type.
- Elaboration: `PhLaw.Lgc.Tax` about 0.7 GB peak RSS.
