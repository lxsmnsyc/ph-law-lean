# Log: scaffold

- Branch renamed to `chore/scaffold`, reset to `main`. Repo had only `docs/`.
- `lake build` failed on a missing `PhLaw/` folder, because the glob `PhLaw.+` needs the folder. Added `PhLaw/.gitkeep` and `PhLawTest/.gitkeep`.
- `defaultTargets = ["PhLaw", "PhLawTest"]` keeps the `dump` exe out of plain `lake build`.
- `tools/gen_root.py` leaves out `PhLaw.Dump`, the exe entry point.
- `tools/audit.sh` strips `--` comments before matching. A block comment that holds `sorry` still fails the audit.
- Checked: audit exits 0 clean, exits 1 with a scratch `sorry` file (deleted after). `gen_root.py` imported the scratch module, then was re-run to reset.
