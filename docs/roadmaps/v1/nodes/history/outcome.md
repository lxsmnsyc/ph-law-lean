# Outcome: history

## Built

- `PhLaw/Findings/History.lean`: 8 timeline findings as dated `cite`s and theorems, all by `decide +kernel` with no axioms.
- `data/findings/history.json`: the 8 findings. `Audit.lean` and `PhLaw.lean` regenerated.
- Findings: most-amended articles (Art. 142, 9 versions); Art. 114 death wording unchanged from 1987-02-01 to 1993-12-30, then RA 7659 (text only, no view on constitutional repeal); Art. 81 lethal injection after RA 9346; Art. 125 PD 1404 text until EO 191 (EO 59 not modeled); Art. 202 around RA 10158 and RA 11862; rape Art. 335 to 266-A (Read); age twelve to sixteen (RA 11648); PD 970 paragraph in Arts. 138 and 142 (both proved) and the "increase" that is lower (uses `Penalty.slot`).

## Deviations

- The brief says the death penalty was removed from the text. Art. 114 shows no change from 1987-02-01 to 1993-12-30. The finding states only that.
- Art. 125 text is compared on 1986-11-09 and 1987-06-09 because no version exists on 1986-11-10.

## Stubs left

- None.

## Gotchas

- Version counts include the 1932 version. A new law changes the counts in `art142_most_versions`.
- Dates in cites are the `effective` dates from `data/rpc/amendments.json`.

## Proposed learnings

- None.

## Verification

- `lake build PhLaw.Findings.History`: pass. `lake env lean Audit.lean`: pass. `bash tools/audit.sh`: ok, 124 names. `uv run pytest -q tests/test_findings.py`: 5 passed.

## Size

- Estimated M, actual M.
- Risk estimated low, measured low.
