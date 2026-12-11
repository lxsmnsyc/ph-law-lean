# Log: edits-pre1986

## Method

- `tools/extract_pre1986.py write` builds all 61 files from the saved pages in `data/rpc/sources/laws/`. `dump ID` prints a page's cleaned paragraphs. `show [ID...]` prints the edits.
- The script keeps the text in force in memory, starting from `data/rpc/versions/1932-01-01.json` and applying each pre-1986 file in list order. Partial changes are spliced into that text. No replay script is committed.
- Lawphil `<cite>` markers, ChanRobles hidden watermarks and soft hyphens are removed before extraction.
- Structural steps are not listed in `corrections`. These are the quotation marks that open each quoted paragraph and close the article, a quoted paragraph printed inside another paragraph (CA 202 Art. 139, RA 18 Art. 268, PD 1974 Arts. 143 and 144), one paragraph split over two `<p>` tags (CA 417 Art. 302, RA 5467 Art. 321), and `x x x` lines (PD 767).
- `heading` is written only when its words differ from the heading in force, ignoring case and punctuation. "Sedition-How committed." and "Sedition.-How committed." count as equal.
- `corrections` holds only garbled tokens and one-letter slips whose intended word is certain. Each `from` occurs once in the cleaned page text, which the script asserts.
- Spelling as printed is kept, including "prision correctional", which the 1930 base text also keeps.

## Partial changes (words changed)

| Law | Article | What the law quotes | Words changed |
| --- | --- | --- | --- |
| Act 4117 | 80 | first paragraph | "under eighteen years of age, of either sex, be accused of a crime" becomes "of either sex, under eighteen years of age at the date of the commission of a crime, is accused thereof". "judgment" becomes "judgment of conviction". "Public Welfare Commissioner" becomes "Director of Public Welfare". |
| CA 157 | 315 | new subsection (e) of paragraph 2 | (e) added after 2(d), before "3. Through any of the following fraudulent means". |
| RA 18 | 62 | last paragraph | adds "serious or less serious physical injuries," to the list of crimes. "falsification" becomes "falsificacion". |
| RA 18 | 294 | cases 2, 4 and 5 | case 2 drops the ransom and detention clause. Case 4 "medium period to reclusion temporal in its minimum" becomes "maximum period to reclusion temporal in its medium". Case 5 "prision correccional to prision mayor" becomes "prision correccional in its maximum period to prision mayor". |
| RA 18 | 299 | first paragraph, with its subdivisions (a) and (b) | penalty becomes reclusion temporal. The quoted block replaces the first nine paragraphs of the text in force (the opening sentence, (a) with items 1 to 4, (b) with items 1 and 2). The last four paragraphs stay. |
| RA 47 | 80 | first paragraph | "eighteen" becomes "sixteen". |
| RA 384 | 365 | fifth paragraph | "article 62" becomes "article sixty-four". |
| RA 4885 | 315 | paragraph 2(d) | the postdated check clause is replaced, and gains the three-day prima facie rule. The law also quotes the opening line of paragraph 2 as "Sec. 2."; that line is not changed. |
| RA 5438 | 14 | subparagraph 20 | adds "motorized watercraft,". |
| PD 767 | 294 | case 2 | adds "PROVIDED, HOWEVER, THAT WHEN THE ROBBERY ACCOMPANIED WITH RAPE COMMITTED WITH THE USE OF A DEADLY WEAPON OR BY TWO OR MORE PERSONS THE PENALTY SHALL BE RECLUSION PERPETUA TO DEATH." The page prints the paragraph without its number. "2. " is added. The capitals are kept as printed. |
| PD 970 | 138, 142 | no article text | see below. |

## PD 970, Arts. 138 and 142

- Decision: append five paragraphs to each article as in force after PD 942. The first is "The penalty of " followed by the words of Sec. 1 from "prision mayor or fine ranging" to "imposed upon:". The other four are the decree's items 1 to 4, unchanged.
- Why: Sec. 1 says the articles "are hereby amended by increasing the penalties therein respectively prescribed to prision mayor or fine ... for act or acts which incite ... and which penalty shall be imposed upon:" and then lists four acts. The decree adds a penalty for four new acts. It does not restate or remove the existing text, so replacing the article would delete inciting by speeches and writings.
- Glue words: only "The penalty of ". Every other word is the decree's.
- Oddity: for Art. 138 PD 942 had already set reclusion temporal in its minimum period, which is higher than prision mayor. The decree's "increasing" therefore does not fit Art. 138. The text keeps both penalties, each for its own acts.
- Effect window: 1976-07-24 until PD 1834 replaces both articles on 1981-01-16. EO 187 later restores both.

## Other notes

- RA 1060 Art. 217: the page prints the heading as `Malversation of public funds or property.— Presumption of malversation.` The split is set by hand so the text starts at "Any public officer".
- Art. 142-B has no heading in PD 1834, PD 1974 or PD 1996. The insert carries `"heading": ""`.
- RA 4363 took effect only if a Press Council was organized within 30 days. The survey lists it, so the file is written.
- The first `uv run pytest -q` run failed `tests/test_dump.py::test_dump_rejects_missing_date` with "dump: object file ... " from the Lean build. Two later runs passed 255 of 255. The test does not touch `data/rpc/edits/`.
