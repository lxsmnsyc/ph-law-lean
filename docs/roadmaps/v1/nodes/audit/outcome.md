# Outcome: audit

## Built

- `tools/audit_axioms.py`: collects every name in `data/findings/*.json`, plus `PhLaw.rpc.replay_ok` when a file under `PhLaw/` mentions `replay_ok`. Writes `Audit.lean` (one `import` per module under `PhLaw/` except `PhLaw.Dump`, then one `#print axioms` line per name). Runs `lake build PhLaw`, then `lake env lean Audit.lean`. Exit 1 on any axiom outside `propext`, `Classical.choice`, `Quot.sound`, on a Lean error, on a name with no report, or on unreadable findings. With no names it skips Lean and exits 0.
- `Audit.lean`: generated file, committed. The script rewrites it on every run.

## Deviations

- None. `tools/audit.sh` is unchanged: its `-w` grep for `axiom` does not match `axioms`, so `#print axioms` lines pass the source scan.

## Stubs left

- None.

## Gotchas

- `import PhLaw` fails: the `PhLaw.+` glob does not build the root module, so it has no olean. `Audit.lean` imports each module instead.
- A new finding name is audited only when its module is under `PhLaw/`.
- `Audit.lean` changes in git whenever findings change. Commit the regenerated file or ignore the diff.
- The script prints a name's axioms only on failure.

## Proposed learnings

- Do not write `import PhLaw` in tools or tests | the glob never builds the root module | `tools/` | no

## Verification

- `bash tools/audit.sh` on empty `data/findings/`: exit 0.
- Scratch module with a clean theorem and one using `sorryAx`, scratch findings file naming both: exit 1, `Scratch.bad uses sorryAx`. With only the clean name: exit 0. Scratch files deleted.
- `lake build`, `uv run pytest -q`, `bash tools/audit.sh`: see log.

## Size

- Estimated S, actual S.
- Risk estimated low, measured low.

## Landed

- Commit `8b006e8` on `main`, 2026-12-11.
