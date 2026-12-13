# civil-survey log

- 2026-12-13: branch `feat/civil-survey` reset to main. `data/civil/` did not exist; verify command had nothing to run.
- `tools/survey.py civil ...` needs `data/civil/instrument.json`, which `civil-base` owns. Wrote a minimal one locally to run `search`, `fetch-list`, `notes` and `verify`, and deleted it before committing.
- The brief's RA 386 URL (`ra1950/ra_386_1950.html`) is 404. The page is at `https://lawphil.net/statutes/repacts/ra1949/ra_386_1949.html`. It prints Art. 1146 as amended by PD 1755, with a note; the rest looks as enacted (Arts. 2, 78, 95, 376, 412 and the Family Code titles are the 1950 text).
- Lawphil index search ("Civil Code", "386", "Three Hundred Eighty-Six", "Family Code", "Article") found RA 6268, RA 6514, PD 1755, RA 9048, EO 209, EO 227 and FC-only laws.
- WIPO Lex lists the amending laws as PD 603, PD 1755, EO 200, EO 209.
- Read the amendatory and repealing clauses of: EO 209, EO 227, EO 200, RA 6268, RA 6514, PD 1755, PD 603, RA 6809, RA 8533, RA 9858, RA 10572 (title only), RA 9048, RA 10172, RA 11596, RA 11642, RA 8552, RA 11222, RA 10951, PD 1529, PD 442, PD 1067, PD 1083, RA 11057, RA 10142, RA 9285, RA 876, RA 8293, RA 3844, RA 1199, RA 9653, RA 7160, RA 6657, RA 9710, RA 7192, RA 10361.
- Found RA 11057 (PPSA) Sec. 66 (b): names Arts. 2085-2123, 2127, 2140-2141, 2241, 2243, 2246-2247. Listed as repeal; flagged as doubtful.
- Lawphil's EO 209 page numbers the repealing clause Art. 253 (and effectivity Art. 265); the official numbering is Art. 254 and 257.
- Family Code effectivity: MC No. 85 (1988-11-07) certifies publication completed 1987-08-04 (Manila Chronicle) and effect on 1988-08-03.
- Title XI of Book I includes Chapter 5 (Adoption, Arts. 334-348), already repealed by PD 603 Art. 26. EO 209 is listed as repealing 311-333 and 349-355 only.
- 7 laws, 319 article changes. `survey.py civil verify`: 7 pages, 7 laws, 0 failures.
- Gate rulings applied: RA 11057 narrowed to 2093-2123 and 2140-2141 (33 articles), the rest moved to leads; EO 200 note for civil-edits; RA 9048 left out (confirmed); eo209 count fixed to 254; leads added for the Administrative Code of 1987 and Labor Code Art. 110; note added for civil-replay on RA 6268. Total now 306 changes.
