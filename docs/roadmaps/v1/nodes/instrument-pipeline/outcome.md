# Outcome: instrument-pipeline

## Built

### Tools (each takes the instrument id first; no rpc path or name in their code)

- `uv run python tools/replay.py <id>`: replays `data/<id>/amendments.json` with `data/<id>/edits/**/<law>.json` on `data/<id>/versions/<base.effective>.json` and writes `data/<id>/versions/<effective>.json`, one per date. Deletes version files no date produces; keeps the base. Prints `wrote N versions, latest D`.
  - Python API: `replay.instrument(id)` (the config), `replay.replay(id)` (all versions, base first), `replay.amendments(id)`, `replay.edit_file(id, law_id)` (searches `edits/` recursively, fails on 0 or 2+ matches), `replay.law_order`, `replay.apply_edits`, `replay.replay_laws`, `replay.dumps`. The base file's `date` must equal `base.effective`.
- `uv run python tools/gen_lean.py <id> [--check]`: writes `PhLaw/<Id>/<module>.lean` per group, `PhLaw/<Id>/Edits.lean` and `PhLaw/<Id>.lean`. `<Id>` is the id with its first letter in upper case (`rpc` -> `Rpc`, `act4103` -> `Act4103`, `nirc` -> `Nirc`). `--check` exits 1 and prints `out of date: <path>` without writing. It deletes stale files under `PhLaw/<Id>/` only if they start with its header.
  - Python API: `render_all(id)`, `load_history(id)`, `stale_files(id, files)`, `lean_ident(art_id, unit)` (`("266-A", "Article")` -> `art266A`, `("24", "Section")` -> `sec24`).
- `uv run python tools/survey.py <id> <command>`: `search`, `fetch ID URL`, `fetch-list FILE`, `articles ID`, `notes FILE`, `verify`. Pages go to `data/<id>/sources/laws/` if that folder exists (rpc), else `data/<id>/sources/`, with `SHA256SUMS` beside them. `search` queries Lawphil for the config's `title` and its base law's number. `articles` and `notes` match the word of `unit` (`Art.`/`Article`, `Sec.`/`Section`).
- `uv run python tools/statutes.py history`: writes Act No. 4103's history inputs (base version, edits, `amendments.json`, `sources/SHA256SUMS`) from its saved pages. Its extractor for act4103; other commands (`fetch`, `build`, `lean`) are unchanged.

### `data/<id>/instrument.json` as built

```json
{ "id": "act4103", "title": "Indeterminate Sentence Law", "unit": "Section",
  "base": { "law": "act4103", "effective": "1933-12-05", "source": "sources/act4103.html" },
  "groups": [ { "module": "Main", "from": "1", "to": "12", "title": "Act No. 4103, Sections 1 to 12" } ] }
```

- `id`: equals the folder name and the Lean namespace `PhLaw.<id>`.
- `title`: used in the root module's doc comment and as a survey search term.
- `unit`: `"Article"` or `"Section"`. Lean prefix is its first three letters in lower case (`art`, `sec`); the edit comment in `Edits.lean` is `Art.` or `Sec.`.
- `base.law`: the law id on each article's first `version`. `base.effective`: the base version's file name and date. `base.source`: the saved base page, relative to `data/<id>/`.
- `groups`: in order, each `{module, from, to, title?}`. `from` and `to` are article numbers (inclusive; `266-A` counts as 266). `module` may contain `/` (`Book1/Title00` -> `PhLaw/Rpc/Book1/Title00.lean`, module `PhLaw.Rpc.Book1.Title00`). `title`, if present, is the module's header comment line `-- <title>.` (change request 1). Every article of the latest version must fall in one group, and each group's articles must be one contiguous run in the latest order. `Edits` is reserved.
- `data/rpc/instrument.json` holds the former `TITLES` table as 21 groups (`Book1/Title00` 0-2 ... `Book2/Title15` 366-367).

### Lean

- `PhLaw/Kernel/Replay.lean` (hand-written, moved from `PhLaw/Rpc/Replay.lean`): namespace `PhLaw`. `PhLaw.Edit` (`replace`, `insert`, `repeal`), `PhLaw.State`, `Edit.pos`, `Edit.apply`, `PhLaw.replay`, `PhLaw.Step`, `PhLaw.stateAt`, `PhLaw.checkSteps`, `PhLaw.touchesAll`. Imports `PhLaw.Kernel.Article` and `PhLaw.Kernel.Cite`. `PhLaw/Kernel.lean` does not import it: a module that needs it imports `PhLaw.Kernel.Replay`.
- Generated per instrument: `PhLaw.<id>.articles`, `steps`, `edits`, `listed`, `law.<law id>`, and `PhLaw.<id>.replay_ok`, `history_ok`, `listed_ok` (all `decide +kernel`).
- `PhLaw.act4103.replay_ok`, `history_ok`, `listed_ok` hold. History articles are `PhLaw.act4103.history.sec1` .. `sec12`, registered as instrument `act4103.history` (change request 2). `PhLaw.act4103.sec1` .. `sec12` stay the `Provision`s of `PhLaw/Statutes/Act4103.lean`, so `PhLaw/Isl.lean`, `PhLaw/Statutes/Cites.lean`, `PhLaw/Findings/Fossils.lean` and `data/findings/isl.json` are unchanged.
- `tools/audit_axioms.py` audits `PhLaw.<id>.{replay_ok,history_ok,listed_ok}` for each `data/<id>/instrument.json` whose `PhLaw/<Id>.lean` mentions `replay_ok`. `Audit.lean` now has the act4103 theorems (438 names).

### act4103 history

| Date | Law | Sections |
| --- | --- | --- |
| 1933-12-05 | Act No. 4103 (base) | 1-12 |
| 1935-08-08 | Act No. 4225 | 1, 2, 8 replaced |
| 1965-06-19 | RA 4203 | 3, 4 replaced |

Each takes effect "upon its approval" (Act No. 4103 Sec. 12, Act No. 4225 Sec. 4, RA 4203 Sec. 2); approval dates are the "Approved" lines at the end of each saved page in `data/act4103/sources/`. 3 versions, 2 laws, 5 edits. The latest version equals `data/act4103/text.json` (ids `"n"` there are `"secn"` in `text.json`).

### Tests

- `tests/test_instrument.py` (20 tests): every `instrument.json` validates; every article is in a group; `gen_lean.py <id> --check` passes for each; committed versions equal the replay; every listed change is edited; no `rpc`/`3815` in the three tools; act4103 dates; latest equals `text.json`; older versions differ only where later laws changed them; `statutes.py history` output equals the files; `lake exe dump act4103.history --at <date>` equals each version; act4103 Provisions keep their names.
- `tests/test_replay.py`, `tests/test_roundtrip.py`: pass `"rpc"` to the new APIs; `test_lean_names` adds a Section case.

### Adding a new instrument (for example `nirc`)

1. Create `data/nirc/instrument.json` (`id`, `title`, `unit`, `base`, `groups`).
2. Save the base page as `data/nirc/<base.source>` and write the base text as `data/nirc/versions/<base.effective>.json` (`{"date", "articles": [{"id", "heading", "text"}]}`, edit-format ids such as `"24"`, `"24-A"`).
3. Fetch amending laws: `uv run python tools/survey.py nirc fetch ra10963 <url>` (writes `data/nirc/sources/ra10963.html` and `SHA256SUMS`). Find candidates with `survey.py nirc search`.
4. Write `data/nirc/amendments.json` (amendment-list) and `data/nirc/edits/<law>.json` (edit-format), by hand or with an extractor of your own. Subfolders under `edits/` are allowed.
5. `uv run python tools/replay.py nirc`, then `uv run python tools/gen_lean.py nirc`, then `python3 tools/gen_root.py`.
6. `lake build`; `uv run python tools/gen_lean.py nirc --check`; `uv run pytest -q tests/test_instrument.py`; `bash tools/audit.sh` (picks up `PhLaw.nirc.replay_ok` and the others).
7. Use it: `cite x : nirc.sec24 at 2026-01-01 says "..."`, `#history nirc.sec24`, `lake exe dump nirc --at 2026-01-01`.

No code in `PhLaw/Kernel/` or `tools/` changes. Do not create `data/nirc/text.json`: its presence switches the history to `PhLaw.nirc.history.*`.

## Deviations

- Change request `contracts/instrument-layout.change-request.md`, built locally: (1) optional `groups[].title`; (2) when `data/<id>/text.json` exists, history goes to `PhLaw.<id>.history` and registers as `<id>.history`; (3) rpc's pages stay in `sources/laws/`, which `survey.py` uses when present; (4) root doc comments.
- rpc byte-for-byte: all `data/rpc/` files and all 21 title modules are identical. `PhLaw/Rpc/Edits.lean` changes in its import line (`PhLaw.Kernel.Replay`). `PhLaw/Rpc.lean` changes in its import line and in two doc comments: "from the 1930 text" is now "from the base text of 1932-01-01", because the year is not in `instrument.json`.
- Files outside the brief, minimal changes: `PhLawTest/Mutation/Core.lean` (import `PhLaw.Kernel.Replay`, `open PhLaw` instead of `open PhLaw PhLaw.rpc`, `Edit.value`/`Edit.flip` now `PhLaw.Edit.*`); `tools/gen_mutation.py` (passes `"rpc"`, new import line); `PhLawTest/Mutation/Data.lean` (regenerated, one import line differs); `tools/compare.py` (`replay.replay("rpc")`). The mutation theorems and counts are unchanged; `gen_mutation.py --check` passes.
- `survey.py search` terms were four rpc-specific strings; they are now the config's `title` and the base law's number ("Revised Penal Code", "3815" for rpc). "Penal Code" and "Thirty-Eight Hundred and Fifteen" are no longer searched. The rpc survey is finished, so nothing depends on it.
- `tests/test_statutes.py` was not changed: act4103's `text.json`, `source.json` and Provisions are unchanged.

## Stubs left

- None.

## Gotchas

- `data/<id>/text.json` next to `instrument.json` moves the history names to `PhLaw.<id>.history.*`. Only act4103 has both.
- `register_instrument` names must not mix `Provision`s and `Article`s: `lake exe dump` refuses `--at` for provisions and needs it for articles. That is why act4103's history registers as `act4103.history`.
- Positions in `Edits.lean` index the latest version; an insert shifts later positions. Rerun `replay.py <id>` and `gen_lean.py <id>` after any data change, then `tools/gen_mutation.py` for rpc.
- `gen_lean.py` fails if a group's articles are not one contiguous run in the latest order, or an article is in no group. Fix `groups` in `instrument.json`.
- `PhLaw/Kernel/Replay.lean` must import `PhLaw.Kernel.Cite`: generated `Edits.lean` imports only it and uses `text!`.
- `open PhLaw.<id>` fails in a module that does not import something in that namespace (seen in `Mutation/Core.lean` after the move).
- `tests/test_roundtrip.py` takes about 100 s. Run long builds and pytest in the foreground; this run's cold `lake build` was moved to the background by the shell after 180 s and finished there.

## Proposed learnings

- Keep per-instrument facts in `data/<id>/instrument.json` and test that the tools hold no instrument name | the rpc regeneration was the safety net for the refactor | `tools/` | yes (`test_tools_name_no_instrument`, `test_gen_lean_check_passes`)

## Verification

- Brief verify: `uv run python tools/gen_lean.py rpc --check && uv run python tools/gen_lean.py act4103 --check && uv run pytest -q tests/test_instrument.py`: passes (20 tests).
- `uv run python tools/gen_mutation.py --check`, `python3 tools/gen_root.py --check`, `tools/survey.py rpc verify` (126 pages, 83 laws, 0 failures), `tools/survey.py act4103 verify` (3 pages, 2 laws, 0 failures): pass.
- `lake build`: passes. Cold (`rm -rf .lake/build`): 3m41s real, 81 s user, 148 s sys (the `mutation` outcome measured 3m05s real, 75 s user; real time is mostly swapping on this 8 GB machine). `PhLaw.Act4103` and its two modules: under 20 s wall each in the cold build; `lake env lean PhLaw/Act4103.lean` takes 0.5 s user.
- `uv run pytest -q --ignore=tests/test_roundtrip.py`: 443 passed. `uv run pytest -q tests/test_roundtrip.py`: 84 passed in 105 s.
- `bash tools/audit.sh`: ok, 438 names use only `Classical.choice`, `Quot.sound` and `propext` (435 before; the 3 new are `PhLaw.act4103.replay_ok`, `history_ok`, `listed_ok`).
- No `sorry`, `native_decide`, custom axiom or Mathlib.

## Size

- Estimated L, actual L.
- Risk estimated medium, measured medium. The byte-for-byte check held, but the act4103 name clash needed a local naming rule and a change request.

## Landed

- On `main` as 2d8e6eb, 2026-12-12. Fresh review clean. The change request was accepted by the user and folded into `instrument-layout` v2.
