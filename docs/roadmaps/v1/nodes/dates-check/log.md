# dates-check log

- Fetched `data/laws.csv` and the README at commit 204a42f. Saved the CSV and its SHA-256 in `data/lexifina/`.
- Key rule: `act-N`, `ra-N`, `pd-N`, `bp-N`, `ca-N`; executive orders are `eo-N-YEAR`. A first pass without the year wrongly listed EO 62, 187, 191, 200, 209, 272 as missing.
- First count: 135 dates, 82 match, 32 differ, 21 missing.
- Fetched the E-Library page of each differing law (plain curl) and read its publication line. officialgazette.gov.ph answers 403 (Cloudflare); not retried.
- Rule used for a fix: the clause names the publication; the E-Library line gives the first date that meets it; effective = that date + 15 days (as the rest of the repo).
- Fixed 16 dates. The replay order of EO 191 moved, which changed the RPC history findings (Art. 125 and the death-penalty steps).
- `tools/gen_mutation.py` had to run too: `PhLawTest/Mutation/Data.lean` holds the RPC steps and failed to build until regenerated.
- `tests/test_amendments.py` and `tests/test_nirc_survey.py` need the amendment lists sorted by effective date; re-sorted after the fixes.
