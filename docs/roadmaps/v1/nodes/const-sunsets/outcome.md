# const-sunsets: outcome

Branch `feat/const-sunsets`. As-of date 2026-12-13 (`PhLaw.Const.Sunsets.asOf`). Includes the review-fix commit.

## Built

- `data/const/sunsets.json`: 43 classified provisions. Fields: `id`, `status` (spent, partly-spent, live), `end_year` (latest year the spent rule or spent part can operate, null for live), `kind` (date, derived, event, open-ended), `basis` (list of `{id, quote}`, each quote a substring of its section), `rule_left`, `note`. Top-level `as_of` and `note` with the assumptions.
- `PhLaw/Const/Sunsets.lean`: the model. Constants for the dates, `wordCount` (byte loop on `Text`), `art18Entries` (27, in order), `otherEntries` (16), `allProvisions` (311), theorems by `decide +kernel`. Theorems `spent_ids_and_years`, `partly_ids_and_years` and `live_ids` fix which provision has which status and end year. The whole text is counted once (`total_words`); the shares are derived from the theorem values.
- `PhLaw/Findings/ConstSunsets.lean`: cites for the basis quotes and re-stated theorems.
- `data/findings/const-sunsets.json`: 6 findings.
- `tests/test_const_sunsets.py`: ids exist, all 27 Art. XVIII sections classified, every basis quote in its section, `allProvisions` equals the text ids, Lean statuses, id lists and end years equal the JSON, Lean word theorems equal a Python count, no whitespace other than space and line feed.
- `PhLaw.lean`, `Audit.lean`, `README.md`, `FINDINGS.md` regenerated.

## Classification (43 entries)

| status | all | Art. XVIII | other |
| --- | --- | --- | --- |
| spent | 10 | 8 (sec1, 2, 5, 7, 12, 15, 20, 23) | 2 (art10.sec19, ordinance.sec4) |
| partly-spent | 5 | 3 (sec21, 26, 27) | 2 (art6.sec5, art17.sec2) |
| live | 28 | 16 | 12 |

Other live entries: art4.sec1, art5.sec2, art8.sec8, art9B.sec1, art9C.sec1, art9D.sec1, art11.sec4, art11.sec7, art12.sec20, art13.sec17, art14.sec7, ordinance.sec1.

Changes after review: Art. XVIII Sec. 25 is live (its 1991 date only starts the rule, so no text is spent). Sec. 26 is partly-spent on the six-month deadline for orders issued before ratification only (end year 1988); the eighteen-month authority is extendable by the Congress, an event outside the text, so it is "extendable, not shown spent".

## Words

- Whole Constitution: 25059 words (311 provisions). A word is a run of bytes other than space and line feed.
- Spent (10 whole sections): 475 words, 1 per cent rounded down, 189 basis points (1.89 per cent). Exact fraction 475/25059.
- Partly-spent (5 whole sections): 560 words. Spent plus partly-spent as an upper bound: 1035 words, 4 per cent rounded down.
- Live (28 sections): 5906 words (Python count; not a Lean theorem).
- Whole sections are counted. The spent part of a partly-spent section is not cut out.

## Findings and theorems (all in `PhLaw.Findings.ConstSunsets`)

- `const-sunsets-art18-classified` (model, lean): `art18_classified`, `classified_in_constitution`, `classified_unique`, `art18_spent` (8), `art18_partly` (3), `art18_live` (16), `spent_ids_years`, `partly_ids_years`, `live_ids_list`, and the Sec. 25 cites.
- `const-sunsets-spent-dated` (fossil, lean): `end_years_before_as_of`, `period_one_year`, `period_five_years`, `spent_ids_years`, plus 10 cites.
- `const-sunsets-spent-derived` (fossil, lean): `sectoral_seats_end` (1998), `spent_ids_years`, plus 6 cites.
- `const-sunsets-partly-spent` (fossil, lean): `partly_ids_years`, `partly_count_all` (5), `end_years_before_as_of`, plus 9 cites.
- `const-sunsets-event-ends-stay-live` (model, read): 10 cites, `live_ids_list`, `live_count_all` (28).
- `const-sunsets-spent-word-share` (fossil, lean): `constitution_words`, `spent_words_count`, `partly_words_count`, `spent_share_floor_percent`, `spent_share_bp`, `spent_or_partly_share_floor_percent`.

## Model assumptions (in the docstrings and findings)

- The text gives no ratification date. The model takes it as no later than 1987 (Art. XVIII Sec. 1 and Sec. 27). Months round up to whole years.
- "The first Congress" is the Congress of the Members first elected, who serve to June 30, 1992 (Art. XVIII Sec. 2).
- Sectoral seats end in 1998: first term to 1992, then two House terms of three years.
- An event the text does not date (a law passed, "first appointed", "as soon as practicable", an extension by the Congress) keeps a section or a part live.

## Provisions left out because they carry no date

Read and not classified, because no date, period or dated one-time act is in their words (they would be live): art12.sec9 ("Until the Congress provides otherwise", the National Economic and Development Authority), art12.sec4 ("Thereafter"), art3.sec19 ("hereafter" the Congress provides for the death penalty), ordinance.sec3 ("hereafter", provinces created and cities that grow), ordinance.sec2. art12.sec20, art13.sec17, art14.sec7 and art5.sec2 have the same kind of wording and are in the model as live entries.

## Deviations

- None outside owned and shared paths.

## Gotchas

- Art. XVIII Sec. 6 (until the first Congress is convened) is live by the brief's rule. Its end is the convening, an event the text neither dates nor says occurred. Sec. 20 differs: its duty is on the first Congress itself, whose Members' terms the text ends on June 30, 1992, so the text bounds it.
- Sec. 7, Sec. 20, Art. X Sec. 19 and Ordinance Sec. 4 are spent only through the derived assumptions. Change those assumptions in `Sunsets.lean` and the counts change.
- `eraseDups` over string ids is very slow in the kernel. The coverage theorems compare text values instead.
- `PhLaw.Const.Sunsets` still takes a while to build (the one 25 k-word count, the kernel's string comparisons on the id-list theorems). The build was about 26 s of user CPU after the review fix, against about 64 s before.
- `uv run python tools/audit_axioms.py` lists only Classical.choice, Quot.sound and propext, as for the rest of the repo.
