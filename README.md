# ph-law-lean

Philippine law as Lean 4 programs.

| Instrument | Id | In Lean |
|---|---|---|
| Revised Penal Code (Act No. 3815, 1930) | `rpc` | Full history from 1930, penalty model |
| National Internal Revenue Code of 1997 (RA 8424) | `nirc` | Full history from 1998, income tax schedules |
| Civil Code of the Philippines (RA 386, 1950) | `civil` | Full history from 1950, legitime model |
| Family Code of the Philippines (EO 209, 1987) | `family` | Full history from 1988 |
| Labor Code of the Philippines (PD 442, 1974) | `labor` | Full history from 1974 |
| Local Government Code of 1991 (RA 7160) | `lgc` | Base text of 1992 only |
| 1987 Constitution | `const` | One version, cross-references, vote and martial law models, spent provisions |
| RA 9346 (death penalty abolished) | `ra9346` | One version |
| RA 9344, as amended by RA 10630 (juvenile justice) | `ra9344` | One version |
| Act No. 4103 (Indeterminate Sentence Law) | `act4103` | One version, sentence model |

- For the RPC, the NIRC, the Civil Code, the Family Code and the Labor Code, Lean's kernel replays every amending law from the base text to the text in force today.
- The RPC penalty rules and the Indeterminate Sentence Law are Lean functions with proved properties.
- The six graduated income tax schedules the NIRC has printed since 1998 (Sec. 24(A)(2)) are Lean functions. Each is checked against its text with a `cite` and proved continuous and monotone. Every schedule but one is proved to cover every income: the 2008 table, as RA 9504 printed it, has no row from P500,001 to P5,000,000.
- The legitimes of the compulsory heirs under Civil Code Arts. 887 to 901 are a Lean function. It is proved never to give away more than the whole estate, and to keep the ratios the Code sets between heirs. A second model, `PhLaw.Family.Legitime`, applies the Family Code's Art. 176 (one-half of a legitimate child's legitime for each illegitimate child) on top of the same Civil Code articles.
- A `cite` checks that a quoted passage is in an article or section on a given date. A wrong quote fails the build.

This is not an official edition and gives no legal advice.

## Findings

The program found fossils, contradictions, dangling references and typos in the RPC, the NIRC, the Civil Code and the Constitution. They are listed in [FINDINGS.md](FINDINGS.md).

<!-- readme:summary -->
258 findings in 31 files under `data/findings/`.

| Category | Lean | Read | Total |
|---|---:|---:|---:|
| fossil | 26 | 4 | 30 |
| contradiction | 6 | 15 | 21 |
| model | 42 | 3 | 45 |
| history | 24 | 5 | 29 |
| reference | 36 | 8 | 44 |
| typo | 13 | 76 | 89 |
| total | 147 | 111 | 258 |
<!-- /readme:summary -->

**Lean** means a theorem proves the claim. **Read** means the claim is a human reading, and Lean checks only its quotes.

## Data

Revised Penal Code:

<!-- readme:rpc-history -->
- 83 amending laws in `data/rpc/amendments.json`, from act3999 (1932-12-05) to ra11926 (2022-08-23).
- 78 dated versions in `data/rpc/versions/`, from 1932-01-01 to 2022-08-23.
- 379 articles in the 2022-08-23 version. 15 of them have no text.
- 39 corrections to the 1930 source text in `data/rpc/corrections.json`.
<!-- /readme:rpc-history -->

National Internal Revenue Code:

<!-- readme:nirc-history -->
- 33 amending laws in `data/nirc/amendments.json`, from ra9224 (2003-08-29) to ra12316 (2026-04-09).
- 33 dated versions in `data/nirc/versions/`, from 1998-01-01 to 2026-04-09.
- 339 sections in the 2026-04-09 version. 4 of them have no text.
- 21 corrections to the 1997 source text in `data/nirc/corrections.json`.
<!-- /readme:nirc-history -->

Civil Code:

<!-- readme:civil-history -->
- 7 amending laws in `data/civil/amendments.json`, from ra6268 (1969-06-18) to ra11057 (2018-08-17).
- 8 dated versions in `data/civil/versions/`, from 1950-08-30 to 2018-08-17.
- 2270 articles in the 2018-08-17 version. 302 of them have no text.
- 8 corrections to the 1950 source text in `data/civil/corrections.json`.
<!-- /readme:civil-history -->

Family Code:

<!-- readme:family-history -->
- 5 amending laws in `data/family/amendments.json`, from ra6809 (1989-12-18) to ra10572 (2013-06-15).
- 6 dated versions in `data/family/versions/`, from 1988-08-03 to 2013-06-15.
- 257 articles in the 2013-06-15 version. 2 of them have no text.
- 1 corrections to the 1988 source text in `data/family/corrections.json`.
<!-- /readme:family-history -->

Labor Code:

<!-- readme:labor-history -->
- 45 amending laws in `data/labor/amendments.json`, from pd626 (1975-01-01) to ra11360 (2019-10-01).
- 41 dated versions in `data/labor/versions/`, from 1974-11-01 to 2019-10-01.
- 393 articles in the 2019-10-01 version. 87 of them have no text.
- 36 corrections to the 1974 source text in `data/labor/corrections.json`.
<!-- /readme:labor-history -->

Local Government Code:

<!-- readme:lgc-history -->
- 12 amending laws in `data/lgc/amendments.json`, from ra7808 (1994-09-03) to ra12001 (2024-07-05).
- 13 dated versions in `data/lgc/versions/`, from 1992-01-01 to 2024-07-05.
- 536 sections in the 2024-07-05 version. 20 of them have no text.
- 136 corrections to the 1991 source text in `data/lgc/corrections.json`.
<!-- /readme:lgc-history -->

The 1987 Constitution, RA 9346, RA 9344 (as amended by RA 10630) and Act No. 4103 are in Lean as one version each.

Each instrument has an id that is both its `data/<id>/` folder and its Lean namespace. `PhLaw/Kernel/` holds the code they share and names no instrument.

## Run it

You need [elan](https://github.com/leanprover/elan) and [uv](https://docs.astral.sh/uv/).

```sh
lake build           # text, replay theorems, penalty model, findings
uv run pytest -q     # data tests; build first
bash tools/audit.sh  # no sorry, no native_decide, no custom axioms
```

After a findings file changes, run `uv run python tools/readme.py` to rebuild the generated blocks in this file and in FINDINGS.md.

## Check a bill

Bills work on the RPC only. A proposed amendment is a JSON file in `data/rpc/bills/`: the same `edits` as an amending law, with `"bill"` in place of `"law"` (see `examplefine.json`). The two files there are examples, not real bills.

```sh
uv run python tools/bill.py data/rpc/bills/examplerepeal.json          # report
uv run python tools/bill.py data/rpc/bills/examplefine.json --lean     # also writes PhLaw/Bills/Examplefine.lean
```

The report says whether every edit applies to today's text, which `Article <n>` or `Art. <n>` mentions the bill leaves pointing to a repealed or missing article, and which penalties and fines each replaced article names before and after. Exit code 0 means the bill applies and breaks no reference. `--lean` writes a theorem that the bill applies, which `lake build` checks by `decide +kernel`. Effects through other articles, such as "one degree lower than Art. 248", are not followed. Mentions written in words ("article seventy-one") and relative ones ("the next preceding article") are not found.

## Limits

- No lawyer reviewed the readings.
- Case law is not modeled.
- The Civil Code legitime model follows the Civil Code text and does not apply Family Code Art. 176. The Family Code model beside it does, and reads the Civil Code articles RA 9255 left unrepealed as still in force.
- The English text is used. The 1930 code was also enacted in Spanish, and this repo does not claim the English text controls.
- The Family Code history lists the five laws found that name its articles (RA 6809, 8533, 9255, 9858, 10572). Later adoption laws that overtake Arts. 183 to 193 without naming them are not applied. The text is the English text of EO 209 and is not official.
- Each history is rebuilt from the amending laws and is not official. `data/rpc/compare.json` and `data/nirc/compare.json` list each difference from an unofficial consolidated edition.
- The penalty model makes choices, such as offsetting circumstances by count where Art. 64 says "relative weight". The model findings name them.
- The income tax model takes taxable income in whole pesos. The 8% option, passive income, corporations, withholding and revenue regulations are left out.

## Sources

The 1930 RPC, the 1997 NIRC, the 1950 Civil Code, the 1988 Family Code, the amending laws and the outside laws come from [Lawphil](https://lawphil.net), with one NIRC amending law from another site. Each amending law's source is in `data/<id>/amendments.json`, and each outside law's source is in `data/<id>/source.json`. The Civil Code was checked against two more copies, from The Corpus Juris and the Supreme Court E-Library, saved in `data/civil/sources/`. The Family Code's base text is the Supreme Court E-Library copy of EO 209 with EO 227 applied, checked against Lawphil's copy, and its amending laws come from Lawphil with dates from the E-Library; the pages are saved in `data/family/sources/`. The Constitution's Ordinance comes from [Wikisource](https://en.wikisource.org/wiki/Constitution_of_the_Philippines_(1987)).

## License

- Code: MIT, see `LICENSE`.
- Statute text: a work of the Philippine government with no copyright (RA 8293, Sec. 176). See `NOTICE`.
- [maria-rcks/chiLEAN](https://github.com/maria-rcks/chiLEAN) and [Kuberwastaken/leanvidhan](https://github.com/Kuberwastaken/leanvidhan) were read for ideas. No code was taken from either.
