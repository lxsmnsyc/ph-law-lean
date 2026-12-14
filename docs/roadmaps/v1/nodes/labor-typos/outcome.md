# labor-typos outcome

## Built

- 15 new corrections in `data/labor/corrections.json` (32 in all), each with two other copies. Base text, `data/labor/versions/**`, `PhLaw/Labor/**` and the roots regenerated with the repo tools (`parse_labor.py`, `replay.py labor`, `gen_lean.py labor`, `gen_numbering.py`, `gen_refs.py`, `gen_root.py`, `audit.sh`, `readme.py`). The numbering and refs files did not change.
- `PhLaw/Findings/LaborTypos.lean` and `data/findings/labor-typos.json`: 9 findings.
- New saved page `data/labor/sources/chanrobles-pd442.html` (Chan Robles' consolidated Code, sha256 in `SHA256SUMS`).
- `tests/test_labor_base.py`: the correction count is 32 (was 17). `tests/test_labor_survey.py`: `BASE_COPIES` lists `chanrobles-pd442.html`.

## Corrections (copies: two of Lawphil `pd442`, `chanrobles-pd442`, `legaldex-pd442`; for PD 570-A text `pd570a`, `chanrobles-pd570a`)

Art. 29 issued to used; 45 us to as; 53 aye to age; 103 arc to are; 108 lo to to; 114 m to in; 137 he to be; 144 househelpcr to househelper; 167 mid to and; 209-y twelft to twelfth (PD 570-A text, copies `pd570a` and `chanrobles-pd570a`); 227 it to if; 249 oilier to other; 273 or to of; 284 us-one to as one; 288 or to of (PD 570-A text). The two copies of each are in the `copies` field. Art. 29, 288 and 284 are words, not slips of one letter; see `corrections.json`. Review: Art. 52 ((Vi)), 167-a (docs) and 187-b (he) were removed: Lawphil's and Chan Robles' consolidated pages do not print the 1974 sentence of those articles (PD 626 and PD 850 replaced it), so only one copy confirms them; they are now in `labor-typo-base-slips-one-copy`. For Arts. 45, 53 and 167 the `copies` field names legaldex, which prints the 1974 sentence, and Lawphil, whose amended text keeps the same words. No existing finding, cite or quote broke.

## Leads and results

- About 25 base garbles: 15 corrected (above); `am` (212), `die` and `testily` (218), `that` and `lie` (241) not corrected (below). 16 kept as printed because only one copy confirms them (Arts. 52 (Vi), 120 twice, 124-a, 139, 167-a docs, 176, 187-b "hanks" and "he", 192, 203, 208-k, 209-q, 212 "arc", 296, 299 hyphen): finding `labor-typo-base-slips-one-copy`.
- Art. 212 `am`, Art. 218 `die` and `testily`, Art. 241 `that` and `lie`: three copies print the right words, but the edit texts of PD 643, PD 850, BP 227 and RA 6715 carry the same slips, and `tests/test_labor_edits.py::test_replaced_text_is_printed_in_the_law` ties edit text to the base text. I made these corrections first, the test failed, and I took them out. Finding `labor-typo-base-slips-in-edits` (the `die` in Art. 218 is in the statement only, the cite quotes the words that persist). Follow-up: correct `pd643.json`, `pd850.json`, `bp227.json`, `ra6715.json` and `corrections.json` together.
- Art. 284 "us-one": corrected. Art. 253 "exists"/"or": finding `labor-typo-art253-exists-or` (not a correction: the words are grammatical; four copies print "is").
- Art. 82 stray quotation marks: finding `labor-typo-art82-quotation-marks`; the cause is the edit file of PD 850 (it dropped the mark that opens "Field personnel").
- EO 47 Art. 215: finding `labor-typo-eo47-art215-there-for-two`. The data follows Lawphil's EO 47 page; E-Library prints "three". One copy only, so not changed.
- EO 111 Art. 244: finding `labor-typo-eo111-art244-employees`. Three copies print "employers" but the text is in `data/labor/edits/eo111.json`, which this node may not edit.
- RA 9347: finding `labor-typo-ra9347-art214-eight` (data has Lawphil's "eight"; E-Library prints "eighth"). The other Lawphil slips ("Chairmans", "extent", "7", "preperably") are in text that RA 10741 later replaced.
- "Department of Labor and Management" (Arts. 265, 277): finding `labor-typo-ra6715-labor-and-management`; E-Library, Lawphil consolidated and Chan Robles print "Employment".
- Art. 167 word differences from Lawphil (for example (y) "preceding"/"following"): not examined one by one; Art. 167 text of 1980 onward is PD 1641 and EO 179 and has no second copy saved. Left undone.
- Rejected: "Maunday" (a spelling), "Muntinglupa", plurals and modern words in legaldex, Lawphil and Chan Robles (copy editing), "Any such sum"/"item", "on"/"or retained basis", "not"/"nor more than two hundred" and "Non-fee"/"No fee-charging" in PD 570-A (Lawphil and Chan Robles agree with each other against E-Library as whole words; they may be the Act's words), RA 9347 "Chairmans" and similar (replaced text).

## Findings

- `labor-typo-base-corrected`: the 15 corrected words.
- `labor-typo-base-slips-one-copy`: 16 slips kept, one confirming copy.
- `labor-typo-base-slips-in-edits`, `labor-typo-art253-exists-or`, `labor-typo-art82-quotation-marks`, `labor-typo-eo47-art215-there-for-two`, `labor-typo-eo111-art244-employees`, `labor-typo-ra9347-art214-eight`, `labor-typo-ra6715-labor-and-management`.

## Cost (`/usr/bin/time -l lake env lean PhLaw/Findings/LaborTypos.lean -o /dev/null`, warm)

671 MB peak RSS, 0.37 s user CPU.

## For the orchestrator

Words are better settled by an edit file change that is not in this node: `eo111.json` Art. 244 "employees" to "employers" (three copies), `pd850.json` Art. 82 quotation marks, and the four edit files of the previous item. EO 47 "there" and RA 9347 "eight" have one E-Library copy against one Lawphil copy.

## Files edited outside the brief's paths and the authorized list

`tests/test_labor_base.py` (count 17 to 32).

## Checks

See the end of this file.

After review (3 corrections removed): `lake build` (521 jobs) passes. `uv run pytest -q`: 2116 passed, 0 failed, 7 skipped. `bash tools/audit.sh`: 1305 names use only Classical.choice, Quot.sound, propext. `uv run python tools/readme.py --check` passes.

## Orchestrator notes after review (2026-12-15)

- The reviewer removed three corrections (Arts. 52, 167-a, 187-b) that only one copy of the 1974 sentence confirms; they are in `labor-typo-base-slips-one-copy`. 15 new corrections remain, 32 in all.
- Finding statements no longer name the University of Minnesota copy, which is not saved under `data/labor/sources/`. Each finding rests on saved copies only. Art. 82: Chan Robles prints '"Field personnel" refer to', not "shall refer to".
- Edit-file misprints left for a follow-up (they sit in other nodes' edit files): EO 111 Art. 244 "employees" (three copies print "employers"), PD 850 Art. 82 quotation marks, and the Arts. 212, 218 and 241 slips repeated in PD 643, PD 850, BP 227 and RA 6715.
