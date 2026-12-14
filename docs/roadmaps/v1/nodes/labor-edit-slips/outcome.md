# labor-edit-slips outcome

Copies are Lawphil's consolidated Code (`pd442`), Chan Robles (`chanrobles-pd442`), legaldex (`legaldex-pd442`, `legaldex-advisory1-2015`), and the E-Library page of the law itself.

## Fixed

| Slip | Copies that print the true word | Where fixed |
|---|---|---|
| Art. 212(d) "am," for "any" | `pd442`, `chanrobles-pd442` (also `legaldex-pd442`, `legaldex-advisory1-2015`) | base correction; PD 643 and BP 227 edit texts and correction lists |
| Art. 218(b) "testily" for "testify" | same four | base correction; BP 227 and RA 6715 |
| Art. 241(k) "that" for "than" | same four | base correction; PD 850 and RA 6715 |
| Art. 241(n) "lie" for "be" | same four | base correction; PD 850 and RA 6715 |
| Art. 244 "employees" for "employers" (EO 111) | `sc-elibrary-eo111`, `pd442`, `chanrobles-pd442` (also both legaldex copies) | EO 111 edit text and correction (source `sc-elibrary-eo111`) |
| Arts. 265 and 277 "Labor and Management" (RA 6715) | `sc-elibrary-ra6715`, `pd442`, `chanrobles-pd442`, `legaldex-advisory1-2015` | RA 6715 edit text and corrections (source `sc-elibrary-ra6715`) |
| Art. 82 quotation marks (PD 850) | `pd850.html` itself: opens `"Field personnel"`, the last mark closes the block | PD 850 edit text: mark restored, block mark dropped; no word changed, no correction entry |

## Kept

- Art. 218(a) "die Secretary": only `legaldex-pd442` prints "the". The other pages hold the later paragraph without the clause.
- EO 47 Art. 215 "there for two": only `sc-elibrary-eo47` prints "three". The EO 252 pages print "three for two" but it is another law's sentence.
- RA 9347 Art. 214 "eight": only `sc-elibrary-ra9347` prints "eighth". Lawphil and the legaldex 2015 copy print "eight".

## Files touched

- `data/labor/corrections.json` (32 to 36 corrections), `tests/test_labor_base.py` (count 36).
- `data/labor/edits/{pd643,bp227,pd850,ra6715,eo111}.json`.
- Regenerated: `data/labor/versions/**`, `PhLaw/Labor/**`, `Audit.lean`, `README.md`, `FINDINGS.md`.
- `PhLaw/Findings/LaborTypos.lean`, `data/findings/labor-typos.json`: 4 findings joined or became corrected lists (fix16 to fix23), `labor-typo-base-slips-in-edits`, `-art82-`, `-eo111-` and `-ra6715-` replaced by `labor-typo-edit-slips-corrected` and `labor-typo-art218-die-secretary`.
- Outside the brief's paths: `PhLaw/Findings/LaborRefs.lean` and `data/findings/labor-refs.json`.

## Cites moved

- `art212_am`, `art218_testily`, `art241_than`, `art241_lie` became `fix16_art212` to `fix19_art241` (corrected words).
- `art82_field`, `art82_end` became `fix20_art82`; `art244_employees` became `fix21_art244`; `art265_mgmt`, `art277_mgmt` became `fix22_art265`, `fix23_art277`.
- New `art218_die` for the kept slip.
- `art265_balloting` in `LaborRefs` now quotes "Department of Labor and Employment". Its claim holds.
