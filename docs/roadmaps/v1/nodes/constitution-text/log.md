# Log: constitution-text

- Lawphil page fetched (200, 173,977 bytes, SHA-256 2b4c0fe9...6098), saved to `data/const/sources/cons1987.html`.
- Official Gazette page returns 403 to curl. Not compared. See outcome.md.
- The page is ASCII with unclosed tags. `tools/constitution.py` flattens it into lines, so it does not rely on well-formed HTML.
- Article IX has four parts (A to D) with section numbers restarting. Ids are `art9A` to `art9D`.
- Article I has no section number in the source. Id is `art1.sec1`.
- Lists in the source carry no numbers. The generator writes `(1)`, `(2)` in front of each `<ol>` item, as in the lean-text-api example for Art. III Sec. 19.
- Signature tables and the closing paragraph ("The foregoing proposed Constitution ...") are left out: they are not sections.
- The Lawphil Ordinance lists only the Metropolitan Manila Area and has one section. The Ordinance (4 sections) comes from Wikisource instead.
