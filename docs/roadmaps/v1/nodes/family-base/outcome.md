# family-base outcome

## Built

- `data/family/versions/1988-08-03.json`: the Family Code as in force on its effective date, 257 articles (ids "1" to "257", in order), EO 209 with EO 227 applied. Headings are "" because the Code prints none. The Code Commission's source notes (`(52a)`, `(n)`, `(27a, E.O. 91 and PD 603)`) are cut. Paragraphs are joined by `\n`.
- `data/family/instrument.json`: unit `Article`, base law `eo209`, 12 groups, one per Title (`Title01` to `Title12`). Title IV (Arts. 74 to 148) is the largest and is under the 70,000 character limit. `base.source` is `sources/sc-elibrary-eo209.html`, not the Lawphil page.
- `data/family/amendments.json`: 5 amending laws (below).
- `data/family/corrections.json`: one fix (Art. 172).
- `tools/parse_family.py`, `tests/test_family_base.py`, `PhLawTest/FamilyBase.lean` (two `cite`s, Arts. 1 and 36).
- 21 saved pages in `data/family/sources/` with `SHA256SUMS`. `survey.py family verify` passes.
- Generated: `PhLaw/Family.lean`, `PhLaw/Family/**`, `PhLaw.lean`, `Audit.lean` (the three replay theorems of `family`).
- Re-run: `uv run python tools/parse_family.py`.

Checks at commit d19b77a: `lake build` passes (423 jobs), `uv run pytest -q` gives 1797 passed and 11 skipped, `bash tools/audit.sh` is ok. The 14 Family modules and the cite test built in 40 s wall on a warm cache.

## Sources

- Primary: Supreme Court E-Library copy of EO 209, `sc-elibrary-eo209.html` (https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/5/95173, headed "83 OG NO. 42, 5131 (October 19, 1987)"). It has all 257 articles in order.
- Second copy, used only as a check: Lawphil, `eo209.html`.
- EO 227: E-Library `sc-elibrary-eo227.html` (83 OG No. 30, 3422-0-64 Supp., July 27, 1987) is used; Lawphil `eo227.html` is kept for comparison.
- Each amending law: the Lawphil page (`ra6809.html` and so on) for the text, and the E-Library page (`sc-elibrary-ra6809.html` and so on) for the publication line.

## Amending laws

| id | effective | changes |
| --- | --- | --- |
| ra6809 | 1989-12-18 | amend 234, repeal 235, amend 236, repeal 237 |
| ra8533 | 1998-03-15 | amend 39 |
| ra9255 | 2004-03-19 | amend 176 |
| ra9858 | 2010-02-16 | amend 177 |
| ra10572 | 2013-06-15 | amend 73, 111 |

Each date comes from the E-Library publication line.

- RA 6809 takes effect on completion of publication in two newspapers: Malaya on 1989-12-16, Philippine Star on 1989-12-18 (also 85 OG No. 51, 80 Supp., 1989-12-18). Effective 1989-12-18.
- RA 8533, RA 9255, RA 9858 and RA 10572 take effect fifteen days after publication, and each date is publication plus fifteen days, as in the other instruments. Publication: Malaya and Manila Times 1998-02-28; Times and Malaya 2004-03-04; Manila Times and Manila Standard Today 2010-02-01; Philippine Star 2013-05-31.
- RA 8533 date reading: Sec. 2 says "after fifteen (15) days following its publication". Read as starting on the day after the fifteenth day, that would be 1998-03-16. I used 1998-03-15 like the other laws.
- RA 10572 caveat: the law needs publication in at least two newspapers, but the E-Library lists only the Philippine Star (2013-05-31). The date may be early if a second newspaper printed it later. The Official Gazette printed it on 2013-09-02.
- RA 9858 Art. 178 note: the quoted block also prints Art. 178. Its words match the Code's own (the E-Library copy has "voidable"; Lawphil's "viodable" is a typo), and the clause names Art. 177 only, so Art. 178 is not listed.

No other law was found that names a Family Code article in an amending or repealing clause. Search: the Lawphil index for "Family Code", "Executive Order No. 209" and "Executive Order Numbered Two Hundred Nine" in RA, PD, EO and BP, plus topic words (marriage, adoption, legitimation, majority, surname).

## EO 227, article by article

EO 227 (1987-07-17, three sections) took effect with the Code and changed three articles before then. The base holds EO 227's words, which the parser reads from `sc-elibrary-eo227.html`.

- Art. 26 (Sec. 1): new text in two paragraphs. EO 209 had only the first, printed as "All marriages solemnized outside the Philippines, in accordance with ... Articles 35 (1), (4), (5) and (6), 3637 and 38." EO 227 prints it without the comma after "Philippines", as "35(1)" and "36, 37 and 38", and adds the second paragraph on a foreign divorce: "Where a marriage between a Filipino citizen and a foreigner is validly celebrated and a divorce is thereafter validly obtained abroad by the alien spouse capacitating him or her to remarry, the Filipino spouse shall have capacity to remarry under Philippine law."
- Art. 36 (Sec. 2): one paragraph on psychological incapacity. EO 209 had a second paragraph, "The action for declaration of nullity of the marriage under this Article shall prescribe in ten years after its celebration." It is still in the E-Library consolidated copy. EO 227 drops it.
- Art. 39 (Sec. 3): "The action or defense for the declaration of absolute nullity of a marriage shall not prescribe. However, in the case of marriages celebrated before the effectivity of this Code and falling under Article 36, such action or defense shall prescribe in ten years after this Code shall have taken effect." EO 209's own Art. 39 text was not found: both saved copies print the amended one. RA 8533 later dropped the "However" sentence.

## Effective date

1988-08-03. Art. 257 says the Code takes effect one year after the completion of its publication in a newspaper of general circulation, as certified by the Executive Secretary. The Official Gazette printed it on 1987-10-19 (83 OG No. 42, 5131), which is not the date the Code counts from. The Supreme Court states that EO 209 "took effect on August 3, 1988" (Ty v. Court of Appeals, G.R. No. 127406, 2000-11-27, note 9; saved as `sc-elibrary-ty-v-ca.html`). That fits newspaper publication on 1987-08-04, but no page was found that gives the newspaper date. `instrument.json`'s `base` has no field for evidence (contract v3), so the evidence is here. EO 227 Sec. 4 gives it the same date.

## Rejected leads and implied repeals (leads for family-refs)

- RA 8552 (domestic adoption, 1998) and RA 8043 (inter-country adoption, 1995): neither names a Family Code article. RA 8552 Sec. 26 and RA 8043 Sec. 21 repeal only what is "contrary to, or inconsistent with" them. They do not repeal Arts. 183 to 193 expressly. Lead: Title VII (Arts. 183 to 193) is largely overtaken by RA 8552 and now RA 11642.
- RA 11642 (2022): Sec. 62 repeals RA 8552 and RA 9523 by name, amends RA 8043, RA 11222 and RA 10165 "accordingly", and has a general clause. No Family Code article is named. Same lead.
- RA 7610 (Sec. 35) and RA 9262 (Sec. 49): general repealing clauses. RA 9262 cites Art. 73 in a definition only. Leads: RA 9262 and Arts. 55 and 73; RA 7610 and Art. 233 (discipline).
- RA 11596 (child marriage, 2021): cites Arts. 35, 39 and 50 to 54 and keeps the Code's rules; general repealing clause only.
- RA 10165 (foster care): cites Art. 233 and makes the Code suppletory; no change.
- RA 9048 and RA 10172 (change of name in the civil register): not about Family Code articles.
- PD 603: older than the Code. Its Arts. 17, 18, 19, 27 to 31 and 39 to 42 are repealed by Art. 254 of the Code itself, which is in the base text, not a later change.
- RA 10572: the brief's "Arts. 14 and 96" is wrong. The law amends Arts. 73 and 111 only.
- EO 227 is not in the list: it took effect with the Code, so it is part of the base.
- Other leads: Arts. 5, 14 and 15 (marriage age, parental consent and advice at 18 to 21) after RA 6809; RA 6809 Sec. 4; the "until the age of twenty-one" for marriage consent that RA 6809 keeps in Art. 236; references to the repealed Arts. 235 and 237 (Art. 249 cites Art. 235).

## Corrections

- `data/family/corrections.json`: Art. 172, "shall be roved by:" to "proved". The Lawphil copy prints "proved".
- Misnumbering is handled in the parser (`MISNUMBERED = {150: 50, 219: 129}`), not in the corrections file. The E-Library prints Art. 150 as "Art. 50" and Art. 219 as "Art. 129". The parser takes each article by its place in the sequence, and a test checks both.

## Copy disagreements and typo leads

The two copies still differ in 27 articles (a test lists them). The primary is kept as printed. Each item is a lead for a later typo pass.

- Lawphil is cut or garbled, so the E-Library wins: Arts. 4, 148, 150, 173, 178 ("viodable"), 194 ("compromises"), 220, 238 and 249, and the "lawphi1.net" marks in Arts. 12 and 231.
- Art. 103: the E-Library has "within one year from the death of the deceased spouse" and "complying"; Lawphil has "six months" and "compliance". The E-Library is kept.
- Art. 73: the E-Library has "(1) The objection is proper; and"; Lawphil has ", and". RA 10572's reprint has ", and". Left as the primary prints; a later pass should decide.
- Art. 8: "in the office the consul-general" lacks an "of". Both copies print it so.
- Spelling only: Arts. 16 (counselor, counseling against counsellor, counselling), 20 (canceled against cancelled), 94 and 121 (Ante-nuptial against Antenuptial), 203 (extra-judicial against extrajudicial).
- Wording: Art. 18 "issuance" against "issuances"; Arts. 38 and 40 differ in notes only.

## Deviations

- `tests/test_instrument.py` (outside my paths): four tests (`test_every_article_is_in_a_group`, `test_gen_lean_check_passes`, `test_committed_versions_equal_replay`, `test_every_listed_change_is_edited`) call `replay`, which needs an edit file for every listed law, and `family-edits` has not written them. I added `skip_if_edits_pending`. The reviewer's commit dc37520 limits it to `family`. They run once the edits exist.
- Temporary empty law list: `gen_lean.py` needs the edits, so `PhLaw/Family/**` was generated with a temporary empty `amendments.json` (the real list restored afterwards), as civil-base did. `family-edits` must run `uv run python tools/replay.py family` and `uv run python tools/gen_lean.py family`. The generated Lean files and the replay theorems will change.
- `PhLawTest/FamilyBase.lean` is outside the brief's paths (needed for the `cite`).
- The E-Library list API (CSRF token and POST) was refused by the permission check and not retried. The pages needed came from plain GETs of the month index (`thebookshelf/docmonth/<Mon>/<year>/<shelf>`).

## Gotchas

- The Lawphil EO 209 page is partly consolidated: it prints "(As amended by Executive Order 227)" on Arts. 26, 36 and 39, and its header says RA 8533 amended Art. 39. Its other articles are as enacted. It has no Art. 253, drops text from Arts. 4, 150, 173, 220 and 238, misnumbers Arts. 150, 195, 219 and the last four, and calls the repealing clause Art. 253 and the effectivity clause Art. 265 (the official numbers are 254 and 257). Do not use it as the base.
- The Lawphil EO 227 page misprints Art. 26 ("All marriage solemnized", "Filipino spouses") and loses "prescribe in ten years after this Code shall" in Art. 39. The Lawphil EO 209 page has "this Code shall taken effect". The E-Library EO 227 page is the Gazette text and is used.
- The E-Library EO 209 copy is also consolidated: Arts. 26 and 36 carry EO 227's words next to EO 209's with a "(As amended ...)" note, and Art. 39 is RA 8533's text with a note. `parse_family.py` replaces those three articles with EO 227's text and cuts the notes. Its other articles carry no later amendment (tests check Arts. 73, 111, 176, 177 and 234 to 237).
- The E-Library prints Art. 1 as "Article 1." and Art. 8 as "Article. 8."; every other article is "Art. N.".
- A bare number in parentheses ending a paragraph is a source note only with three or more digits (`(103)`). "Article 35 (2)." is text.
- Module path `PhLaw.Family.Title01` and namespace `PhLaw.family` differ in case, as for civil and nirc.
