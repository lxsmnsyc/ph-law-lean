---
milestones: [v1, constitution, tax, labor, civil, integrity, special-penal, local-gov, mercantile, remedial, administrative, election, agrarian, ip, customs, finance, social, privacy]
run: parallel
review: auto
merge:
  mode: auto
  max_risk: medium
  commits: auto
land:
  mode: direct
---

# Philippine law in Lean 4: Revised Penal Code first

## Outcome

The Revised Penal Code (Act No. 3815, 1930) is a Lean 4 program. Lean's kernel replays every amending law from the 1930 text to today's text. The penalty system (scale, periods, degrees, circumstances, three-fold rule) and the Indeterminate Sentence Law are computable Lean functions with proved properties. The 1987 Constitution and three outside laws that change how the code applies without changing its text (RA 9346, RA 9344, Act No. 4103) are encoded, and the repo proves where the code's wording conflicts with them. The README lists every finding.

## Repo layout

The repo holds several legal instruments and will grow (for example the National Internal Revenue Code). Each instrument has a short id that is both its data folder and its Lean namespace:

- `rpc`: Act No. 3815, with history in `data/rpc/versions/` and `data/rpc/edits/`.
- `const`: the 1987 Constitution, one version in `data/const/text.json`.
- `ra9346`, `ra9344`, `act4103`: one version each in `data/<id>/text.json`.
- Findings for every instrument go in `data/findings/*.json`.

Adding an instrument adds a folder, a generator run and a Lean namespace. It changes no code in `PhLaw/Kernel/`.

## Acceptance

- `lake build` passes. `bash tools/audit.sh` finds no `sorry`, no `native_decide`, no custom axioms.
- A Lean theorem states that replaying every edit from the 1930 text gives today's text.
- `uv run pytest -q` passes, including: today's text read back from Lean equals `data/rpc/versions/<latest>.json` byte for byte, and every amending law in `data/rpc/amendments.json` has its edits applied.
- Every quote in `data/findings/*.json` is a `cite` that compiles.
- `README.md` lists every finding with its kind (Lean or Read).

## Priorities

- must: needed for milestone `v1`: text and full history in Lean, `cite`, the penalty model, the three outside laws, the fossil findings, the reading findings, the audit, the README.
- should: history findings (articles changed most, repeal and restore cycles), mutation tests.
- could: a `bill` language for proposed amendments.
- later: the Constitution's own findings (milestone `constitution`: martial law, Art. XVII vote counts, spent transitory provisions, reading), and other areas of law, one milestone each: `tax` (NIRC), `labor`, `civil` (Civil Code, Family Code), `mercantile`, `special-penal`, `local-gov`, `remedial` (Rules of Court). All of them wait on `instrument-pipeline`.

## Constraints

- All code is written from scratch. maria-rcks/chiLEAN and Kuberwastaken/leanvidhan are read as references only. The README credits both as prior art.
- No Mathlib. No `sorry`, `native_decide` or custom axioms.
- `PhLaw.lean` (by `tools/gen_root.py`) and `Audit.lean` (by `tools/audit_axioms.py`) are generated and edited by several nodes. Any node may commit them regenerated. It is not split: a merge conflict there is resolved by running `tools/gen_root.py` again.
- Python tools run with `uv`. Generated Lean and JSON files are committed.
- English text only. The 1930 code was also enacted in Spanish. The README says so and does not claim the English text controls.
- The repo is public at https://github.com/lxsmnsyc/ph-law-lean (since 2026-12-12). It has no CI workflows, so checks run locally. Nodes land as commits on `main`. A node that `plan.py` would send to the maintainer as a pull request stays on its branch, and the user reviews it there.
- License: MIT for code. Statute text is a government work with no copyright (RA 8293, Sec. 176).

## Non-goals

- Case law. Findings describe the wording only.
- Special penal laws other than RA 9346, RA 9344 (as amended by RA 10630) and Act No. 4103.
- The Constitution's own findings in milestone `v1`. `v1` uses its text only where it meets the RPC.
- Amendment history for the Constitution. It has never been amended.
- Legal advice or an official edition.

## Verification

- Fast check: `lake build && uv run pytest -q`
- Full check: `lake build && uv run pytest -q && bash tools/audit.sh`

## Numbered resources

- None. Article ids and law ids come from the `amendment-list` and `edit-format` contracts.

## Sources

- 1930 text: https://lawphil.net/statutes/acts/act1930/act_3815_1930.html (200, original text, has OCR splits such as "inj uries").
- Amending laws: Lawphil statute pages, for example https://lawphil.net/statutes/repacts/ra2017/ra_10951_2017.html.
- 1987 Constitution: https://lawphil.net/consti/cons1987.html (200). The Official Gazette copy is preferred when it can be fetched.
- Official Gazette pages return 403 to `curl`. The browser may be needed.
- Reference project: https://github.com/maria-rcks/chiLEAN.
- lexifina/philippines-law (https://github.com/lexifina/philippines-law): every law as made, one file per provision, from the Supreme Court E-Library and the Official Gazette, with dates in `data/laws.csv`. Public-domain text, CC0 tools. Use it as a copy and a date source, pinned to a commit and saved with its SHA-256. It applies no amendments, so it never replaces a replay.

## Open questions

- No official consolidated text exists. `replay` compares the rebuilt text with an unofficial consolidated edition and lists every difference. Which differences to accept is decided per case in `replay`'s outcome and shown to the user at the `replay` gate.

## Gates

- `amendments-survey`: the user sees the list of amending laws before texts are extracted.
- `lean-text-api` is a public contract and needs approval before `kernel` builds it.
- `replay`: the user sees the differences from the unofficial consolidated edition.
- `readme`: the user reads the findings before the milestone closes.
