# Outcome: scaffold

## Built

- `lean-toolchain`: `leanprover/lean4:v4.36.0`. No Mathlib, so `lake-manifest.json` has no packages.
- `lakefile.toml`, package `ph-law-lean`, `defaultTargets = ["PhLaw", "PhLawTest"]`:
  - `lean_lib PhLaw`, `globs = ["PhLaw.+"]`. Builds every module under `PhLaw/`.
  - `lean_lib PhLawTest`, `globs = ["PhLawTest.+"]`.
  - `lean_exe dump`, `root = "PhLaw.Dump"`. Not a default target. Build it with `lake build dump` once `PhLaw/Dump.lean` exists.
- `PhLaw.lean`: generated root. `PhLawTest.lean`: hand-written root, one comment.
- `PhLaw/.gitkeep`, `PhLawTest/.gitkeep`: the globs fail if the folders are missing. A node may delete a `.gitkeep` once it adds a module.
- `tools/gen_root.py`: run `python3 tools/gen_root.py` from any folder. It rewrites `PhLaw.lean` as one `import` per `.lean` file under `PhLaw/`, sorted by module name, and skips `PhLaw.Dump`, because that file is the `dump` exe entry point and importing it into the library root would pull an executable module into `PhLaw`. `--check` exits 1 when the file is stale and writes nothing. Run it after adding or removing a module. Resolve a merge conflict in `PhLaw.lean` by running it again.
- `tools/audit.sh`: from the repo root, scans every `.lean` file under `PhLaw/` and `PhLawTest/`, plus `PhLaw.lean`, `PhLawTest.lean` and `Audit.lean`, for the whole words `sorry`, `native_decide` and `axiom`. It strips nothing, so a hit in a comment or string fails by design. Then runs `uv run python tools/audit_axioms.py` when that file exists. Exits 1 on any hit or when that script fails, else 0. The `audit` node writes the script.
- `pyproject.toml` (uv, Python >= 3.11, dev group `pytest`), `uv.lock`, `tests/conftest.py` (`ROOT`, `DATA`, `load_json`, `files_in`).
- `tests/test_edit_format.py`: checks every file under `data/rpc/versions/` and `data/rpc/edits/{pre,post}/` against `edit-format` v1. It covers the version date and file name, article id shape, unique ids, NFC text, no `\r`, ops and their keys, `law` equal to the file name, and corrections.
- `tests/test_findings.py`: checks `data/findings/*.json` against `finding-format` v1. It covers the schema, categories, proofs, Lean name shape, unique ids across files, and that `file` exists.
- `LICENSE` (MIT), `NOTICE` (RA 8293 Sec. 176, credits chiLEAN and leanvidhan, no code taken), `CLAUDE.md` (under 30 lines), `.gitignore`.

## Deviations

- Added `PhLaw/.gitkeep` and `PhLawTest/.gitkeep`. They are outside the owned paths, but `lake build` fails without the folders.
- Committed `lake-manifest.json` and `uv.lock`, which the build produced.
- The tests do not check that a correction's `from` occurs once in the source page. The source page is not in the repo, so `replay` owns that rule.

## Stubs left

- None. `PhLaw.lean` has no imports until modules exist.

## Gotchas

- With no data, pytest reports `2 passed, 3 skipped`. The skips are the parametrized tests with no files.
- The audit rejects `sorry`, `native_decide` and `axiom` in comments and strings too. Avoid those words in Lean files, including prose.
- `names` in a finding is required and non-empty for both `lean` and `read` findings, since every quote is a `cite`.
- Article ids must match `^\d+(-([A-Z]|[a-z]+))*$`, for example `266-A` and `171-bis`.
- `uv run pytest` used CPython 3.15 here. `requires-python` is `>=3.11`.

## Proposed learnings

- Run `python3 tools/gen_root.py` after any change to the module list | `PhLaw.lean` is generated and stale imports hide modules | `PhLaw/` | yes (`gen_root.py --check`)

## Verification

- `lake build`: passes (2 jobs).
- `uv run pytest -q`: 2 passed, 3 skipped.
- `bash tools/audit.sh`: exit 0, prints `audit: ok`. With a scratch `PhLaw/Scratch.lean` holding `sorry`, or `"--" ++ sorry`: exit 1. The scratch file is deleted.

## Size

- Estimated S, actual S.
- Risk estimated low, measured low.

## Landed

- Commit `bf6018e` on `main`, 2026-12-11.
