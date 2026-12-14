# family-base log

- Fetched the Lawphil EO 209 page. It is partly consolidated (EO 227 notes on Arts. 26, 36, 39) and has no Art. 253, text gaps (Arts. 4, 150, 173, 220) and numbering misprints (150 as 50, 195 as 105, 219 as 129, the last four as 253, 254, 255, 265).
- Found the Supreme Court E-Library copy of EO 209 (83 OG No. 42, 5131, October 19, 1987), thebookshelf/showdocs/5/95173, by walking the E-Library month index (thebookshelf/docmonth/Jul/1987/5). It has all 257 articles. Used it as the primary copy, Lawphil as the second copy.
- EO 227 from the E-Library (showdocs/5/7866, 83 OG No. 30, 3422-0-64 Supp.). The Lawphil EO 227 page has typos (Art. 26 "marriage", "spouses"; Art. 39 loses "prescribe in ten years after this Code shall").
- E-Library RA pages (showdocs/2/<id>) found through the month index; they carry the publication lines used for the effective dates.
- An attempt to call the E-Library list API with a CSRF token was refused by the permission check. Not retried. The month index pages are plain GETs and were enough.
- Lean build of the 14 Family modules plus the cite test: 40 s wall on a warm cache.
