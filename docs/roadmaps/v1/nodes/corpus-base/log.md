# Log: corpus-base

- Fetched the page with curl, then wrote `tools/fetch_base.py` (urllib, same user agent). 267240 bytes, windows-1252.
- Structure: one `<b>Article N.</b>` per article, heading in `<i>`. 367 articles plus the Preliminary Article (id 0).
- First scan found 15 errors and missed "inj uries" in Arts. 265 and 266 (my grep only looked at Art. 263).
- Lawphil watermark `1a&#x0448;phi1` sits in a `<cite>` in Art. 365. Fixed through corrections.json.
- Review fixes: kept centered lines inside articles (Art. 25), parsed tables as " | " rows (Art. 76), dropped the "Approved" line and the Art. 61 chapter tabulation, added 23 corrections (38 total), added tests.
- Rescanned all words with the word lists and a near-word check. New finds: Art. 29 "nave", Art. 303 "uninhabitted".
