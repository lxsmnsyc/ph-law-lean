# Log: readme

- No `README.md` existed on `main`. Wrote it from scratch with marker blocks `<!-- readme:NAME -->` ... `<!-- /readme:NAME -->`.
- `tests/conftest.py` has an autouse session fixture that runs `lake build`. `tests/test_readme.py` overrides it with a no-op, since it reads only JSON and Markdown. `tests/test_findings.py` still gets the conftest fixture, so it was run with `--noconftest` to avoid a Lean build on an 8 GB machine.
- Statements are copied verbatim from `data/findings/*.json`. The hand prose names only what the outcomes and the data show.
- Tamper test: changed one count in the summary table. `tests/test_readme.py` failed. `uv run python tools/readme.py` restored it.
- `check_prose.py README.md` reports one error at the `art58-or-for-of` entry: `additional` inside the quoted Art. 58 text (`the additional penalty or absolute perpetual disqualification`). The word is the statute's. It is in finding data this node does not own. The hand prose alone (blocks stripped) passes with no errors and no warnings.
- Changed my own fossil intro from `in today's text` to `in the text on the stated date`, since `fossil-death-text-survives-constitution` is about the 1987 to 1993 text.
