# Log: amendments-survey

- Branch renamed to `spike/amendments-survey`, reset to `main` (5c42e42).
- ChanRobles book 1 and 2 fetched (200). Their "(As amended by ...)" notes stop around 1990: no RA 7659 or later. 30 notes.
- Lawphil index pages load their rows from a JSON API (`https://lawphil.net/api/public/<module>?search=...`). The search matches titles only. Modules: `acts`, `commonwealth`, `republic`, `presidential`, `bataspambansa`, `execord`. `tools/survey.py search` queries it.
- Title search finds most laws, but misses laws whose title does not name the code. CA 273 (Art. 310, 1938) was found only because CA 417 cites it. Started a sweep over crime-name title terms, fetching each unseen page and grepping its text.
- Lawphil has no PD 1974 or PD 1996 (its PD list ends at PD 1912). Saved the ChanRobles pages instead.
- BP 872 is an energy law. ChanRobles cites "BP 872" for Arts. 210 and 211, but the bribery law is BP 871.
- RA 8353 Sec. 4 on Lawphil reads "Article 336 ... deemed amended, modified or repealed". Art. 336 (acts of lasciviousness) stays in the code. Art. 335 (old rape) is the article moved to 266-A. Listed as repeal of 335 and flagged.
- Implied repeal clauses ("inconsistent provisions are repealed or amended accordingly") are not counted as text changes: PD 1602 (Arts. 195-199), PD 1613 (Arts. 320-326-B), PD 1744 Sec. 2 (Arts. 321-322), PD 603 (Art. 80 "deemed modified"). Flagged for the gate.
- EO 59 (1986) repeals PD 1404, which had amended Art. 125. Listed as `restore` of 125.
- Act No. 4116 (1933) changes only title and chapter headings of Book One, Title Four. It names no article id. Not listed, and flagged.
- First sweep runs were killed after a few minutes. Rewrote the sweep to resume from cached results and ran it in batches. 54 title terms gave 723 unseen laws. Text grep found RA 8293 (express repeal of Arts. 188, 189) and RA 11862 (Art. 202 "deemed repealed"). PD 483, PD 533, PD 532, PD 449 and RA 9208/10364 have only qualified or broken repeal clauses, not listed.
- Final: 80 laws, 284 changes, 100 saved pages. `uv run pytest -q` 168 passed, 3 skipped. `survey.py verify` 0 failures.

## After review (contract v2)

- Rebased on main for `amendment-list` v2. Applied express repeal, implied repeal, restore, headings and publication-date rules to the whole list.
- Added RA 10667 (repeal 186, Sec. 55(a)), PD 483 (repeal 197, express item), RA 9346 (restore 81, repeals RA 8177) and EO 191 (restore 125, cited in EO 214).
- RA 8353: saved the ADB copy of the official text as `ra8353-adb.pdf`. Sec. 4 reads "Article 335". Lawphil's "336" is a transcription error.
- `survey.py fetch` now keeps `.pdf` for PDF URLs. A PDF first saved as `.html` was removed and refetched.
- Publication dates: 18 Supreme Court E-Library pages saved as `elib-*.html` for their publication lines. 19 laws now take `effective` from publication. EO 191, RA 8177 and RA 11594 have none found and keep approval.
- Second sweep: 47 more title terms, 3,734 laws, all pages fetched over several resumed runs. Grep for article numbers near "repeal" found PD 1179 (new PD 603 Art. 189 expressly repeals Art. 80). Grep for "<listed law> is hereby repealed" found only RA 9165 repealing RA 6425. No restore added for it: RA 6425 repealed Arts. 190-194 rather than amending them, and Admin Code Sec. 14 bars revival. Flagged for the gate.
- Tests added: restore follows a change, express repeals of amending laws restore every article, rejected laws not listed, effective date has a source.
- Final: 85 laws, 289 changes, 123 saved files. `uv run pytest -q` 196 passed, 2 skipped. `survey.py verify` 0 failures.

## Contract v3

- Rebased on main for `amendment-list` v3: restore only on express revival.
- Checked all 17 restores against the law's own words. EO 187 (Sec. 2 and the title) and EO 191 restore in words, and `evidence` now quotes them. EO 59 and RA 9346 only repeal an amending law, so both laws are dropped.
- Tests: the restore-rule test now checks that each restoring law quotes "restore" or "revive" words found in its saved page, and that EO 59, RA 9346 and RA 9165 are not listed.
- Final: 83 laws, 287 changes. `uv run pytest -q` 194 passed, 1 skipped. `survey.py verify` 0 failures.
