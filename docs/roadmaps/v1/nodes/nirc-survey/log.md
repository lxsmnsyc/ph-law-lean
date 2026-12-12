# Log: nirc-survey

## Setup

- Branch `feat/nirc-survey`, reset to main f28ab85. No earlier work: no `data/nirc/amendments.json`, verify test absent.
- `tools/survey.py nirc` needs `data/nirc/instrument.json`, which `nirc-base` writes. I made a minimal local copy (title, unit Section, base ra8424) only to run the tool. It is not committed. `survey.py nirc verify` passes with it.
- Did not save the RA 8424 page and did not write `text.json`.

## Search method

1. `survey.py nirc search` (Lawphil index API, terms "National Internal Revenue Code", "8424"), plus my own queries on the same API for "Internal Revenue", "Tax Code", "Value-Added Tax", "excise tax", "income tax", "documentary stamp", "Tax Reform", "tax exemption", "Tax Incentives", "Corporate Recovery", "Ease of Paying". The index search misses laws whose title does not name the Code (RA 11256 is absent from Lawphil; RA 11534 and RA 11976 only came up on later terms).
2. Cross-check against two secondary lists: the list in the BIR footnote text quoted by a consolidated edition (RAs 8761, 9010, 9224, 9238, 9243, 9294, 9334, 9337, 9361, 9504, 9648, 10001, 10021, 10026, 10351, 10378, 10653, 10754, 10864, 10963, 11256, 11346, 11467, 11534) and the header of the Justitia consolidated edition (10963, 11256, 11346, 11467, 11534, 11976, 12066 and later). NTRC and Senate LDR pages gave 404 and 403.
3. Fetched each candidate page with `survey.py nirc fetch`, read the amendatory sections with small scratch scripts (kept outside the repo), and compared the sections each body amends with the title. Pages for laws left out were deleted again and removed from `SHA256SUMS`.

## Sources

- Lawphil statute pages for every listed law except RA 11256.
- RA 11256: not on Lawphil (404 on the guessed URL, not in the year index). Official Gazette and the Senate PDF return 403. Saved the digest.ph copy, which holds the full text and the approval date.
- Effectivity and publication dates not in the law: PwC Tax Alerts 25, 44; KPMG Special InTAX (Jan 2024, Sept 2021, Jun 2025, Mar 2026 and others); EY; VATupdate; Grant Thornton; Bloomberg Tax; PSE circular CN-2025-0028. These are web summaries, not saved pages.

## In (32 laws)

See `outcome.md` for the table. Counted as in when a section's text, number or existence changes.

## Out, with reasons

- RA 8761, RA 9010: amend Sec. 5 of RA 8424 (the date VAT on certain services starts), not a Code section. RA 9238 later repeals that item. Doubt flagged in outcome.
- RA 9182 (SPV Act), RA 9281 (amends RA 8435 Secs. 109, 112), RA 9335 (Attrition Act), RA 10708 (TIMTA), RA 10754 (amends RA 7277 Sec. 32): no Code section changed.
- RA 9480 (2007 amnesty): grants relief, no text change. RA 11213 is listed only because its Sec. 24 amends Sec. 270.
- EO 114 and EO 125 (2026): suspend excise under the Sec. 148 authority, no text change.
- RA 12316 is listed: its Sec. 1 rewrites Sec. 148.

## Judgment calls

- Renumbering (RA 9243, RA 11534): the contract has no renumber action. Listed by the id that holds new text; flagged.
- A repeal of a subsection (Sec. 34(K), Sec. 288(B) and (C)) is listed as `amend` of the section.
- Headings (RA 12253 Title VI, Chapter VII) are not modeled.
- Effective dates: own clause date where it names one; otherwise a reported publication date plus the clause; otherwise approved date with "publication date not found".
