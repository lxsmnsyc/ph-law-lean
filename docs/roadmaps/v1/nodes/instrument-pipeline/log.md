# Log: instrument-pipeline

## 2026-12-12

- Branch `refactor/instrument-pipeline`, reset to `main` at fa7a5fc.
- Verify command fails before the work: `tools/gen_lean.py` takes no instrument id and `tests/test_instrument.py` does not exist. Not already fulfilled.
- Effective dates, read from the saved pages in `data/act4103/sources/` (the last paragraphs of each page):
  - Act No. 4103: Sec. 12 "This Act shall take effect upon its approval." "Approved, December 5, 1933." Effective 1933-12-05.
  - Act No. 4225: Sec. 4 "This Act shall take effect upon its approval." "Approved, August 8, 1935." Effective 1935-08-08. Amends Secs. 1, 2 and 8.
  - RA 4203: Sec. 2 "This Act shall take effect upon its approval." "Approved: June 19, 1965." Effective 1965-06-19. Amends Secs. 3 and 4.
- Name clash found. The contract names history articles `PhLaw.<id>.<prefix><n>`, so `PhLaw.act4103.sec1` would be an `Article`. But `PhLaw/Isl.lean`, `PhLaw/Statutes/Cites.lean` and `PhLaw/Findings/Fossils.lean` cite `act4103.sec1` without `at <date>` and read `p.text`, which only a `Provision` allows. `cite` on an `Article` needs a date. One name cannot be both. Decision: keep the `Provision` names (the brief says keep Lean names stable). When `data/<id>/text.json` also exists, `gen_lean.py` puts the history in `PhLaw.<id>.history` and registers it as `<id>.history`. For every other instrument (rpc, nirc) the names are as the contract says. Change request written.
- The root module's two doc comments said "the 1930 text". The year is not in `instrument.json` and the contract allows no new field, so the generic comment says "the base text of <date>". This is the only byte change in `PhLaw/Rpc.lean` besides the import line.
- First build after the move failed: `PhLaw/Kernel/Replay.lean` imported only `Kernel.Article`, and `Edits.lean` uses `text!` from `Kernel.Cite`. It now imports `Kernel.Cite` too (the old file imported all of `PhLaw.Kernel`). `PhLaw/Kernel.lean` is unchanged: modules that need the replay model import `PhLaw.Kernel.Replay`.
- Mutation fixes: `PhLawTest/Mutation/Core.lean` imports `PhLaw.Kernel.Replay`, opens `PhLaw` only (namespace `PhLaw.rpc` is no longer in its imports), and defines `Edit.value` and `Edit.flip` as `PhLaw.Edit.*`. `tools/gen_mutation.py` passes `"rpc"` and writes the new import. `Data.lean` changes in that one import line.
- `tools/compare.py` calls `replay.replay("rpc")` (one line).
- rpc commit 1b9b72d: `lake build`, pytest 423 + roundtrip 84, `audit.sh` (435 names) pass. `git status` after `replay.py rpc` and `gen_lean.py rpc`: data byte-identical; title modules byte-identical; `Edits.lean` differs in the import line; `Rpc.lean` in the import line and two doc comments.
- act4103: `tools/statutes.py history` writes the base version, `edits/act4225.json`, `edits/ra4203.json`, `amendments.json` and `sources/SHA256SUMS` from the saved pages, reusing `parse_sections` and `parse_amending`. Section ids in the history are `"1"`..`"12"` (edit-format ids); the Lean names are `sec1`..`sec12`. Latest version (1965-06-19) equals `text.json` with ids mapped `n -> secn`, so `text.json` and the Provisions stay as they are.
- Survey search terms are now the instrument's `title` and its base law's number. The rpc list also had "Penal Code" and "Thirty-Eight Hundred and Fifteen"; these are lost. The survey is done, so nothing reruns it.
- Groups carry a `title` (the module's header comment, for example "Book One, Title One: ..."). Without it the rpc title modules cannot regenerate byte for byte. Recorded in the change request.
