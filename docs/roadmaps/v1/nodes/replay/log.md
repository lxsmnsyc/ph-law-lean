# Log: replay

## Replay

- `tools/replay.py` applies the 83 laws of `data/rpc/amendments.json` in `effective` order, ties by law id. It writes 77 version files, 1932-12-05 to 2022-08-23.
- Six dates hold two laws. No pair touches the same article, so the tie order changes no text.
- Every edit applies. `replace` needs an existing id, `insert` a new id and an existing `after`, `repeal` a text that is not already `null`. Any other case raises `ReplayError`.
- `replay.py` deletes stale version files, so a removed law leaves no old date behind.

## Finding a consolidated edition

- Lawphil has no consolidated "as amended" page. `act_3815_1930_amended.html` and similar paths return 404.
- No page found by search folds in RA 10951 (2017). ChanRobles and LawPlayer hold old or 1930 text.
- Chosen: The Corpus Juris, `https://thecorpusjuris.com/legislative/acts/act-no-3815.php`. It carries amendments to about 2002 (it cites RA 9165). Saved as `data/rpc/sources/consolidated/corpusjuris-act3815.html` with its SHA-256.
- Witnesses, also saved with hashes:
  - `elib-act3815.html`: Supreme Court E-Library copy of the 1930 text. It is a separate transcription from Lawphil's.
  - `umn-rpc.html`: University of Minnesota consolidated text (about 2004).
- The UMN text shares most errors with The Corpus Juris. On the 203 amended-word differences that are not style, UMN sides with the edition 163 times and with us 14 times. Both likely derive from the ChanRobles text. So UMN only counts when it sides with our text.
- E-Library sides with us on 253 of 255 differences in 1930 words. The other two are Art. 199 (the edition drops a list) and Art. 252 (a hyphen in E-Library's "arres-to").

## Comparison method (`tools/compare.py`)

- Words are compared after removing accents, punctuation, peso signs and case. Spelling style is ignored: number words against digits, `Art.` against `Article`, `correctional` against `correccional`, spacing inside a word.
- The edition's own notes are removed before comparing: "(As amended by ...)", "(Reinstated by E.O. No. 187)", bracketed text, inline division headings.
- For each article that differs, the tool picks our version closest to the edition. If the edition equals an older version, the edition lacks the later laws.
- Each word difference is checked against a witness: E-Library for words from the 1930 text, UMN for amended words.
- An article where the witness agrees with us on every difference is classed `consolidated` automatically. The other 55 are judged by hand in `JUDGED`.
- For the 55, I checked that every word of ours is on the saved page of the law that set it. All are, except splices that keep 1930 words, which E-Library confirms.

## Open items from earlier nodes

- **Art. 236.** The Official Gazette scan of RA 10951 (`og-ra10951.pdf`, signed copy) reads "any public officer or employment". The law repeats the typo of the consolidated editions. Changed to "officer" with `source: og-ra10951`. The earlier fix used "office" from the text in force.
- **RA 10951 E-Library-only hits.** Checked against the Official Gazette scan:
  - Art. 9 "with the abovementioned article": the scan has "the". Fixed.
  - Art. 148 "Any person or persons who": the scan has it. Fixed. "lays hands" already matched.
  - Art. 278 "under twelve (12) years of age": the scan has it. Ours read "twelve years (12) years". Fixed.
  - Art. 299 "picklocks", Art. 315 "hereinbelow", Art. 26 "if it be less": the scan agrees with ours. Kept.
  - The gap fills taken from E-Library (Arts. 129, 140, 147, 149, 153, 166, 170, 171, 311, Art. 288 heading) all match the scan.
  - Hits in other laws (EO 62, EO 214, EO 272, RA 8353, RA 11648) were not checked. No signed copy was saved for them.
- **Art. 81.** Keeps the RA 8177 lethal injection text. RA 9346 bars imposing death without amending the article. Both editions print the same text.
- **PD 970, Arts. 138 and 142.** The appended paragraphs are in force from 1976-07-24 to 1981-01-16 only. PD 1834 replaces both articles, and EO 187 and RA 10951 follow. Today's text does not depend on the PD 970 reading. Left as `edits-pre1986` built it, for the user to decide.
- **PD 818 and PD 1689.** RA 10951 Sec. 85 names them as amending Art. 315. `amendments-survey` rejected both: they set penalties in their own text. RA 10951 replaces the whole article, so today's text does not depend on them.

## Official Gazette scan

- `https://www.officialgazette.gov.ph/downloads/2017/08aug/20170829-RA-10951-RRD.pdf` returns 200 to `curl -A 'Mozilla/5.0'`. It is a 26-page image scan with no text layer.
- Page images were pulled with `pypdf` and read by eye. Only the spots above were read, not all 97 articles.

## Gate decisions and review fixes (2026-12-11)

- Art. 2: added "only" through `data/rpc/corrections.json` with `source: corpusjuris-act3815`. `tests/test_base.py` now allows `source` on a base correction.
- Art. 295: `CONFIG["ra373"]` splices RA 373 over the first paragraph only. The RA 12 leader sentence stays.
- Arts. 27, 62, 210, 321: kept. Notes in `JUDGED` record the decision.
- Art. 135: the saved `chanrobles-book2.html` is a consolidated page and swaps the penalties, as the other editions do. The Supreme Court E-Library RA 6968 page (`https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/2/1485`, saved as `elib-ra6968.html`) reads as Lawphil: reclusion temporal (maximum) in government service, prision mayor (maximum) outside it. The ChanRobles RA 6968 page (`https://chanrobles.com/republicactno6968.html`, not saved) reads the same. The Official Gazette page returns 403. Guessed PDF paths under `/downloads/1990/10oct/` return 404. Art. 135 stays in `DECIDE`.
- `JUDGED` entries carry a 12-character SHA-256 digest of the judged word differences. A mismatch marks the article `unclassified`.
- `replay.py` raises `ReplayError` for a law effective on or before the base date and for an edit with a missing key. `replay_laws` takes the base, the laws and an edit loader, so tests can feed it small cases.
- `RA10951_FIXES` is sorted by article number. The output file does not change, because corrections follow page order.
