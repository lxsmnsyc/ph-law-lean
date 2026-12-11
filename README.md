# ph-law-lean

The Revised Penal Code of the Philippines (Act No. 3815, 1930) as a Lean 4 program, with a list of what the program found in its text. Lean's kernel replays every amending law from the 1930 text to the text in force on the latest date in the repo. The penalty rules and the Indeterminate Sentence Law (Act No. 4103) are Lean functions with proved properties.

This is not an official edition and gives no legal advice. Read the limits before you rely on a finding.

## Findings

Each finding is one entry in `data/findings/*.json`. It has a category, a kind and a link to the Lean file that checks it.

- **Lean**: a Lean theorem proves more than the presence of the quoted words. For example, it counts articles, compares dates or shows that an article has no text.
- **Read**: the claim is a human reading of the text. Lean checks only that each quoted passage is in the text on the stated date (a `cite`). The reading itself is not proved.

Many statements name their reading with the word "Reading". If you reject the reading, the finding falls.

<!-- readme:summary -->
85 findings in 7 files under `data/findings/`.

| Category | Lean | Read | Total |
|---|---:|---:|---:|
| fossil | 11 | 0 | 11 |
| contradiction | 2 | 3 | 5 |
| model | 16 | 1 | 17 |
| history | 7 | 1 | 8 |
| reference | 8 | 3 | 11 |
| typo | 3 | 30 | 33 |
| total | 47 | 38 | 85 |
<!-- /readme:summary -->

### Fossils

Text that still names a penalty, a body, a place or an amount that a later law or the Constitution changed. Lean proves the old words are in the text on the stated date. What replaced them rests on the cited outside law, or on law outside the repo where the statement says so.

<!-- readme:findings-fossil -->
- **fossil-death-penalty-in-force** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Twenty-three articles of the code (Arts. 25, 40, 47, 70, 71, 74, 81, 83, 85, 90, 92, 114, 120, 123, 180, 211-A, 246, 248, 266-B, 267, 294, 320 and 326-A) still name death as a penalty in their text on 2026-01-01, and the theorem counts them. RA 9346 Sec. 1 prohibits the imposition of the penalty of death and says RA 7659 and all other laws are repealed or amended accordingly insofar as they impose it. The repo's history records no RA 9346 version of any article, so the "amended accordingly" effect is not in the text. Reading: RA 9346 Sec. 1 is read as overriding the wording of these articles, so the text stays in the code and the penalty stays prohibited. The list came from a text search of the latest version for eight phrases; Lean proves that each listed article contains its quote and that the list has 23 distinct articles, not that no other article names death. Four borderline articles are left out. Art. 9 ("the law attaches the capital punishment") is a definition. Arts. 82 and 84 say how a death sentence is carried out. Art. 153 ("has been legally executed") fixes a penalty for burying with pomp. None names death as a penalty. For Art. 114 the finding history-death-text-through-constitution has its earlier text. Art. 81 and RA 8177 are in history-art81-lethal-injection-after-ra9346.
- **fossil-death-text-survives-constitution** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Art. 3, Sec. 19 of the Constitution says that no death penalty shall be imposed unless Congress hereafter provides for it, and that any death penalty already imposed shall be reduced to reclusion perpetua. Art. 25 lists death and Art. 47 says the death penalty shall be imposed in all cases in which it must be imposed under existing laws, and Art. 248 says "to death", on 1987-02-02. Art. 25 and Art. 47 have these words on each of the code's amendment dates between 1987-02-02 and 1993-12-30, and the code has five such dates. Reading: the Constitution took effect on ratification, 1987-02-02 (the date comes from outside the repo; Sec. 27 of Art. XVIII is cited for "take effect immediately upon its ratification"). This finding compares wording only. It does not say whether Sec. 19 repealed the penalties. The finding history-death-text-through-constitution covers Art. 114 on the same dates.
- **fossil-ra7659-restores-death** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). RA 7659 is the law that made the versions of Art. 47 and Art. 248 in force on 1993-12-31, and not the versions of 1993-12-30. Art. 47 on 1993-12-31 has the exception "below eighteen (18) years of age at the time of the commission of the crime" and Art. 248 reads "reclusion perpetua, to death if committed", where on 1993-12-30 it read "reclusion temporal in its maximum period to death". Art. 211-A has no text on 1993-12-30. Reading: RA 7659 is the law by which Congress "hereafter provides" for death under Art. 3, Sec. 19, which RA 9346 Sec. 1 calls the Death Penalty Law. Lean shows the text and the dates, not that RA 7659 satisfies the Constitution.
- **fossil-arts342-343-age-twelve-after-ra11648** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Art. 342 ends with a rule for a female abducted "under twelve years of age" and Art. 343 punishes abduction of a virgin "over twelve and under eighteen years of age". Both articles have one version, from 1932. Art. 266-A had "under twelve (12) years of age" on 2022-03-22 and says "under sixteen (16) years of age" today. The finding history-age-of-consent-ra11648 gives the date, 2022-03-23, and the law, RA 11648. Reading: the age twelve in Arts. 342 and 343 is a leftover of the age that RA 11648 changed in Arts. 266-A, 337 and 338. The articles are about abduction, not rape, so the finding claims only that the ages differ.
- **fossil-philippine-islands** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Arts. 2, 116, 118, 127, 161, 196 and 203 say "Philippine Islands" (a coin or currency note of, the Government of, liable to involve, expel from, the Great Seal of, import into, public functions in). The phrase is in the 1932 original text of Art. 2 and every one of these seven articles has one version. The Constitution of 1987 names the territory "the Philippine archipelago" and the state "the Republic of the Philippines". Reading: "Philippine Islands" is the name of the country before independence and is replaced by "Philippines" in the Constitution. The reading comes from outside the repo; the Constitution cites show what name it uses, not that the other name is dead.
- **fossil-insular-art222** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Art. 222 says "Insular, provincial or municipal funds" and is in this form in the 1932 original text, with no later version. The Constitution lists "provinces, cities, municipalities, and barangays" as subdivisions. Reading: "Insular" names the national government under the pre-independence regime; the cited Constitution text shows the list of subdivisions, not that the word has no use.
- **fossil-national-assembly-art145** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Art. 145 punishes force, intimidation, threats or fraud against "any member of the National Assembly". The phrase first appears in the text on 1938-04-22, written by CA 264, and no later law touched the article. The Constitution of 1987 vests legislative power in the Congress of the Philippines. Reading: the National Assembly no longer exists and Congress now holds legislative power. Who sat in the National Assembly, and when, is a reading from outside the repo.
- **fossil-united-states-arts116-139-307** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Art. 116 punishes a person "owing allegiance to the United States", Art. 139 lists "the Government of the United States" among the owners of property that sedition may take, and Art. 307 speaks of "the forces of the United States Army" acting in aid of the Government. All three are in the 1932 original text. The Constitution says "Sovereignty resides in the people". Reading: allegiance to the United States, its government as a victim of sedition and its army aiding the Philippine Government belong to the period before independence. The finding does not claim that no allegiance can be owed to it.
- **fossil-court-of-first-instance-art360** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Art. 360 names the Court of First Instance several times, among them "the Court of First Instance of the City of Manila" for a libel action where the offended party is a public officer with an office in Manila. The 1932 original text of Art. 360 already named the Court of First Instance of the province. RA 4363 wrote the city wording that is in force today. The cited Constitution text vests the courts below the Supreme Court in "such lower courts as may be established by law". Reading: the Courts of First Instance were replaced by the Regional Trial Courts; that comes from outside the repo (BP 129 is not in it), so Lean proves only that Art. 360 still uses the old name.
- **fossil-director-of-prisons-arts84-85** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Art. 81 puts execution of the death sentence under "the Director of the Bureau of Corrections". Arts. 84 and 85, on the same execution, name "the Director of Prisons". Arts. 84 and 85 have one version each, from 1932. RA 8177 made the current Art. 81. Reading: "Director of Prisons" and "Director of the Bureau of Corrections" are the same office under two names; the code does not say so. The three articles also regulate the execution that RA 9346 prohibits.
- **fossil-peso-amounts-before-ra10951** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Ten articles still have peso amounts older than RA 10951 (effective 2017-09-16): Art. 59 (200 to 500 pesos, 1932), Art. 195 (200 pesos, CA 235, 1937-09-16), Art. 196 (200 to 2,000 pesos, 1932), Arts. 198 and 199 (200 pesos, 1932), Art. 272 (10,000 pesos, 1932), Art. 273 (500 pesos, 1932), Art. 321 (6,000 pesos, 1932), Art. 322 (50 pesos, 1932) and Art. 323 (25 pesos, 1932). Dated cites show the amount on 2026-01-01 and in the year given, no version of these articles was made by RA 10951, and eight of them have the text of 1932 today. This is a search result for the articles with a peso amount that RA 10951 did not edit; every other article with an amount has a version from RA 10951 or a later law.
<!-- /readme:findings-fossil -->

### Contradictions

Two provisions that give different answers to the same question.

<!-- readme:findings-contradiction -->
- **contradiction-art12-age-vs-ra9344-sec6** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Art. 12 exempts a person under nine years of age and a person over nine and under fifteen unless he has acted with discernment. RA 9344 Sec. 6, as amended by RA 10630 in this repo's text, exempts a child fifteen years of age or under without any exception for discernment. Art. 12 has one version, from 1932, so no law changed its ages. Reading: RA 9344 Sec. 6 is read as overriding the discernment clause of Art. 12(3) for children from nine to fifteen, as the later law on the same subject. No version of any code article was made by RA 9344, RA 10630, RA 9346 or Act No. 4103, so the code text does not show the override.
- **contradiction-arts13-68-101-vs-ra9344-sec6** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). Art. 13(2) makes being under eighteen a mitigating circumstance, under the lead-in "The following are mitigating circumstances:", and sends a minor to Art. 80. Art. 68 gives a person under fifteen but over nine who is not exempted from liability a discretionary penalty, and a person over fifteen and under eighteen the penalty next lower. Art. 68 applies only to a minor whose case comes under "article 80 of this Code", and Art. 80 is repealed in the latest version. RA 9344 Sec. 6 exempts every child fifteen or under, and exempts a child above fifteen and below eighteen "unless he/she has acted with discernment, in which case, such child shall be subjected to the appropriate proceedings in accordance with this Act". Reading: RA 9344 Sec. 6 is read as replacing the penalty rules of Art. 68 and the minority rule of Art. 13(2) for those ages, so there is no longer a person under fifteen who is liable under Art. 68. If a reader keeps Arts. 13(2) and 68(2) for discerning children, only the Art. 68 first paragraph clashes. Art. 101 is not part of the clash. It is the civil liability rule, and its age band (under nine, or over nine but under fifteen) is a leftover because RA 9344 Sec. 6 says "does not include exemption from civil liability, which shall be enforced in accordance with existing laws". Arts. 12, 13, 68 and 101 have one version each, from 1932.
- **fine-40000-light-or-correctional** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). A fine of exactly P40,000 is a light felony under Art. 9 (not exceeding P40,000) and a correctional penalty under Art. 26 (not less than P40,000), which makes the felony less grave; this reads Art. 26's classes as the classes Art. 9 uses for fines.
- **contradiction-art321-arson-small-damage** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). For grain fields, pasture lands or forests burned with damage of 200 pesos or less, Art. 321 gives three penalties: prision mayor (3a, damage up to 6,000 pesos in cases (c) and (d)), prision correccional in its maximum period to prision mayor in its medium period (4b), and arresto mayor with a fine (8). Reading: "Damage caused" in subdivisions 3(a) and 4(b) and "value of such property" in subdivision 8 are read as one amount in pesos; "planting" in 2(d) and "plantations" in 8 are read as the same thing.
- **contradiction-art344-pardon-vs-art266c** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 344 bars a prosecution for seduction, abduction, rape or acts of lasciviousness when the offender was expressly pardoned by the offended party, parents, grandparents or guardian. Art. 266-C, titled "Effect of Pardon" and added later by RA 8353 (1997), gives only a valid marriage and, for a husband offender, the wife's forgiveness as ways to end the action. Reading: Art. 266-C is read as the rule for rape, the crime of Art. 266-A, and as the complete list of pardons that end a rape action. The text of 266-C does not say "rape" or that it is exclusive; if it is not, the two articles agree.
<!-- /readme:findings-contradiction -->

### Penalty model results

Results about the penalty rules as Lean functions: the scale and periods (Arts. 25, 27, 71, 76), degrees (Art. 61), circumstances (Arts. 63, 64), the three-fold rule (Art. 70) and the Indeterminate Sentence Law. The model counts 1 month as 30 days and 1 year as 360 days. A range "from 12 years and 1 day to 20 years" is the closed day interval [4321, 7200]. The 40-year cap is 14400 days.

<!-- readme:findings-model -->
- **isl-minimum-below-maximum** (Lean, [PhLaw/Isl.lean](PhLaw/Isl.lean)). For reclusion temporal, prision mayor and prision correccional, when circumstances leave the penalty in one of its periods, the minimum range of Sec. 1 lies wholly below the maximum range, so every minimum is at most every maximum.
- **isl-rule5-minimum-range-covers-maximum** (Lean, [PhLaw/Isl.lean](PhLaw/Isl.lean)). When two mitigating circumstances and no aggravating one lower the penalty (Art. 64, rule 5), the minimum range of Sec. 1 covers the maximum's period. The model takes the maximum range to be the whole lower penalty, where the text puts the maximum in the period the court deems applicable. So the minimum range reaches above some maximums: for prision mayor, 6 years is a possible minimum and 6 months and 1 day a possible maximum. The model admits only pairs with minimum at most maximum.
- **isl-arresto-mayor-no-minimum** (Lean, [PhLaw/Isl.lean](PhLaw/Isl.lean)). Sec. 1 gives arresto mayor no minimum: its next lower penalty on the Art. 71 scale is destierro, which is not imprisonment. In any case every maximum for arresto mayor is at most one year, and Sec. 2 excludes it.
- **isl-two-period-lower-degree** (Lean, [PhLaw/Isl.lean](PhLaw/Isl.lean)). For a penalty of two periods, Sec. 1's minimum range is the two periods right below it, per Art. 61 rules 4 and 5. This matches settled practice (Corpuz v. People, 2014, en banc). Estafa under Art. 315, first paragraph (prision correccional maximum to prision mayor minimum): prision correccional minimum and medium, from 6 months and 1 day. Theft (prision correccional minimum and medium): arresto mayor medium and maximum, from 2 months and 1 day.
- **isl-sec2-excluded-penalties** (Lean, [PhLaw/Isl.lean](PhLaw/Isl.lean)). Sec. 2 excludes offenses punished with death or life imprisonment. In the model these are the indivisible penalties and pairs of them: death, reclusion perpetua and reclusion perpetua to death. The model gives them no span, so Sec. 1 gives them no maximum range.
- **isl-sec2-offender-clauses** (Lean, [PhLaw/Isl.lean](PhLaw/Isl.lean)). Each other clause of Sec. 2 bars the Act by itself: treason, misprision and its kin, piracy, habitual delinquents, escape, violation of a conditional pardon, a maximum term of one year or less, and a final judgment before the Act. A clean offender is barred only by the penalty and the one-year clause.
- **isl-sec1-scope** (Read, [PhLaw/Isl.lean](PhLaw/Isl.lean)). Sec. 1 covers a prison sentence for an offense punished by the Revised Penal Code or its amendments. The model gives no maximum for banishment (destierro) or for the other non-prison penalties.
- **penalty-periods-tile** (Lean, [PhLaw/Penalty/Theorems.lean](PhLaw/Penalty/Theorems.lean)). For reclusion temporal, prision mayor, prision correccional, destierro and arresto menor, the three periods of Art. 76 cover the Art. 27 range with no gap and no overlap.
- **penalty-arresto-mayor-minimum-starts-early** (Lean, [PhLaw/Penalty/Theorems.lean](PhLaw/Penalty/Theorems.lean)). Art. 76 gives the minimum period of arresto mayor as 'From 1 to 2 months', which starts one day before the range of Art. 27 ('one month and one day'). The same row's 'entirety' column says 'From 1 month and 1 day to 6 months', so the row contradicts itself. Day 30 is also the last day of arresto menor. Read as written, the periods do not tile the range.
- **penalty-ranges-adjacent** (Lean, [PhLaw/Penalty/Theorems.lean](PhLaw/Penalty/Theorems.lean)). The Art. 27 ranges of reclusion temporal, prision mayor, prision correccional, arresto mayor and arresto menor join day after day, and destierro has the range of prision correccional.
- **penalty-lower-degree-lighter** (Lean, [PhLaw/Penalty/Theorems.lean](PhLaw/Penalty/Theorems.lean)). The penalty one degree lower under Arts. 61 and 71 is always strictly lower on the Art. 71 scale, and follows the graduated scales.
- **penalty-art63-gap** (Lean, [PhLaw/Penalty/Theorems.lean](PhLaw/Penalty/Theorems.lean)). Art. 63 has no rule for exactly the cases of two or more aggravating circumstances with no mitigating one: rule 1 says 'only one aggravating circumstance'.
- **penalty-art64-application** (Lean, [PhLaw/Penalty/Theorems.lean](PhLaw/Penalty/Theorems.lean)). Art. 64 rule 1 gives the medium period when there are no circumstances. Rule 4 says only that the court offsets circumstances 'according to their relative weight'. The model reads that as count against count, so equal numbers give the medium period; this is a reading, not the text. Aggravating circumstances never raise the penalty above its maximum period (rule 6). The model's rules 1 to 6 cover every pair of counts. Rule 7 (the extent within a period) is not modelled.
- **penalty-threefold-cap** (Lean, [PhLaw/Penalty/Theorems.lean](PhLaw/Penalty/Theorems.lean)). Total time served under the Art. 70 three-fold rule never exceeds 40 years, three times the longest penalty, or the sum. Two perpetual penalties give 40 years.
- **penalty-destierro-scale-order** (Lean, [PhLaw/Penalty/Theorems.lean](PhLaw/Penalty/Theorems.lean)). The Art. 70 scale of severity ranks destierro below arresto menor, while scale no. 1 of Art. 71 ranks it above.
- **penalty-lower-degree-not-shorter** (Lean, [PhLaw/Penalty/Theorems.lean](PhLaw/Penalty/Theorems.lean)). The degree below arresto mayor on Art. 71 scale 1 is destierro, whose Art. 27 range is far longer than that of arresto mayor, so a lower degree is not a shorter penalty.
- **penalty-threefold-most-severe** (Lean, [PhLaw/Penalty/Theorems.lean](PhLaw/Penalty/Theorems.lean)). Art. 70 caps the total at three times the 'most severe' penalty. For arresto mayor of 6 months plus destierro of 6 years, the Art. 70 scale reading (arresto mayor) caps it at 18 months and the length reading (destierro) at the full 6 years and 6 months.
<!-- /readme:findings-model -->

### History

Facts about how the text changed between 1932 and today.

<!-- readme:findings-history -->
- **history-most-amended-articles** (Lean, [PhLaw/Findings/History.lean](PhLaw/Findings/History.lean)). Among the code's articles, Art. 142 has the most dated versions, 9, and is the only article with 9. Art. 136 has 8. A dated version is a date on which a law touched the article, counting the 1932 text.
- **history-death-text-through-constitution** (Lean, [PhLaw/Findings/History.lean](PhLaw/Findings/History.lean)). The text only. Art. 114 has the same text on 1987-02-01 and 1993-12-30 and says 'to death' on both, so the code's text did not change when the 1987 Constitution took effect on 1987-02-02. Art. 3, Sec. 19 of the Constitution bars the death penalty unless Congress provides for it. RA 7659 changed Art. 114 to 'reclusion perpetua to death' on 1993-12-31, and Art. 211-A has text from that day. The finding does not say whether the Constitution repealed those penalties. The proof covers 1987-02-01 to 1993-12-30 for Art. 114 only.
- **history-art81-lethal-injection-after-ra9346** (Lean, [PhLaw/Findings/History.lean](PhLaw/Findings/History.lean)). Art. 81 has the same text on 1996-03-20 and 2026-01-01, with no textual amendment of Art. 81 between them, and that text says 'by lethal injection'. RA 9346 sec. 1 says it repeals RA 8177. Reading: RA 9346's repeal left Art. 81's wording in place. RA 8177's date, 1996-03-20, is its approval date standing in for the effective date.
- **history-art125-pd1404-text-after-repeal** (Lean, [PhLaw/Findings/History.lean](PhLaw/Findings/History.lean)). Art. 125 has the PD 1404 clause 'and to be visited by his immediate relatives' on 1978-06-09, 1986-11-09, 1986-11-24 and 1987-06-09, and on 1987-06-10 (EO 191) its text equals the 1978-06-08 text again. EO 59 (1986-11-10) is not modeled: the amendment list records no text change (repeal without express revival), so the text is the same on 1986-11-09 and 1987-06-09.
- **history-art202-vagrancy-ra10158** (Lean, [PhLaw/Findings/History.lean](PhLaw/Findings/History.lean)). RA 10158 took the list of vagrants out of Art. 202 on 2012-05-29 and kept the prostitute clause. RA 11862 repealed the article on 2022-07-15.
- **history-rape-art335-to-art266a** (Read, [PhLaw/Findings/History.lean](PhLaw/Findings/History.lean)). Art. 335 has text through 1997-10-21 and none from 1997-10-22. Art. 266-A has none until 1997-10-22. RA 8353 moved rape in one day.
- **history-age-of-consent-ra11648** (Lean, [PhLaw/Findings/History.lean](PhLaw/Findings/History.lean)). The age in Art. 335 (rape, 1932), Art. 266-A (rape, 1997), Art. 337 (qualified seduction) and Art. 338 (simple seduction) is twelve up to 2022-03-22. RA 11648 makes it sixteen on 2022-03-23. Art. 266-A has twelve on its first day, 1997-10-22. Art. 337 and 338 have 'over twelve' in 1932 and 'sixteen' on 2022-03-23. The finding says nothing about age of consent in other laws.
- **history-pd970-two-penalties** (Lean, [PhLaw/Findings/History.lean](PhLaw/Findings/History.lean)). Arts. 138 and 142 both contain a PD 970 paragraph (prision mayor or a fine of six to twelve thousand pesos) from 1976-07-24 to 1981-01-15. It is absent on 1976-07-23 and on 1981-01-16 (PD 1834). Reading: the PD 942 text of each article is the baseline, so the paragraph appended by PD 970 is a second penalty for acts that overlap with the first. PD 970 Sec. 1 says the articles are 'amended by increasing the penalties therein respectively prescribed' (the PD text is not in this repo's Lean). On the model's ladder, prision mayor in its maximum period is lighter than reclusion temporal in its minimum period, the PD 942 penalty of Art. 138, so for Art. 138 the second penalty is not an increase.
<!-- /readme:findings-history -->

### References

A provision that points to an article, a term or a law that is missing, repealed or named differently.

<!-- readme:findings-reference -->
- **fossil-ra9346-act-4180** (Lean, [PhLaw/Findings/Fossils.lean](PhLaw/Findings/Fossils.lean)). RA 9346 Sec. 3 says persons convicted of offenses punished with reclusion perpetua "shall not be eligible for parole under Act No. 4180, otherwise known as the Indeterminate Sentence Law". The Indeterminate Sentence Law in this repo is Act No. 4103; none of its twelve sections contains "4180". Reading: the number in RA 9346 Sec. 3 is a mistake for 4103, taken from the repo's identification of its stored text (data/act4103/source.json) as Act No. 4103. The Lean cites show the text, not the number of the Act. Act No. 4103 Sec. 3 names the Board of Pardons and Parole.
- **isl-life-imprisonment-is-not-a-code-penalty** (Read, [PhLaw/Isl.lean](PhLaw/Isl.lean)). Sec. 2 names 'life imprisonment', a penalty the Revised Penal Code does not list in Art. 25, which has reclusion perpetua. The model reads life imprisonment as reclusion perpetua. This is a reading, not a proof.
- **art80-repealed-still-cited** (Lean, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Arts. 12, 13, 24 and 68 refer to Art. 80, which has had no text since PD 1179 (1977-08-15); the cite of repeal proves Art. 80 is empty on 2026-01-01, and the 1977-08-14 cite shows it had text the day before.
- **habitual-criminal-not-defined** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 22 uses the term habitual criminal and sends the reader to rule 5 of Art. 62, which defines a habitual delinquent; the finding reads the two terms as one.
- **art29-this-act** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 29 ends with "this Act" although the Code calls itself "this Code" in Arts. 1 and 10; the text comes from RA 10592 (2013), so the phrase reads as the amending Act's own words copied into the Code. This finding takes the reading that the Code should refer to itself, which holds only if those words were not meant to stay as written.
- **book2a-special-temporary-disqualification** (Lean, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Arts. 76, 210 and 237 name 'special temporary disqualification'. Art. 25 names 'Perpetual or temporary special disqualification' and the phrase 'special temporary disqualification' is not in Art. 25. Art. 205 uses the order of Art. 25. The reading is that the phrase means temporary special disqualification with its words swapped. All three articles have the phrase since the 1932 original text.
- **book2a-art226-perpetual-disqualification** (Lean, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Art. 226 ends with 'perpetual disqualification', a name Art. 25 does not have: its scale has perpetual or temporary absolute disqualification and perpetual or temporary special disqualification. Art. 214 says 'perpetual special disqualification' and so did Art. 226 until RA 10951 (2017-09-16). The reading is that Art. 226 means perpetual special disqualification, the match of 'temporary special disqualification' earlier in the same sentence.
- **book2a-art160-habitual-criminal** (Lean, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Art. 160 exempts a convict 'who is not a habitual criminal' and starts with 'rule 5 of article 62'. Rule 5 of Art. 62 is the rule on habitual delinquency, and Art. 62 never says 'habitual criminal'. The reading is that 'habitual criminal' means the habitual delinquent of Art. 62. Art. 160 has had these words since the 1932 original text.
- **reference-art266a-this-act** (Lean, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 266-A defines "non-abusive" and "non-exploitative" "as used in this Act", but the text sits in the Code, and the article never says "this Code". The phrase "As used in this Act" first appears in the 2022-03-23 text (RA 11648); the text in force on 2022-03-22 does not have "this Act". Reading: "This Act" is read as a reference to the amending law, not to the Code, which has no defined term "this Act".
- **reference-art336-repealed-art335** (Lean, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 336 punishes acts of lasciviousness "under any of the circumstances mentioned in the preceding article", and the preceding article, Art. 335, has no text today. Reading: "The preceding article" is read as Art. 335, the article numbered before 336.
- **reference-art271-two-preceding-articles** (Lean, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 271's second paragraph covers crimes in "the two preceding articles", which are Art. 270 and Art. 269, and gives a lower penalty for the father or mother "of the minor". The word "minor" is not in Art. 269, which punishes an arrest to deliver a person to the authorities. Reading: "The two preceding articles" is read as Arts. 269 and 270, the two numbered before 271. The finding claims only that Art. 269 has no word "minor"; it does not claim a parent cannot arrest a child, or that Art. 270 has the same gap.
<!-- /readme:findings-reference -->

### Typos

Misspellings and garbled wording in the current text. Each names its article and quotes the words.

<!-- readme:findings-typo -->
- **art58-or-for-of** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 58 says "the additional penalty or absolute perpetual disqualification"; the word "or" stands where "of" is meant.
- **disqualification-word-order** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 25 names perpetual or temporary absolute disqualification, but Art. 58 writes "absolute perpetual" and "absolute temporary" and Art. 76 writes "special temporary disqualification".
- **art3-means-of-fault** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 3 says "but also means of fault"; the word "by" is missing before "means".
- **art14-wrong-capital** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 14(21) writes "the Wrong done" with a capital W in the middle of a sentence.
- **art19-whenever-capital** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 19(3) writes "or Whenever" with a capital W in the middle of a sentence.
- **art29-lestierro** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 29 says "is lestierro"; the word is "destierro".
- **art39-fight-felony** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 39(2) says "a fight felony"; the word is "light".
- **art70-correctional-spelling** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 70's scale spells "Prision correctional" where Art. 25 and Art. 71 spell "Prision correccional".
- **art84-may-authorized** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 84 says "may authorized"; the verb should be "authorize".
- **art88a-in-the-discretion** (Read, [PhLaw/Findings/ReadingBook1.lean](PhLaw/Findings/ReadingBook1.lean)). Art. 88-A begins "The court in the discretion may"; a word such as "its" is missing.
- **book2a-correctional-spelling** (Lean, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Arts. 128, 145, 177 and 195 write 'prision correctional' where the penalty is prision correccional, the spelling in the scale of Art. 25. Art. 128 uses both spellings in one article. Art. 128 has the spelling in the 1932 original text. Art. 195 got it on 1937-09-16 from CA 235, Art. 145 on 1938-04-22 from CA 264 and Art. 177 on 1949-06-14 from RA 379. The reading is that the word is a misspelling of the Art. 25 penalty and not a second penalty.
- **book2a-art195-degree-for-period** (Read, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Art. 195 (b) and (c) set a penalty 'in its maximum degree' and 'in its medium degree', while Art. 195 (a) says 'in its maximum period' and Art. 76 divides a divisible penalty into three 'periods', the minimum, the medium and the maximum. The reading is that 'degree' is a slip for 'period'. The 'degree' wording comes from CA 235 (1937-09-16).
- **book2a-art183-that-is** (Read, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Art. 183 says 'Provided, That is the person responsible', where 'if' is meant. The words come from RA 11594 (2021-10-29), which amended Art. 183.
- **book2a-art174-merit-of-service** (Read, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Art. 174 (2) says 'certificate of merit of service', where 'merit or service' is meant, as the text before 2017 read. RA 10951 (2017-09-16) changed 'or' to 'of'.
- **book2a-art179-capital-which** (Read, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Art. 179 prints 'Which' with a capital W in the middle of a sentence. It is in the 1932 original text.
- **book2a-art201-prescribed** (Read, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Art. 201 (2)(b) says 'which are prescribed by virtue hereof', where 'proscribed' is meant. The reading is that the list that follows names what the article forbids, so 'prescribed' (ordered) is a slip for 'proscribed' (forbidden). The words come from PD 969 (1976-07-24).
- **book2a-art223-prisoner-custody** (Read, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Art. 223 says 'the escape of a prisoner custody or charge', with words missing before 'custody' (for example 'under his'). It is in the 1932 original text.
- **book2a-coup-detat-spelling** (Read, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). The Code spells 'coup d'etat' two ways. Arts. 134-A and 135 write 'coup D′ÉTAT' with a prime sign and capitals, from RA 6968 (1990-10-26). Art. 136 had the same spelling from RA 6968 until RA 10951 (2017-09-16) respelled it 'coup d’etat' with a curly apostrophe.
- **book2a-art123-or-semicolon** (Read, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Art. 123 (2) ends 'without means of saving themselves or;', with the semicolon after 'or'. Before RA 7659 (1993-12-31) the text read 'themselves; or'.
- **book2a-art217-double-verb** (Read, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Art. 217 says 'shall consent, through abandonment or negligence, shall permit', with two verbs for one act. The Art. 217 text before RA 10951 (2017-09-16) read 'shall take or misappropriate shall consent, or through abandonment or negligence, shall permit', with a different slip; RA 10951 produced the present words.
- **book2a-art245-any-warden** (Read, [PhLaw/Findings/ReadingBook2a.lean](PhLaw/Findings/ReadingBook2a.lean)). Art. 245 (1) starts 'Upon any public officer', and (2) starts 'Any warden' with no 'Upon'. The reading is that (2) lacks the word 'Upon'. It is in the 1932 original text.
- **typo-correctional-spelling** (Lean, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Arts. 251, 258, 321 and 326 write "prision correctional" where the penalty is prision correccional, and Arts. 258 and 321 use both spellings in one article. Arts. 251 and 258 have the spelling in the 1932 original text. Arts. 321 and 326 got it on 1969-05-12 from RA 5467.
- **typo-art274-semicolon** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 274 has a semicolon inside the penalty phrase "arresto mayor; in its maximum period".
- **typo-art300-garbled** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 300 has the stray words "to a band," in its first sentence, which repeat "a band" from "by a band".
- **typo-art303-missing-in** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 303 reads "the cases enumerated articles 299 and 302", with no word between "enumerated" and "articles".
- **typo-art306-missing-or** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 306 lists "to obtain ransom, for any other purpose" with no "or" before the last purpose.
- **typo-art320-or-for-of** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 320 says "the commission or another violation of law" where "of" is meant. The typo is in the text from PD 1744 (1980-11-11).
- **typo-art326b-defendants** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 326-B writes "the defendants business" with no apostrophe. The text came with RA 5467 (1969-05-12), which added Art. 326-B.
- **typo-art361-stray-period** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 361 has a stray period inside a sentence: "libelous is. true".
- **typo-art337-offender-have** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 337 says "the offender have carnal knowledge", with a plural verb for a singular subject. The typo is in the text from RA 11648 (2022-03-23).
- **typo-art360-the-chapter** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 360 says "as provided for in the chapter" where "this chapter" is meant, as the paragraph before it says. The typo is in the text from RA 4363 (1965-06-19).
- **typo-art278-capital-years** (Read, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 278(4) writes "Years" with a capital letter, unlike "years" in items 1, 2 and 5. The capital letter is in the text from RA 10951 (2017-09-16).
- **typo-art365-less-serious-felony** (Lean, [PhLaw/Findings/ReadingBook2b.lean](PhLaw/Findings/ReadingBook2b.lean)). Art. 365's second paragraph says "less serious felony", its first paragraph says "less grave felony", and Art. 9 says "Less grave felonies" and does not contain the phrase "less serious felony".
<!-- /readme:findings-typo -->

## How it works

1. `tools/` scripts fetch the 1930 text and each amending law, and write JSON under `data/`. Each source page has a SHA-256 hash in the data.
2. Each amending law becomes a list of edits to named articles (`data/rpc/edits/`). `tools/gen_lean.py` turns the text and the edits into Lean files under `PhLaw/Rpc/`.
3. `PhLaw.rpc.replay_ok` in `PhLaw/Rpc.lean` states that replaying every edit from the 1930 text gives the text in force on the latest date. `PhLaw.rpc.history_ok` states the same for every date in between. The kernel checks both by evaluation.
4. A `cite` is a Lean check that a quoted passage is in an article's text on a given date. A changed word in a quote fails the build.
5. The 1987 Constitution, RA 9346 (death penalty), RA 9344 as amended by RA 10630 (juvenile justice) and Act No. 4103 are in Lean as one version each. They change how the code applies without changing its text.
6. The penalty model is in `PhLaw/Penalty/`. The Indeterminate Sentence Law is in `PhLaw/Isl.lean`.
7. `tools/audit.sh` fails on `sorry`, `native_decide` or a custom axiom. `tools/audit_axioms.py` prints the axioms of every name in the findings and fails on any axiom outside `propext`, `Classical.choice` and `Quot.sound`.

The Revised Penal Code data:

<!-- readme:rpc-history -->
- 83 amending laws in `data/rpc/amendments.json`, from act3999 (1932-12-05) to ra11926 (2022-08-23).
- 78 dated versions in `data/rpc/versions/`, from 1932-01-01 to 2022-08-23.
- 379 articles in the 2022-08-23 version. 15 of them have no text.
- 39 corrections to the 1930 source text in `data/rpc/corrections.json`.
<!-- /readme:rpc-history -->

The repo uses no Mathlib.

## How to run it

You need [elan](https://github.com/leanprover/elan) for Lean and [uv](https://docs.astral.sh/uv/) for Python. The Lean version is in `lean-toolchain`.

```sh
lake build
uv run pytest -q
bash tools/audit.sh
```

- `lake build` builds the text, the replay theorems, the model and the findings.
- `uv run pytest -q` runs the data tests. Some tests read the text back from Lean, so build first.
- `bash tools/audit.sh` runs the source scan and the axiom check.

To rebuild the tables in this README after a findings file changes:

```sh
uv run python tools/readme.py
```

The script rewrites only the blocks between `<!-- readme:... -->` markers. `tests/test_readme.py` fails when this README is out of date.

## Limits

- **No lawyer reviewed the readings.** Every finding is a reading of the words by the authors of this repo.
- **Case law is not modeled.** The findings describe the wording only. A court may have settled a point that a finding raises.
- **English text only.** The 1930 code was also enacted in Spanish. This repo uses the English text and not the Spanish text. It does not claim that the English text controls.
- **The history is not official.** No official consolidated text exists. The history is rebuilt from the amending laws. `data/rpc/compare.json` lists each difference from an unofficial consolidated edition.
- **The model makes choices.** For example, it offsets aggravating and mitigating circumstances by count where Art. 64 says "relative weight". The statements of the model findings name such choices.
- **Three outside laws only.** Special penal laws other than RA 9346, RA 9344 and Act No. 4103 are not modeled.

## Sources

- 1930 text: [Lawphil, Act No. 3815](https://lawphil.net/statutes/acts/act1930/act_3815_1930.html).
- Amending laws: the Lawphil page or other source named for each law in `data/rpc/amendments.json`.
- 1987 Constitution: [Lawphil](https://lawphil.net/consti/cons1987.html). The Ordinance comes from [Wikisource](https://en.wikisource.org/wiki/Constitution_of_the_Philippines_(1987)).
- RA 9346: [Lawphil](https://lawphil.net/statutes/repacts/ra2006/ra_9346_2006.html).
- RA 9344: [Lawphil](https://lawphil.net/statutes/repacts/ra2006/ra_9344_2006.html).
- RA 10630: [Lawphil](https://lawphil.net/statutes/repacts/ra2013/ra_10630_2013.html).
- Act No. 4103 with Act No. 4225 and RA 4203: [Act No. 4103](https://lawphil.net/statutes/acts/act1933/act_4103_1933.html), [Act No. 4225](https://lawphil.net/statutes/acts/act1935/act_4225_1935.html), [RA 4203](https://lawphil.net/statutes/repacts/ra1965/ra_4203_1965.html).
- Unofficial consolidated edition used for comparison: [The Corpus Juris, Act No. 3815](https://thecorpusjuris.com/legislative/acts/act-no-3815.php).

## Prior art and license

- [maria-rcks/chiLEAN](https://github.com/maria-rcks/chiLEAN) and [Kuberwastaken/leanvidhan](https://github.com/Kuberwastaken/leanvidhan) were read for ideas. No code was taken from either.
- Code: MIT, see `LICENSE`.
- Statute text: a work of the Philippine government with no copyright (RA 8293, Sec. 176). See `NOTICE`.
