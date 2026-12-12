# Change request: instrument-layout v1

From `instrument-pipeline`, 2026-12-12. Built locally as described below; the orchestrator decides whether the contract takes them.

## 1. `groups[].title` (optional string)

- Problem: each rpc title module starts with a comment such as `-- Book One, Title Three: Penalties.`. The contract's group has only `module`, `from` and `to`, so `gen_lean.py rpc` cannot write that line, and the byte-for-byte rule fails on all 21 title modules.
- Built: an optional `title` per group. When present, the module's second line is `-- <title>.`. rpc sets it on every group; act4103 sets it to "Act No. 4103, Sections 1 to 12".
- Proposed contract text: "`groups`: ... each `{module, from, to, title?}`; `title` is the module's header comment."

## 2. Instruments that also have `text.json`

- Problem: the contract names history articles `PhLaw.<id>.<prefix><n>`, and also says act4103's existing names keep compiling so `isl` does not change. Today `PhLaw.act4103.sec1` is a `Provision`, cited without a date in `PhLaw/Isl.lean`, `PhLaw/Statutes/Cites.lean` and `PhLaw/Findings/Fossils.lean` (which also reads `p.text`). An `Article` under the same name breaks every one of them, because `cite` on an `Article` needs `at <date>`. One name cannot be both.
- Built: when `data/<id>/text.json` exists next to `instrument.json`, `gen_lean.py` writes the history in namespace `PhLaw.<id>.history` (`PhLaw.act4103.history.sec1`) and registers it as `<id>.history` (`lake exe dump act4103.history --at 1935-08-08`). The theorems stay `PhLaw.<id>.replay_ok`, `history_ok`, `listed_ok`. Instruments without `text.json` (rpc, and nirc next) get the contract's names unchanged.
- Proposed contract text, under Items: "When the instrument also keeps a one-version `data/<id>/text.json` (act4103), its `Provision`s keep `PhLaw.<id>.<prefix><n>`; the history goes to `PhLaw.<id>.history.<prefix><n>` and registers as `<id>.history`."
- Alternative not taken: make `PhLaw.act4103.sec1` the `Article` and add `at <date>` to every undated act4103 cite (about 17 cites in three files outside this node, and `p.text` in `act4103_has_no_4180`). It changes `isl`'s theorems, which the contract's Behavior rules out.

## 3. Sources folder of rpc

- Problem: the contract puts saved pages in `data/<id>/sources/` with `SHA256SUMS`. rpc keeps its amending laws in `data/rpc/sources/laws/` (and the base page and consolidated editions beside it). Moving them would touch the extractors, `edit-format`'s `source` rule ("file stem under `data/rpc/sources/laws/`") and several tests.
- Built: `survey.py <id>` uses `data/<id>/sources/laws/` when that folder exists, otherwise `data/<id>/sources/`. act4103 uses `data/act4103/sources/` and now has a `SHA256SUMS` there.
- Proposed contract text: "`data/<id>/sources/` (or `data/<id>/sources/laws/` when that folder exists, as in rpc)".

## 4. Root module doc comments

- The rpc root module said "from the 1930 text". The year is not in `instrument.json`, so the generic text says "from the base text of <base.effective>". This is the only byte change in `PhLaw/Rpc.lean` besides the import of the moved replay model. No contract change needed; noted so the byte-for-byte claim is exact.
