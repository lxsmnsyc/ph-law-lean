---
id: corpus-base
title: Parse the 1930 text
status: active
priority: must
type: feature
milestone: v1
size: M
risk: medium
verify: uv run pytest -q tests/test_base.py
owns: [tools/fetch_base.py, tools/parse_base.py, data/rpc/sources/act3815.html, data/rpc/versions/1932-01-01.json, data/rpc/corrections.json, tests/test_base.py]
depends_on:
  - on: scaffold
    kind: contract
    via: edit-format
---

# Parse the 1930 text

## Goal

Fetch the 1930 text of Act No. 3815 from Lawphil, record its SHA-256, and write `data/rpc/versions/1932-01-01.json` as the `edit-format` contract describes.

## Acceptance

- [ ] All 367 articles of the 1930 text (plus the Preliminary Article) are present, in order.
- [ ] OCR splits in the source (for example "inj uries" in Art. 263) are fixed only through `data/rpc/corrections.json`, one entry per fix with the article, the source string and the fixed string. `tests/test_base.py` checks that each source string occurs once.
- [ ] Re-running the parser gives the same bytes.

## Sizing

M: one parser, HTML structure unknown.

## Notes for the worker

- Do not fix wording or old spellings that are in the enacted text. Fix only digitization errors. When unsure, leave the text and note it in `outcome.md`.
