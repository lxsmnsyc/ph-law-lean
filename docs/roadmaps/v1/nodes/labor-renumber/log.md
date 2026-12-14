# labor-renumber log

- DOLE pages (dole.gov.ph, bwc.dole.gov.ph) answer 403 to a plain request. Web search found the advisory on LegalDex ("DOLE Department Advisory No. 001-15", 2015-07-21). Fetched with `tools/survey.py labor fetch legaldex-advisory1-2015 <url>`; the page holds the advisory's text and its comparative matrix (new number, old number, heading) and the DOLE edition's front matter.
- Matrix parse: rows run new 1 to 317. Footnote digits sit between rows (for example "3 (Repealed by RA No. 10361)"), so the parser looks for each new number in turn, after the end of the previous row. The night workers chapter (new 154 to 161) has no old number in the matrix; ids 155-A to 155-H by RA 10151 (headings agree).
- The advisory is dated 2015-07-21, before RA 10741 (2016), RA 10757 and RA 10789, so it lists no 302-A. Added by RA 10789.
- Lean cost: `Nodup` and `List.contains` on lists of keys cost 1.5 s and 800 MB each in the kernel. Rising codes (O(n)) and sublist merges fix it.
- RA 10361 repealed 141 to 152 (household articles); the advisory still lists them (new 139 to 150). Kept in the map and named in the theorems.
