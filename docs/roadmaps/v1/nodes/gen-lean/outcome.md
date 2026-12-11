# Outcome: gen-lean

## Built

- `tools/gen_lean.py`: writes the Revised Penal Code and its history as Lean. Deterministic. `--check` exits 1 when a file on disk is out of date. It runs `tools/replay.py` in process, so its input is the same replay that wrote `data/rpc/versions/`.
- `PhLaw/Rpc/Book<N>/Title<NN>.lean` (generated, 21 modules): one module per Book and Title, in the contract's Generated form. Each article is `PhLaw.rpc.art<id>` (`art266A`, `art88a`, `art0`). It has one `version` for 1932-01-01 (`act3815`) and one for each date an edit touched it. That version names the last law that touched it on that date. Each module ends with `register_instrument "rpc" [...]`.
- `PhLaw/Rpc/Edits.lean` (generated): each of the 83 laws as `PhLaw.rpc.law.<id> : List Edit`, 287 edits in all. An edit names an article by its position in the latest version (`Nat`), with the article id in a comment.
- `PhLaw/Rpc/Replay.lean` (hand-written): `Edit` (`replace`, `insert`, `repeal`), `State := List (Option Text)`, `Edit.apply`, `replay`, `Step`, `stateAt`, `checkSteps`, `touchesAll`. `Edit.apply` returns `none` when the state is wrong for the edit: `insert` needs an empty slot, `repeal` needs text, `replace` needs a valid position. These are the checks `tools/replay.py` makes.
- `PhLaw/Rpc.lean` (generated): `articles` (379, latest order), `steps` (77 dates), `edits`, `listed`, and three theorems, all by `decide +kernel`:
  - `replay_ok : replay (stateAt articles (date! 1932-01-01)) edits = some (stateAt articles (date! 2022-08-23))`. Depends on `propext` only.
  - `history_ok : checkSteps articles (stateAt articles (date! 1932-01-01)) steps = true`. After each of the 77 dates, the replayed state equals every article's text on that date. Depends on `propext` only.
  - `listed_ok`: every article that `data/rpc/amendments.json` lists for a law is touched by an edit of that law. No axioms.
- The edits and the article histories are separate `text!` literals. The kernel compares them, so the theorems do not hold by shared definitions.
- `tests/test_roundtrip.py`, 84 tests:
  - `lake exe dump rpc --at <date>` equals each of the 78 files in `data/rpc/versions/`.
  - The day before a version date dumps the previous version.
  - The generated files are current, and the generator is deterministic.
  - Article ids map to Lean names.
  - Every law appears in `listed`.
- `PhLaw.lean` and `Audit.lean` regenerated. `Audit.lean` now prints the axioms of `PhLaw.rpc.replay_ok`.

### Build times

Lean 4.36.0, 8 cores, 8 GB, other agents running.

| Measure | Time |
| --- | --- |
| Cold `lake build` of the whole repo (`rm -rf .lake/build`) | 47 s real, 59 s user |
| `PhLaw.Rpc` in that build (the three theorems) | 22 s |
| Slowest other `PhLaw.Rpc.*` module | 3.4 s |
| `lake env lean PhLaw/Rpc.lean` with all theorems | 19.1 s user |
| Same file without `history_ok` | 4.2 s user |
| Same file without any theorem | 0.6 s user |

So `replay_ok` and `listed_ok` cost about 3.6 s, and `history_ok` about 15 s. An earlier cold build of `PhLaw.Rpc` alone, under heavier load, took 236 s real for 46 s user.

## Deviations

- The version files in `data/rpc/versions/` are not in sorted-key order (`tools/replay.py` writes `date` before `articles`, and `id`, `heading`, `text`). `dump` sorts keys, as the contract says. The round-trip test re-serializes each version file with sorted keys and compares bytes. A second test checks that each file equals `json.dumps(data, indent=2)` of its own content, so key order is the only difference.
- `PhLaw/Rpc/Replay.lean` is hand-written inside the generated folder. `tools/gen_lean.py` only deletes stale files that start with its header, so it never touches `Replay.lean`.
- Art. 0 (Preliminary Article) is in `Book1/Title00` with the Preliminary Title.
- Headings are not part of the replay theorems. They are plain strings, and kernel string comparison costs about 4 ms each. The round-trip test checks them.

## Stubs left

- None.

## Gotchas

- Rerun `uv run python tools/gen_lean.py` after any change to edits, versions or `amendments.json`. `test_generated_lean_is_current` fails until you do.
- `dump` prints articles in import order. `PhLaw/Rpc.lean` imports the title modules in sorted order, and `group_titles` fails if a title's articles are not one contiguous run in the latest version. A new title, or an article inserted outside its title's run, needs a change to `TITLES` in `tools/gen_lean.py`.
- Positions in `Edits.lean` and `listed` index the latest version. An insert anywhere in a future law shifts every later position. Regenerate. Do not edit by hand.
- `tests/test_roundtrip.py` takes about 110 s, mostly 80 runs of `lake exe dump`.
- Background shells were killed with exit 144 during this node, as in `kernel-spike`. Run long builds and the full `pytest` in the foreground.

## Proposed learnings

- Prove a replay by stepping a `List (Option Text)` keyed by position and comparing with `Article.at` per date | 77 dates, 287 edits and 379 articles check in about 15 s | `PhLaw/Rpc/` | yes (`history_ok`)

## Verification

- `lake build`: passes, cold 47 s.
- `uv run pytest -q tests/test_roundtrip.py`: 84 passed in 109 s.
- `uv run pytest -q --ignore=tests/test_roundtrip.py`: 407 passed. The full run in one command was killed with exit 144 when the shell moved to the background. The two parts cover every test.
- `bash tools/audit.sh`: ok, 71 names use only `Classical.choice`, `Quot.sound` and `propext`.
- `uv run python tools/gen_lean.py` run twice: same bytes.
- No `sorry`, `native_decide`, custom axiom or Mathlib.

## Size

- Estimated M, actual M.
- Risk estimated medium, measured low. The full 77-version proof fit in 15 s, so the fallback to the latest version only was not needed.

## Landed

- On `main`, 2026-12-11. Review clean. After landing, `history_ok` and `listed_ok` were added to the audit next to `replay_ok`.
- An article no edit touches has one literal that is both start and expected state, so no theorem checks its text; only `tests/test_roundtrip.py` does.
- `listed_ok` proves one direction: every listed article is touched. It does not prove that every edit is listed (0 unlisted edits in the data today).
