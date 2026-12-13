# civil-refs outcome

## Built

- `PhLaw/Findings/CivilRefs.lean`, namespace `PhLaw.Findings.CivilRefs`. "Today" is 2018-08-17, the date of the latest Civil Code version.
  - Section 1, a computed reference check. A scanner reads every "article N" and "articles N, M and K" list (with ", No. N" and ", paragraph N" skipped and " to " read as a range) in all 2270 articles. The 2270 articles are cut into 14 groups of at most 45 kB of text. Each group has its own `decide +kernel` proof (`refsK_ok`), and `groups_cover` (by `rfl`) joins them. `report_eq` states the result over `civil.articles`: 224 lists name 376 article numbers, and 19 (source, target) pairs name an article with no text. `ids_match` proves that the n-th article has id n.
  - Section 2, `only_2_and_1146_edited`: of the articles with text on 2018-08-17, only Arts. 2 and 1146 have more than one version, and 302 articles have no text. Each "keeps its 1950 text" claim in the findings rests on this theorem.
  - Sections 3 to 14: dated `cite`s and small theorems for each reading finding.
- `data/findings/civil-refs.json`: 14 findings.
- Regenerated: `Audit.lean` (`tools/audit_axioms.py`), `README.md` and `FINDINGS.md` (`tools/readme.py`), `PhLaw.lean` (`tools/gen_root.py`).

## Where

- Lean: `PhLaw/Findings/CivilRefs.lean`. Findings: `data/findings/civil-refs.json`.
- Check: `lake build PhLaw.Findings.CivilRefs && uv run pytest -q tests/test_findings.py`.

## Findings

| id | category | proof |
| --- | --- | --- |
| civil-refs-computed-scan | reference | lean |
| civil-refs-dead-references | reference | lean |
| civil-twenty-one-after-ra6809 | contradiction | read |
| civil-fossil-abolished-courts | fossil | read |
| civil-book1-titles-not-named-by-family-code | contradiction | read |
| civil-arts376-412-vs-ra9048 | contradiction | read |
| civil-waters-vs-water-code | contradiction | read |
| civil-art1673-vs-rent-control | contradiction | read |
| civil-ra11057-named-articles-stand | fossil | read |
| civil-art2244-vs-labor-code-art110 | contradiction | read |
| civil-art13-vs-administrative-code-sec31 | contradiction | read |
| civil-art2-such-publication-after-eo200 | fossil | lean |
| civil-art1146-martial-law-proviso | fossil | read |
| civil-art48-vs-constitution-art4 | contradiction | lean |

Totals: 2 reference, 4 fossil and 8 contradiction. By proof, 4 are `lean` (both reference findings, `civil-art2-such-publication-after-eo200` and `civil-art48-vs-constitution-art4`) and 10 are `read`. The 10 read findings rest on a law outside this repo: the Family Code, RA 6809, RA 9048, PD 1067, RA 9653, RA 11057's own text, the Labor Code, EO 292, BP 129 or Proclamation No. 2045. That law is named in the statement. Where its words are given, they come from the Lawphil page (below) and are not checked by a `cite`, as the brief says. Their Civil Code side is still backed by theorems beyond the quotes: `only_2_and_1146_edited` (no edit since 1950), and `book1_what_stands` / `ra11057_named_articles` (which articles stand). After the orchestrator's ruling, no statement says a phrase occurs "only" in the articles listed: the whole-text phrase scan was dropped for build time.

Computed reference result: 224 lists, 376 article numbers, 19 pairs in 13 articles (305, 308, 368, 887, 1287, 1489, 1490, 1811, 2206, 2261, 2262, 2264, 2266) naming 15 Book I articles that EO 209 repealed (88, 89, 101, 191, 283, 284, 287, 289, 290, 291, 294, 301, 302, 315, 320). None of the lists names Arts. 2093 to 2123 or 2140 to 2141 (RA 11057), and none names a number outside 1 to 2270.

No reference points into the RA 11057 ranges (Arts. 2093 to 2123, 2140 and 2141); the orchestrator ruled that this is fine. The brief had expected many. The pledge and chattel mortgage words are left in articles that use no number (Arts. 2085, 2092, 2241, 2243, 1484, 2124), and `civil-ra11057-named-articles-stand` covers those.

## Outside-law sources checked

Each paraphrase or quote of an outside law was checked against its Lawphil page, fetched with `curl` on 2026-12-14 (all 200) and kept only in the session scratchpad, not in `data/civil/sources/`. The clause each statement relies on:

- RA 9653, https://lawphil.net/statutes/repacts/ra2009/ra_9653_2009.html. Sec. 12: "Except when the lease is for a definite period, the provision of paragraph (1) of Article 1673 of the Civil Code of the Philippines, insofar as they refer to residential units covered by this Act, shall be suspended during the effectivity of this Act". The earlier draft also said that PD 20 and BP 877 had a like clause. Neither law was fetched, so that clause was dropped.
- RA 6715, https://lawphil.net/statutes/repacts/ra1989/ra_6715_1989.html. Sec. 1 gives Labor Code Art. 110: "In the event of bankruptcy or liquidation of an employer's business, his workers shall enjoy first preference as regards their unpaid wages and other monetary claims, any provision of law to the contrary notwithstanding. Such unpaid wages and monetary claims shall be paid in full before the claims of the Government and other creditors may be paid."
- EO 292, https://lawphil.net/executive/execord/eo1987/eo_292_1987.html. Book I, Sec. 31: "\"Year\" shall be understood to be twelve calendar months; \"month\" of thirty days, unless it refers to a specific calendar month in which case it shall be computed according to the number of days the specific month contains". Final Provisions, Sec. 27: "All laws, decrees, orders, rules and regulations, or portions thereof, inconsistent with this Code are hereby repealed or modified accordingly."
- EO 209 (Family Code), https://lawphil.net/executive/execord/eo1987/eo_209_1987.html.
  - Art. 41 was checked but is no longer used (review): it relies on Civil Code Art. 391 itself, so it treats Title XIV as standing.
  - Art. 153: "The family home is deemed constituted on a house and lot from the time it is occupied as a family residence."
  - Repealing article, printed there as "Article 253": "Titles III, IV, V, VI, VIII, IX, XI, and XV of Book 1 of Republic Act No. 386, otherwise known as the Civil Code of the Philippines, as amended, ... inconsistent herewith are hereby repealed." Lawphil numbers it 253; civil-survey gives the official number as 254.
  - Art. 176 is not used.
- RA 6809, https://lawphil.net/statutes/repacts/ra1989/ra_6809_1989.html. Sec. 1 gives Family Code Art. 234: "Unless otherwise provided, majority commences at the age of eighteen years." The statement now quotes "Unless otherwise provided" and reads Arts. 1426 and 1427 subject to it. Sec. 3 gives Family Code Art. 236: "Contracting marriage shall require parental consent until the age of twenty-one." It also keeps the duty for "children and wards below twenty-one years of age mentioned in the second and third paragraphs of Article 2180 of the Civil Code".
- PD 1067, https://lawphil.net/statutes/presdecs/pd1976/pd_1067_1976.html.
  - Art. 100(a): "The provisions of the Spanish Law on Waters of August 3, 1866, the Civil Code of Spain of 1889 and the Civil Code of the Philippines (R.A. 386) on ownership of waters, easements relating to waters, use of public waters and acquisitive prescription on the use of waters, which are inconsistent with the provisions of this Code".
  - Art. 100(c): "The provisions of Act No. 2152, as amended, otherwise known as the Irrigation Act".
  - Art. 3(b): "All waters that belong to the State can not be the subject to acquisitive prescription."
- RA 9048, https://lawphil.net/statutes/repacts/ra2001/ra_9048_2001.html.
  - Title, in Lawphil's capitals: "AMENDING FOR THIS PURPOSE ARTICLES 376 AND 412 OF THE CIVIL CODE OF THE PHILIPPINES".
  - Sec. 1: "except for clerical or typographical errors and change of first name or nickname which can be corrected or changed by the concerned city or municipal civil registrar or consul general".
- RA 10172, https://lawphil.net/statutes/repacts/ra2012/ra_10172_2012.html. Sec. 1: "the day and month in the date of birth or sex of a person where it is patently clear that there was a clerical or typographical error or mistake in the entry".
- BP 129, https://lawphil.net/statutes/bataspam/bp1981/bp_129_1981.html.
  - Sec. 13 creates Regional Trial Courts.
  - Sec. 25 establishes Metropolitan, Municipal and Municipal Circuit Trial Courts.
  - Sec. 44: "the Courts of First Instance, ... the City Courts, the Municipal Courts, and the Municipal Circuit Courts ... Upon such declaration, the said courts shall be deemed automatically abolished".
  - Approved 1981-08-14.
  - The page does not contain "justice of the peace". The earlier draft said BP 129 reorganized courts generally. The statement now says only what Secs. 13, 25 and 44 say, and that BP 129 does not use the words "justice of the peace".
- Proclamation No. 2045, https://lawphil.net/executive/proc/proc1981/proc_2045_1981.html. "do hereby revoke Proclamation No. 1081 ... and Proclamation No. 1104 ... and proclaim the termination of the state of martial law throughout the Philippines". It was done on "this 17th day of January, in the year of Our Lord, nineteen hundred and eighty-one".
- RA 11057 Sec. 66: checked against the saved `data/civil/sources/ra11057.html`. The lead-in is quoted word for word: "The following laws, and all laws, decrees, orders, and issuances or portions thereof, which are inconsistent with the provisions of this Act, are hereby repealed, amended, or modified accordingly:". Item (b) reads "Articles 2085-2123, 2127, 2140-2141, 2241, 2243, and 2246-2247 of Republic Act No. 386".

No statement was found unsupported beyond the two fixes above (PD 20 and BP 877, and the BP 129 wording) and the RA 6809 "Unless otherwise provided". No finding was dropped.

## Review fixes

- Art. 1146: `ml_1146` now starts at "However, when the action arises from or out of". Every Civil Code phrase quoted in a statement was checked against a `cite` named by the same finding. The phrases left without a cite are outside-law text (listed above) or descriptions of the scanner's syntax. Art. 13's months sentence got its own cite, `year_13_months`.
- The Family Code finding drops the Art. 41 vs Art. 390 pair and keeps Art. 153 vs Art. 224. `absence_390` is removed.
- Art. 13 vs EO 292 Sec. 31 is limited to years. The months rules agree.
- The waters finding adds PD 1067 Art. 3(b) against Art. 504(2).
- The twenty-one finding marks its reading with "Reading:" and gives RA 6809 Sec. 3.
- Art. 48: "as in the 1935 Constitution" is dropped. The theorem `const_art4_sec1_no_office` shows that Const. Art. IV, Sec. 1 contains neither "elected" nor "public office".
- Courts: `cfi_1030_approval` cites Art. 1030 "the approval of the Court of First Instance". Art. 2 now says "a rule the 1950 text did not have", without "spent".

## Rejected leads

- **EO 209 Art. 254 "as amended"**: in the Family Code's repealing article, "as amended" follows the name of RA 386, not Title XI. The words say nothing about the Civil Code text. EO 209 cannot be quoted here. Arts. 334 to 348 are already shown repealed by PD 603 (`book1_what_stands`).
- **PD 1083 Art. 187 (Muslim Code)**: it makes the Civil Code suppletory. No Civil Code wording conflicts with it.
- **Labor Code repealing clause vs Arts. 1689 to 1712 (household service)**: the clause names no article. The house-helper rules (for example Art. 1695, "not more than ten hours a day") were not compared with the Labor Code or RA 10361, because no copy of either law was saved.
- **Art. 2209 legal interest**: the rate was changed by Central Bank and BSP circulars, not by a law. The text's "six per cent per annum" equals the rate in force since 2013, so the wording shows no conflict.
- **Administrative Code Book I Sec. 18 vs Art. 2**: it restates the EO 200 rule and does not conflict with the text. The Art. 2 point is in `civil-art2-such-publication-after-eo200`.
- **Arts. 2242 and 2244 vs RA 11057 and RA 10142 Sec. 133**: neither law was saved or checked. Art. 2244 is covered against the Labor Code.
- **RA 7192 (women's capacity) vs Art. 39**: RA 7192 was not saved, so its wording was not checked. Art. 39 is in `civil-twenty-one-after-ra6809` for its age.
- **PD 603 Art. 5 vs Arts. 40 and 41**: it restates the rule and does not change it (civil-survey).
- **RA 11057's real effective date**: this is a dating question for the amendment list, not wording.
- **Typo lead for civil-typos**: Art. 1358 prints "are governed by articles, 1403, No. 2 and 1405." with a stray comma after "articles" (cite `ref_1358_comma`). The scan does not read that list, and the scan statement lists it under Limits.
- **Typo leads**: belong to `civil-typos` and are skipped as the brief says. These are the unclear Arts. 534, 574, 717, 1008, 1783 and 1998, "Upon injury" in Art. 1146, "On who succeeds", the printing of RA 6514 Art. 95, the 1950 effectivity date (Lara), and the civil-base typo leads.

## Deviations

- None outside owned and shared paths.

## Gotchas

- Kernel cost: `lake build PhLaw.Findings.CivilRefs` takes about 2.3 minutes with a warm cache (135 s measured, 189 jobs, machine under memory pressure). The reference scan and `ids_match` dominate. A second whole-text scan for five phrases ("twenty-one", "Court of First Instance", "justice of the peace", "chattel mortgage", "Special Law of Waters") worked but added about 5 minutes (382 s for the module). The orchestrator ruled to drop it. The fastest version tried checked the first byte, then one phrase, on 88-byte windows. `contains` on 512-byte windows, a non-tail `|||` recursion and a `findKey` search per phrase were all slower.
- The written lists were generated by a Python mirror of the Lean scanner (byte by byte, the same 64 + 96 byte windows). The mirror agrees with an unwindowed regex. If the text changes, regenerate the lists and rerun the `refsK_ok` proofs.
- `tools/audit.sh` fails on the bare word for a custom kernel assumption anywhere in a Lean file, comments included. The module avoids it.
