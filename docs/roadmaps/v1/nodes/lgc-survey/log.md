# Log: lgc-survey

- Wrote a temporary `data/lgc/instrument.json` so `tools/survey.py lgc` could run. Deleted before the commit (lgc-base owns it).
- E-Library fetch fails under `uv run` (Python 3.15 rejects the server chain: CERTIFICATE_VERIFY_FAILED). The same script under system `python3` (3.9) works with normal verification, so E-Library pages were saved with `python3 tools/survey.py lgc fetch ...`. No check was turned off.
- A bulk fetch of every RA page since 1991 to grep for "7160" was refused by the permission check, so it was not done. Completeness came from: the Lawphil index API (title terms: Sangguniang, Barangay, Local Government Units, Local Government Code of 1991, Republic Act No. 7160, internal revenue allotment, local officials, local taxes, real property, city charter), a pass over every RA title in `data/lexifina/laws.csv` after 1991-10-10 with local-government words, the "as amended by" notes on the Lawphil and Chanrobles copies of RA 7160 (only RA 8553 is noted), and web searches for repealing clauses that name RA 7160.
- The Lawphil index lists RA 8554 (a school conversion) under the Sec. 41(B) title. The real law is RA 8553. The RA 8554 page was fetched, read and deleted.
- Read and rejected: RA 10121, RA 11201, RA 9003 (no clause amends or repeals RA 7160; pages deleted). RA 7325, RA 9047, RA 9264, RA 10755 (charters and other laws, no RA 7160 section; pages deleted).
- RA 12001 was found only by reading its repealing clause (title names no Code section). RA 11683 has no publication line on any page; its date is the approval day, flagged.
