---
name: edit-format
version: 2.2
status: frozen
audience: internal
defined_by: scaffold
---

# Contract: edit-format

## Purpose

How one amending law's changes to the text are stored. Written by `corpus-base`, `edits-pre1986` (into `data/rpc/edits/pre/`) and `edits-post1986` (into `data/rpc/edits/post/`). Read by `replay` and `gen-lean`.

## Interface

`data/rpc/versions/1932-01-01.json` (the 1930 text in force on its effectivity date) and every later version:

```json
{ "date": "1932-01-01", "articles": [ { "id": "266", "heading": "Slight physical injuries and maltreatment.", "text": "..." } ] }
```

`data/rpc/edits/{pre,post}/<law id>.json`:

```json
{ "law": "ra8353", "edits": [
  { "op": "replace", "article": "266", "heading": "<optional, when the law changes it>", "text": "<full new text>" },
  { "op": "insert", "article": "266-A", "after": "266", "heading": "...", "text": "..." },
  { "op": "repeal", "article": "335" }
],
  "corrections": [ { "article": "266-A", "from": "inj uries", "to": "injuries" } ] }
```

## Behavior

- Article ids are the article number as a string, with suffixes as printed: `"266-A"`, `"171-bis"` normalized to lower case `bis`.
- `replace` carries the whole new article text, because amending laws say "is hereby amended to read as follows".
- `replace` on an article whose text is `null` restores it. `insert` is only for ids that never existed.
- `corrections` lists OCR fixes made to the law's text, so `replay` can trace them. Each `from` occurs once in the source page.
- `repeal` keeps the article in the list with `text: null` in later versions, so its history stays.
- An amending law that changes only words inside an article (rare) is stored as `replace` with the whole resulting text. `log.md` records the words changed.
- Text is UTF-8, NFC, paragraphs joined by `\n`.
- A table inside an article is one line per row, cells joined by ` | `. The header row comes first.
- The Preliminary Article has id `"0"`. No other article uses `0`.
- A correction may carry `"field": "heading"` when it fixes the heading. The default is `text`. A corrections file may carry a top-level `source` naming the page it corrects. A single correction may carry its own `source`: the saved page, by file stem under `data/rpc/sources/laws/`, that the corrected word comes from, when that is not the page being corrected.

- An edit may carry `"partial": true` when the law prints only part of the section. Its text keeps the printed words. Each elision is one line that holds `x x x` with the label and punctuation the law prints around it, as printed: `x x x`, `(A) x x x.`, `(c) x x x; and`. No line holds only punctuation. A `partial` edit is allowed only under `data/<id>/printed/` (contract `instrument-layout` v3), never in the edits that `replay` reads.
- An edit may carry `"note"`: a short English note on what the law does that the text cannot show, such as a repeal of one paragraph with no quoted text.

## Contract tests

`tests/test_edit_format.py` (written by `scaffold`) validates every file in `data/rpc/edits/` and `data/rpc/versions/`.

## Changes

- v1: initial.
- v2: table rows, id `0` for the Preliminary Article, `field` and `source` in corrections. Found while parsing the 1930 text.
- v2.1: per-correction `source`, the page a fix comes from. Added for RA 10951 gaps filled from the E-Library copy.
- v2.2: optional `partial` and `note` on an edit, for as-printed NIRC fragments under `printed/`.
