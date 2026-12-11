# Outcome: readme

## Built

- `README.md`: sections Findings (summary table, then Fossils, Contradictions, Penalty model results, History, References, Typos), How it works, How to run it, Limits, Sources, Prior art and license.
- `tools/readme.py`: rewrites only the text between `<!-- readme:NAME -->` and `<!-- /readme:NAME -->`. Blocks: `summary` (category by kind counts), `findings-<category>` (one list entry per finding: id, kind, link to its Lean file, statement verbatim), `rpc-history` (counts of amending laws, versions, articles and corrections). `--check` exits 1 when `README.md` is stale.
- `tests/test_readme.py`: fails when `README.md` differs from the script output, and when a finding id is not listed exactly once.

## Numbers at commit

- 85 findings in 7 files. Lean 47, Read 38.
- By category: fossil 11 (11 Lean), contradiction 5 (2 Lean, 3 Read), model 17 (16 Lean, 1 Read), history 8 (7 Lean, 1 Read), reference 11 (8 Lean, 3 Read), typo 33 (3 Lean, 30 Read).
- RPC data: 83 amending laws, 78 dated versions (1932-01-01 to 2022-08-23), 379 articles in the latest version (15 with no text), 39 corrections to the 1930 source.

## Behavior for later nodes

- A new file in `data/findings/` is read on the next run. A finding in a known category needs no README edit.
- A new category needs a hand-written heading and an empty `<!-- readme:findings-<category> -->` block in `README.md`. Without it the script exits with "README.md has no block for: ...". This keeps the prose around each category written by hand.
- After any findings change, run `uv run python tools/readme.py` and commit `README.md`, or `tests/test_readme.py` fails.

## Limits section (brief acceptance)

- No lawyer reviewed the readings. Case law is not modeled. English text only, Spanish not used, no claim the English controls. History rebuilt from amending laws, not official. Also: model reading choices, and three outside laws only.

## Not done

- `check_prose.py README.md` reports 1 error, a false positive: `additional` inside the quoted Art. 58 text in finding `art58-or-for-of`. Fixing it would change statute words in data this node does not own. The hand prose alone passes with 0 errors and 0 warnings.
- The full `uv run pytest -q` and `lake build` were not run (machine limit). This node changes no Lean and no finding data.

## Uncertain

- The link for each finding goes to the file, not to a line. Line anchors would make the README stale on every Lean edit.

## Verification

- `uv run python tools/readme.py --check`: exit 0.
- `uv run pytest -q --noconftest tests/test_readme.py tests/test_findings.py`: 11 passed.
- Tamper test: one changed count fails `tests/test_readme.py`.

## Size

- Estimated M, actual M. Risk estimated low, measured low.

## Gate decision (2026-12-12)

The maintainer accepted one `check_prose.py README.md` error as a false positive: "additional" is the statute's own word, quoted from Art. 58 in finding `art58-or-for-of`. The four warnings also come from quoted statements.
