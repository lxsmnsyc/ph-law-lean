# labor-edits-b log

## Method

- `build_edits.py` (this folder) writes the 23 edit files from the saved law pages. It starts from the last version of `labor-edits-a` (1986-01-26), walks each page with the helpers of `labor-edits-a/build_edits.py`, and replays each law on the running text, so a law that prints only some paragraphs of an article gives the whole new article. `update_amendments.py` rewrites `changes` in `data/labor/amendments.json` from the edit files and adds EO 126.
- The tools were run on the full list, with no trimming driver: `uv run python tools/replay.py labor`, `uv run python tools/gen_lean.py labor`, `python3 tools/gen_root.py`.
- Lawphil pages are the primary text. The E-Library copy of each law (`sc-elibrary-<law>.html`) was compared word by word. Fixes carry `source` in `corrections` (`test_replaced_text_is_printed_in_the_law` allows them).

## Reading choices

- EO 126 Sec. 19(c): prints no article text. Art. 176 (a) is changed by one phrase: "four ex-officio members" becomes "five ex-officio members" and "the Executive Director of the ECC" is added to the list, in the order's own words. The Lawphil consolidated page adds "Secretariat" and "namely"; those words are not in EO 126, so they are not added. Effective 1987-01-31, the approval date (clause: immediately upon its approval).
- EO 111 Sec. 5 repeals provisions "relating to the restructuring of the labor movement along one-union-one industry policy", named as Article 258 and the second paragraphs of Articles 239 and 241. Those numbers match no article of that subject in the Code's numbering. The Lawphil consolidated page marks as repealed by EO 111 the article on the conditions for registration of federations (our 237-a), the second paragraph of Art. 238 (Bureau restructures all registered labor organizations) and has no second paragraph in Art. 240 (incumbent affiliates). I read Sec. 5 by subject: repeal 237-a, remove the second paragraph of 238 and of 240. The earlier list entries 239 and 241 (amend) are replaced by these.
- EO 111 Secs. 6 to 9 print numbers one higher than the ids from Art. 244 on (see `labor-survey`); EO 111 Sec. 6 replaces id 244 (security personnel) by the article on employees in the public service.
- EO 179: Lawphil's page drops words from Art. 191(a) ("shall for each day of such a disability"); the E-Library copy prints them, and the fix carries that source. Art. 191's heading stays as in the base ("Temporary total disability"), though Lawphil prints "Temporarily".
- RA 6715: Sec. 26's new Art. 260 (grievance machinery and voluntary arbitration) replaces ids 260 and 261 and takes over the subject of 259-a ("Administration of Agreements"), so 259-a is repealed (as PD 850 repealed 259-b). Art. 269 is an insert (no id 269 in the base): Sec. 29 says "amended", but the base holds no such article. Art. 265 is an insert (BP 130 repealed it, labor-edits-a dropped the repeal as the article never existed in the list). Art. 272: only paragraph (a) is replaced.
- RA 6727: Art. 122 is an insert. The new Art. 123 carries a Wage Order's effectivity, so 124-a is repealed. Art. 125 (Freedom to bargain) is not printed and stays.
- RA 7655: the page prints "1." "2." "3." for the three rates and no "(a)" for the two provisos; paragraph (a)'s lead is the printed one. Art. 143 is repealed by RA 10361 later.
- RA 9347 prints each changed word in capitals; they are written as ordinary words (`decap` in the script). Misprints of the law are left as printed ("Chairmans", "eight divisions", "extent").
- RA 10151: the printed Arts. 154 to 161 are 155-A to 155-H (after 155). Secs. 3 and 5 renumber later articles and change no words. 130 and 131 are repealed.
- RA 10361 Sec. 44 expressly repeals all articles of Chapter III (Employment of Househelpers) of Book Three, Title III: ids 141 to 152.
- RA 10396: id 228 exists with text null (BP 130 repealed it), so the new article is a `replace` (restore), listed as `restore`.
- RA 10741, RA 10757, RA 10789 print DOLE's 2015 numbers (220, 222; 302; 302-A). They map by heading to 213, 215, 287, and 287-A (after Retirement). Each edit's note says so.
- RA 6715 Sec. 26 text printed with a stray quotation mark in Art. 262-A; the award paragraph is split off.
- Lawphil junk (`1âwphi1`, `ℒαwρhi৷`, `ᇈWᑭHIL`) and slips fixed through `corrections` (16): `winch`, `fice`, `sis`, `.retired`, `first·aid`, `.at night`, `1ocal`, RA 7641's missing "ten", RA 6715 Art. 218's and Art. 242's omitted words (E-Library prints them).
- Left as printed, though the E-Library copy or the consolidated copy reads differently: EO 47 Art. 215 ("there for two"), EO 111's "employees" in Art. 244 and "a any", RA 6715 "Department of Labor and Management" (Arts. 265, 277), RA 9347 and RA 10741 small slips.

## Other notes

- `tests/test_labor_survey.py`: EO 126 left the left-out set and has its own test; EO 111's printed numbers gained 238 and 240; the RA 6715 and RA 6727 tests follow the new list.
- `data/dates-check.json`: a `missing` entry for PD 823 was added; the `unsettled` entry for EO 126 went when the date moved to the Official Gazette publication, 1987-03-30 (lexifina's date).
- PD 823 follow-up: `data/labor/edits/pd823.json` was written once by a short script from `pd823.html` (lines 13 to 18 and 22 of the walker dump; one paragraph per section, section number removed). The list entry is built in `update_amendments.py`, which also adds BP 130's `272 repeal` and sets BP 227's 272 to `restore`. RA 6715's 269 edit is a replace with its own heading.
- `tests/test_instrument.py`: the labor skip is gone.
- `labor-edits-a/build_edits.py` and `update_amendments.py` stay as history; the build path uses neither (the tools read only the edit files).

- PD 835 and PD 849 follow-up: `build_pd823_family.py` (this folder) writes `pd835.json`, `pd849.json`, PD 823's Art. 272 text and BP 130's Art. 272 replace from the saved pages. Sec. 11 of PD 823 is placed in Art. 272 as a reading (see outcome.md).
