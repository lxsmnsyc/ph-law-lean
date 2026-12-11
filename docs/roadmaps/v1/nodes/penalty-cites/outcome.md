# Outcome: penalty-cites

## Built

- `PhLaw/Penalty/Cites.lean`: 38 `cite`s in `PhLaw.Penalty.Cites`, all against `rpc.art<N> at 2026-01-01` (the text of 2022-08-23). They cover every quote under "Cites to add" in the `penalty-model` outcome: Art. 25 (9 class words), Art. 27 (6 ranges, reclusion perpetua included), Art. 61 (2), Art. 63 (3), Art. 64 (6), Art. 70 (threefold, 40 years, 30 years, and the whole scale as one quote), Art. 71 (both scales, each as one quote) and Art. 76 (5 table rows, plus "From 1 to 2 months.").
- `data/findings/penalty.json`: all 10 findings have `quotes`, and `names` list the matching cites. Articles lists gained the cited articles (for example `rpc.art25`).
- `PhLaw/Isl.lean`: 5 cites checking the penalty words of the worked examples: 3 against today's text and 2 at 1933-01-01 (Arts. 309 and 315): Art. 249 (homicide, reclusion temporal), Art. 309 par. 3 (theft, prision correccional minimum and medium) and Art. 315 1st par. (estafa, prision correccional maximum to prision mayor minimum). `data/findings/isl.json`: finding `isl-two-period-lower-degree` gets the Art. 309, 315 and 61 quotes, including both 1933 quotes. The Art. 249 cite is attached to the first Isl finding.
- `PhLaw.lean` and `Audit.lean` regenerated.

## Deviations

- Quotes are cited at 2026-01-01 only, not at 1930. The Art. 25, 63, 64 and 76 text is the 1930 text and is unchanged.
- Art. 70 and 71 scales are cited as one multi-line quote each (with `\n`), not item by item.
- The peso amounts of Arts. 309 and 315 are not cited. The two quotes stop after the first words of the amount clause so that the paragraph is unique.

## Stubs left

- None.

## Gotchas

- Quotes the RPC history did not contain: none. Every quote in "Cites to add" is in today's text.
- Art. 70 prints "Prision correctional" (sic) in its scale. The scale cite uses that spelling.
- Art. 70 scale and Art. 25 list "Reclusion perpetua" and the other class words with the trailing comma or full stop as printed.
- `PhLaw.Penalty.Cites` imports only `PhLaw.Rpc.Book1.Title03`. `PhLaw.Isl` imports `PhLaw.Rpc.Book2.Title08` and `Title10` instead of `PhLaw.Rpc`, so neither module rebuilds the replay proofs.
- The 1933 cites show Arts. 309 and 315 have the same penalty words in 1933 as today (the 1933 text spells `prision` without the accent).
- The Art. 64 finding says that equal counts giving the medium period is the model's reading of rule 4, not the text. Rule 1 covers only the case of no circumstances.

## Proposed learnings

- None.

## Verification

- `lake build PhLaw.Penalty.Cites PhLaw.Isl`: passes (29 jobs).
- `bash tools/audit.sh`: ok, 116 names use only `Classical.choice`, `Quot.sound`, `propext`.
- `uv run pytest -q tests/test_findings.py`: 4 passed.
- No `sorry`, `native_decide`, custom axiom or Mathlib.

## Size

- Estimated S, actual S.
- Risk estimated low, measured low.
