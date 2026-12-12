# ph-law-lean

Philippine law as Lean 4 programs. The Revised Penal Code comes first. The roadmap is in `docs/roadmaps/v1/`.

## Layout

- `PhLaw/`: Lean modules. `PhLaw/Kernel/` is instrument-neutral. Each instrument has an id (`rpc`, `const`, `ra9346`, `ra9344`, `act4103`, `nirc`) that is both its `data/<id>/` folder and its Lean namespace.
- `PhLawTest/`: Lean tests.
- `data/`: JSON text, edits and findings. Generated files are committed.
- `tools/`: Python scripts, run with `uv run`.

## Build and check

- `lake build`: builds `PhLaw` and `PhLawTest`. The `dump` exe is not a default target.
- `uv run pytest -q`: contract tests for `data/`.
- `bash tools/audit.sh`: fails on `sorry`, `native_decide` or `axiom`.
- `python3 tools/gen_root.py`: rewrites `PhLaw.lean`. Run it after you add or remove a module. After a merge conflict in `PhLaw.lean`, run it again instead of merging by hand.

## Trust rules

- No `sorry`, no `native_decide`, no custom axioms, no Mathlib.
- A finding marked Lean is a theorem or a `cite`. A finding marked Read quotes text that a `cite` checks.
- Write all code from scratch. chiLEAN and leanvidhan are references only.
- English text only. Do not claim the English text of the 1930 code controls.
