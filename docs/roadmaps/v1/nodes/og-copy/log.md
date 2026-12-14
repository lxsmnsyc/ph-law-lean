# og-copy log

- Pinned commit 204a42f in `data/lexifina/SOURCE.md`. Paths come from `data/paths.json` in lexifina: Civil Code `ra/1950/386/`, Family Code `eo/1988/209/` (not `ra/1949`, `eo/1987` as the brief says; the folder follows the year the law took effect).
- Fetched every article file with plain curl (2268 of 2270 Civil, 255 of 257 Family). Missing at that commit: Civil 1691 and 2141, Family 150 and 219 (the E-Library misnumbers Family 150 and 219 as "Art. 50" and "Art. 129", and lexifina follows it).
- lexifina README: text "as the Supreme Court E-Library and the Official Gazette print it, their typing errors included"; sources table lists the E-Library for every law but two (the 1987 Constitution and the Data Privacy Act). So there is no Gazette copy of either Code here.
- Compared word by word (case, punctuation, apostrophes, source notes, chapter headings ignored) with our base: Family 1988 differs in Art. 39 (EO 227 / RA 8533 note sentence), Art. 172 (ours corrected "proved", lexifina prints "roved" like the E-Library) and Art. 225 (stray note "10"). All else equal. Civil: the 140 odd differences are the Lawphil-versus-E-Library differences already known; on every lead article lexifina equals the E-Library page.
- Saved the lead articles under `sources/lexifina/` with SHA-256 lines in `SHA256SUMS`. Tests that enumerated the pages got a `lexifina/` allowance.
