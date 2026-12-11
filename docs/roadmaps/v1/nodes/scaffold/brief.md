---
id: scaffold
title: Repo skeleton for Lean and Python
status: active
priority: must
type: chore
milestone: v1
size: S
ship: commit
risk: low
verify: lake build && uv run pytest -q
owns: [lakefile.toml, lean-toolchain, PhLaw.lean, tools/gen_root.py, PhLawTest.lean, pyproject.toml, tests/conftest.py, tests/test_edit_format.py, tests/test_findings.py, tools/audit.sh, .gitignore, LICENSE, NOTICE, CLAUDE.md]
provides: [edit-format, finding-format]
depends_on: []
---

# Repo skeleton for Lean and Python

## Goal

Create the empty Lake package `PhLaw` and the `uv` Python project, so later nodes only add files. Add `tools/audit.sh`, which fails on `sorry`, `native_decide` or custom axioms.

## Acceptance

- [ ] `lakefile.toml`: library `PhLaw` with `globs = ["PhLaw.+"]`, library `PhLawTest` with `globs = ["PhLawTest.+"]`, exe `dump` with root `PhLaw.Dump`. `lake build` builds every module under `PhLaw/`.
- [ ] `tools/gen_root.py` rewrites `PhLaw.lean` to import every module under `PhLaw/` in sorted order. Every node that adds a module runs it.
- [ ] `tests/test_edit_format.py` and `tests/test_findings.py` check the `edit-format` and `finding-format` contracts, and pass on empty data folders.
- [ ] `tools/audit.sh` runs `uv run python tools/audit_axioms.py` when that file exists. `audit` writes it.

- [ ] `lake build` passes on an empty library, with the latest stable Lean pinned in `lean-toolchain`.
- [ ] `uv run pytest -q` passes with zero tests.
- [ ] `bash tools/audit.sh` exits 0 now, and exits 1 on a scratch file with `sorry`.
- [ ] `LICENSE` is MIT. `NOTICE` says statute text is a government work (RA 8293, Sec. 176) and credits chiLEAN and leanvidhan as prior art, with no code taken from them.

## Sizing

S: config files only.

## Notes for the worker

- The orchestrator installs `elan` and `uv` before this node starts.
- No Mathlib. The repo `CLAUDE.md` holds the trust rules and build commands, under 30 lines.
