# Outcome: nirc-tax-model

## Built

- `PhLaw/Nirc/IncomeTax.lean`: the `tax-model` interface, names as in `contracts/tax-model.md`: `Row`, `Schedule`, `s1998`, `s1999`, `s2000`, `s2008`, `s2018`, `s2023`, `schedules`, `scheduleFor`, `tax`. Each table is checked against Sec. 24 with `cite` (`s1998_table`, `s1999_s2000_proviso`, `s2008_table`, `s2018_table`, `s2023_table`, plus `s2018_table_latest` and `s2023_table_latest` at 2026-04-09, where both TRAIN tables are still printed).
- Per schedule, proved for all incomes (no samples, no `native_decide`): `covers_<id>`, `continuous_<id>`, `monotone_<id>`. Years: s1998 1998, s1999 1999, s2000 2000 to 2007, s2008 2008 to 2017, s2018 2018 to 2022, s2023 2023 on.
  - `covers_s2008` is an iff: `tax s2008 i = none ↔ 500_000 < i ∧ i ≤ 5_000_000`. The other five give `∃ t, tax s i = some t`.
  - `continuous_<id>` states `tax s edge = some (next base * 100)` at every bracket edge.
  - `monotone_<id>`: `i ≤ j`, `tax s i = some a`, `tax s j = some b` give `a ≤ b`.
- `s2023_vs_s2018` and `s2018_vs_s2000` (same file): the comparison theorems, for all incomes.
- `PhLaw/Findings/NircTax.lean` and `data/findings/nirc-tax.json`: 3 findings, category `model`, proof Lean.
  - `nirc-tax-2023-below-2018`: the 2023 schedule taxes no income more than 2018 to 2022, and less above P250,000.
  - `nirc-tax-2018-above-2000-from-11833334`: against the 1997 text at 32%, TRAIN 2018 taxes no income more up to P11,833,333 and every income from P11,833,334 more (P3,751,666.55 against .56 at the last, .90 against .88 at the first). This matches the contract's "above P11.8 million".
  - `nirc-tax-2008-table-gap`: the RA 9504 print "Over P5000,000" leaves P500,001 to P5,000,000 in no row, so `tax` is `none` there.
- `PhLawTest/IncomeTax.lean`: known values (`tax s2023 1_000_000 = some 15_250_000`, row edges, the three 1997 years, the 2008 gap, `scheduleFor` for each year).
- Regenerated: `PhLaw.lean`, `Audit.lean`, `README.md`, `FINDINGS.md`.

## Deviations

- `s2023_vs_s2018` and `s2018_vs_s2000` are public in `IncomeTax.lean` and are outside the contract's Interface. They exist because `Row.has` is private, so only that module can unfold `tax` to prove them. Each docstring says it is the proof behind a finding in `PhLaw/Findings/NircTax.lean`. The findings module restates them (`schedule_2023_below_2018`, `schedule_2018_against_2000`).
- The per-schedule theorem names (`covers_s2023` and so on) are mine; the contract gives only the property names.
- `monotone` is proved per schedule by case split plus `omega`, not by one general lemma on sorted rows (the brief's hint). It runs in seconds and needs no list machinery.
- `years` end dates for s2000 (2007) and s2008 (2017) come from the next replacing law (RA 9504 and RA 10963), not from a statement in Sec. 24 itself. The `s2000` and `s2008` docstrings say so. Also checked: the 1997 table is still printed on 2006-11-21 (`s1998_table_last`) and the RA 9504 table on 2016-06-10 (`s2008_table_last`).

## Stubs left

- None.

## Gotchas

- The 2008 row is data as printed: `over = 5_000_000`, `excess = 500_000`. If `nirc-typos` later finds a scan of RA 9504 that prints "Over P500,000", change that one row to `over = 500_000`, drop `covers_s2008`'s gap (it becomes the plain `∃` form), and drop the finding `nirc-tax-2008-table-gap` and the typo finding. The cite `s2008_table` will then need the corrected quote and the data fix.
- Row membership: income `i` is in a row when `over < i` (or `i = 0`) and `i ≤ upTo`. The first row has `over = 0` and takes income 0.
- Proofs: `revert` the hypotheses into the goal, then `simp only` to unfold, `repeat' split`, then `simp at *; omega`. `simp_all` drops facts omega needs. A doc comment before `cite` is a parse error.
- Inputs are whole pesos after exemptions. Left out, as in the contract: personal exemptions, the 8% option, passive income, corporations, withholding, centavo incomes.

## Proposed learnings

- None.

## Verification

- `lake build PhLaw.Nirc.IncomeTax PhLaw.Findings.NircTax`: ok.
- `lake build PhLawTest.IncomeTax`: ok.
- `lake build`: Build completed successfully (233 jobs), before the review fixes. After them: `lake build PhLaw.Nirc.IncomeTax PhLaw.Findings.NircTax PhLawTest.IncomeTax` ok.
- `uv run pytest -q`: 1678 passed, 0 failed, 7 skipped (before the fixes); after them `tests/test_findings.py` only.
- `bash tools/audit.sh`: ok, 538 names use only Classical.choice, Quot.sound, propext.
- `tools/audit_axioms.py` and `tools/readme.py` rerun.

## Size

- Estimated M, actual M.
- Risk estimated low, measured low. Only new files plus regenerated files.
