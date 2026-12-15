import PhLaw.Lgc.Tax
import PhLaw.Const
import PhLaw.Nirc.Title04
import PhLaw.Nirc.Title05

/-!
# Findings from the local tax model: `PhLaw.Lgc.Tax`

Places where the Local Government Code, read as in force on 2024-07-05, gives two answers, leaves
a gap that the model has to choose over, or meets a text outside it (the National Internal Revenue
Code on 2026-04-09, the Constitution, a law the repo does not hold). Each finding quotes the text
with a dated `cite`, so a changed text breaks the build. The theorems state what the readings give.
None says how a court reads the text, and none uses case law.

RA 11032 and RA 9485 are not instruments of this repo. The saved page of RA 11032
(`data/lgc/sources/ra11032.html`) is the only source for what they say, and the finding that names
them says so.
-/

namespace PhLaw.Findings.LgcTax
open PhLaw PhLaw.lgc PhLaw.Lgc.Tax

/-! ## 1. RA 11032 amends Sec. 152(c) "accordingly" and prints no text -/

cite clearance152c_1992 : sec152 at 1992-01-01 says "(c) Barangay Clearance. - No city or municipality may issue any license or permit for any business or activity unless a clearance is first obtained from the barangay where such business or activity is located or conducted. For such clearance, the sangguniang barangay may impose a reasonable fee. The application for clearance shall be acted upon within seven (7) working days from the filing thereof."
cite clearance152c_2024 : sec152 at 2024-07-05 says "(c) Barangay Clearance. - No city or municipality may issue any license or permit for any business or activity unless a clearance is first obtained from the barangay where such business or activity is located or conducted. For such clearance, the sangguniang barangay may impose a reasonable fee. The application for clearance shall be acted upon within seven (7) working days from the filing thereof."

/-- Sec. 152 has one version, the Code's own. No amending law is applied to it, so its paragraph (c)
reads the same in 1992 and in 2024. -/
theorem sec152_one_version : sec152.history.length = 1 ∧ sec152.history.map (·.law) = ["ra7160"] := by
  decide +kernel

/-! ## 2. Sec. 140's amusement tax rate: 30% before RA 9640, 10% after -/

cite amusement140_1992 : sec140 at 1992-01-01 says "at a rate of not more than thirty percent (30%) of the gross receipts from admission fees"
cite amusement140_2009 : sec140 at 2009-08-25 says "at a rate of not more than ten percent (10%) of the gross receipts from the admissions fees"
cite amusement140_2024 : sec140 at 2024-07-05 says "at a rate of not more than ten percent (10%) of the gross receipts from the admissions fees"

/-- The rate before RA 9640, in parts per million. -/
def amusement1992 : Ppm := 300_000

/-- Sec. 140 has two versions, 1992-01-01 and RA 9640's, which takes effect on 2009-08-25. The model
keeps today's 10%, a third of the 1992 rate. -/
theorem amusement_rate_cut :
    sec140.history.map (·.law) = ["ra7160", "ra9640"] ∧
    amusementCap = 100_000 ∧ 3 * amusementCap = amusement1992 := by
  decide +kernel

/-! ## 3. Sec. 284 shares "national internal revenue taxes"; the Constitution shares "national taxes" -/

cite ira284_base : sec284 at 2024-07-05 says "Local government units shall have a share in the national internal revenue taxes based on the collection of the third fiscal year preceding the current fiscal year as follows:"
cite ira284_floor : sec284 at 2024-07-05 says "but in no case shall the allotment be less than thirty percent (30%) of the collection of national internal revenue taxes"
cite const_share : const.art10.sec6 says "Local government units shall have a just share, as determined by law, in the national taxes which shall be automatically released to them."

/-- The percent by year of effectivity that the model reads from Sec. 284, and the floor. -/
theorem ira_years : iraShare 1 = 30 ∧ iraShare 2 = 35 ∧ iraShare 3 = 40 ∧ iraShare 50 = 40 ∧
    (∀ y, 30 ≤ iraShare y) :=
  ⟨by decide, by decide, by decide, by decide, iraShare_floor⟩

/-! ## 4. Sec. 133 bars taxes that the NIRC levies; Sec. 143 taxes the same sales and receipts -/

cite bar133a : sec133 at 2024-07-05 says "(a) Income tax, except when levied on banks and other financial institutions;"
cite bar133h : sec133 at 2024-07-05 says "(h) Excise taxes on articles enumerated under the National Internal Revenue Code, as amended, and taxes, fees or charges on petroleum products;"
cite bar133i : sec133 at 2024-07-05 says "(i) Percentage or value-added tax (VAT) on sales, barters or exchanges or similar transactions on goods or services except as otherwise provided herein;"
cite other143h_nirc : sec143 at 2024-07-05 says "Provided, That on any business subject to the excise, value-added or percentage tax under the National Internal Revenue Code, as amended, the rate of tax shall not exceed two percent (2%) of gross sales or receipts of the preceding calendar year."
cite bank143f_again : sec143 at 2024-07-05 says "On banks and other financial institutions, at a rate not exceeding fifty percent (50%) of one percent (1%) on the gross receipts of the preceding calendar year"
cite nirc116 : nirc.sec116 at 2026-04-09 says "a tax equivalent to three percent (3%) of his gross quarterly sales"
cite nirc106 : nirc.sec106 at 2026-04-09 says "a value-added tax equivalent to twelve percent (12%) of the gross sales of the goods or properties sold, bartered or exchanged"
cite nirc121 : nirc.sec121 at 2026-04-09 says "There shall be collected a tax on gross receipts derived from sources within the Philippines by all banks and non-bank financial intermediaries"
cite nirc121_5 : nirc.sec121 at 2026-04-09 says "Maturity period is five years or less | 5%"
cite nirc121_1 : nirc.sec121 at 2026-04-09 says "Maturity period is more than five years | 1%"

/-- The local ceiling under Sec. 143(h), 2% of the gross, is under the NIRC's 3% of gross sales
of Sec. 116 for every gross; and a bank's local ceiling under Sec. 143(f), 0.5% of the gross
receipts, is under the lower NIRC rate of Sec. 121(a) on lending receipts, 1%. Sec. 121(b) puts
dividends at 0%, which Sec. 143(f) also reaches, so this holds for lending receipts only. -/
theorem local_under_nirc (g : Nat) :
    (otherNircCap .municipality g).getD 0 ≤ ceilDiv (g * 30_000) 1_000_000 ∧
    (businessCap .bank .municipality g).getD 0 ≤ ceilDiv (g * 10_000) 1_000_000 := by
  have h1 : otherNircCap .municipality g = some (ceilDiv (g * 20_000) 1_000_000) := by
    simp [otherNircCap, factor, Row.val]
  have h2 : businessCap .bank .municipality g = some (ceilDiv (g * 5000) 1_000_000) := by
    simp [businessCap, factor, capCore, Row.val]
  rw [h1, h2, Option.getD_some, Option.getD_some]
  exact ⟨ceilDiv_mono _ (by omega), ceilDiv_mono _ (by omega)⟩

/-- A business with no tax of the NIRC has no printed ceiling in Sec. 143(h), so `businessCap`
is `none` for it, while `otherNircCap` has the 2%. -/
theorem other_has_no_ceiling : businessCap .other .municipality 100_000_000 = none ∧
    otherNircCap .municipality 100_000_000 = some 2_000_000 ∧ otherNircCap .province 100_000_000 = none := by
  decide

/-! ## 5. A city may exceed the province's rate by 50% (Sec. 151); its basic real property rate is double (Sec. 233) -/

cite city151_first : sec151 at 2024-07-05 says "Except as otherwise provided in this Code, the city, may levy the taxes, fees, and charges which the province or municipality may impose"
cite city151_rate : sec151 at 2024-07-05 says "The rates of taxes that the city may levy may exceed the maximum rates allowed for the province or municipality by not more than fifty percent (50%) except the rates of professional and amusement taxes."
cite rpt233_prov : sec233 at 2024-07-05 says "(a) In the case of a province, at the rate not exceeding one percent (1%) of the assessed value of real property; and"
cite rpt233_city : sec233 at 2024-07-05 says "(b) In the case of a city or a municipality within the Metropolitan Manila Area, at the rate not exceeding two percent (2%) of the assessed value of real property."

/-- Sec. 151 puts a city's ceiling at 150% of the province's 1%, 1.5%. Sec. 233(b) prints 2%. The
model follows Sec. 233 for the basic tax (`rptCap`) and keeps Sec. 151's rule in `cityRate`. -/
theorem city_rpt_two_answers :
    cityRate ((rptCap .province).getD 0) = 15_000 ∧ rptCap .city = some 20_000 ∧
    cityRate ((rptCap .province).getD 0) < (rptCap .city).getD 0 := by
  decide

/-! ## 6. Sec. 143(d): a retailer's ceiling falls by half at P400,000.01 -/

cite retail143d_rows : sec143 at 2024-07-05 says "P400,000.00 or less | 2%\nmore than P400,000.00 | 1%"

/-- The rate applies to the whole gross, not only to the part above P400,000.00. A municipality's
ceiling is P8,000.00 on P400,000.00 and P4,000.01 on P400,000.01. -/
theorem retail_cliff :
    businessCap .retailer .municipality 40_000_000 = some 800_000 ∧
    businessCap .retailer .municipality 40_000_001 = some 400_001 ∧
    businessCap .retailer .city 40_000_000 = some 1_200_000 ∧
    businessCap .retailer .city 40_000_001 = some 600_001 := by
  decide

/-! ## 7. Sec. 143(e): a contractor's ceiling falls at P2,000,000.00 -/

cite contr143e_prev : sec143 at 2024-07-05 says "1,000,000.00 or more but less than | 2,000,000.00 | 11,500.00"
cite contr143e_top : sec143 at 2024-07-05 says "2,000,000.00 or more | at a rate not exceeding fifty percent (50%) of one percent (1%)"

/-- Fifty percent of one percent of P2,000,000.00 is P10,000.00, under the P11,500.00 of the row
below. The other schedules do not drop (`PhLaw.Lgc.Tax.businessCap_mono`). -/
theorem contractor_cliff :
    businessCap .contractor .municipality 199_999_999 = some 1_150_000 ∧
    businessCap .contractor .municipality 200_000_000 = some 1_000_000 ∧
    businessCap .contractor .city 199_999_999 = some 1_725_000 ∧
    businessCap .contractor .city 200_000_000 = some 1_500_000 := by
  decide

/-! ## 8. Sec. 143(d)'s proviso gives barangays the retailers of P30,000 or less (municipality), P50,000 or less (city) -/

cite brgy143d : sec143 at 2024-07-05 says "Provided, however, That barangays shall have the exclusive power to levy taxes, as provided under Section 152 hereof, on gross sales or receipts of the preceding calendar year of Fifty thousand pesos (P50,000.00) or less, in the case of cities, and Thirty thousand pesos (P30,000.00) or less, in the case of municipalities."
cite brgy152a : sec152 at 2024-07-05 says "(a) Taxes - On stores or retailers with fixed business establishments with gross sales of receipts of the preceding calendar year of Fifty thousand pesos (P50,000.00) or less, in the case of cities and Thirty thousand pesos (P30,000.00) or less, in the case of municipalities, at a rate not exceeding one percent (1%) on such gross sales or receipts."

/-- In the barangays' range a city or municipality has no ceiling on a retailer (`none`), and one
centavo above it has the 2% of Sec. 143(d). Sec. 152(a) caps the barangay at 1% in the same range.
A Metropolitan Manila municipality takes the municipality's figure. -/
theorem retail_barangay_range :
    businessCap .retailer .municipality 3_000_000 = none ∧
    businessCap .retailer .municipality 3_000_001 = some 60_001 ∧
    businessCap .retailer .city 5_000_000 = none ∧
    businessCap .retailer .city 5_000_001 = some 150_001 ∧
    businessCap .retailer .mmMunicipality 3_000_000 = none ∧
    businessCap .retailer .mmMunicipality 3_000_001 = some 90_001 := by
  decide

/-! ## 9. Sec. 143(c) halves "the rates prescribed under subsection (a), (b) and (d)" and does not say which -/

cite essential143c_text : sec143 at 2024-07-05 says "On exporters, and on manufacturers, millers, producers, wholesalers, distributors, dealers or retailers of essential commodities enumerated hereunder at a rate not exceeding one-half (½) of the rates prescribed under subsection (a), (b) and (d) of this Section:"

/-- On P100,000.00 of sales the three schedules give P2,200.00, P1,870.00 and P2,000.00. The model
takes half of the most, P1,100.00, which is a ceiling whichever of the three applies. -/
theorem essential_which :
    businessCap .manufacturer .municipality 10_000_000 = some 220_000 ∧
    businessCap .wholesaler .municipality 10_000_000 = some 187_000 ∧
    businessCap .retailer .municipality 10_000_000 = some 200_000 ∧
    businessCap .essential .municipality 10_000_000 = some 110_000 := by
  decide

/-! ## 10. Sec. 144 and Sec. 151 give the same 50% to Metropolitan Manila municipalities and to cities -/

cite mm144_text : sec144 at 2024-07-05 says "The municipalities within the Metropolitan Manila Area may levy taxes at rates which shall not exceed by fifty percent (50%) the maximum rates prescribed in the preceding section."

/-- Sec. 144 raises the rates of the preceding section (Sec. 143) by 50% for a municipality within
Metropolitan Manila. For every class but retailers, whose barangay range differs, its ceiling is
a city's. Sec. 144 does not reach the other taxes of a municipality, which Sec. 151 gives a city. -/
theorem mm_is_city (c : BizClass) (hc : c ≠ .retailer) (g : Nat) :
    businessCap c .mmMunicipality g = businessCap c .city g :=
  businessCap_mm_city c hc g

end PhLaw.Findings.LgcTax
