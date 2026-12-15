# Log: spl-survey

- `tools/survey.py <id>` reads `data/<id>/instrument.json`. spl-text owns those files, so I wrote a temporary one per id (title only) to run `search`, `fetch` and `verify`, then deleted them before committing. `survey.py verify` passed for all six with them; `tests/test_spl_survey.py` repeats the hash checks without them.
- `survey.py search` matches titles only. Candidates read from its output: RA 10640 for RA 9165; RA 10910, PD 677, PD 1288, BP 195 for RA 3019; none for the other four.
- PD 77 (lead from the brief) amends Sec. 1 of RA 5180, not RA 3019. Saved as a left-out page.
- RA 6713 (1989) Sec. 8 duplicates the asset statement of RA 3019 Sec. 7 but names no section of RA 3019 in its repealing clause. Saved as a left-out page.
- E-Library pages saved as `sc-elibrary-<id>.html` for the publication lines.
