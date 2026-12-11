---
name: amendment-list
version: 1
status: draft
audience: internal
defined_by: amendments-survey
---

# Contract: amendment-list

## Purpose

The complete list of laws that changed the text of Act No. 3815. Read by `edits-pre1986`, `edits-post1986` and `replay`.

## Interface

`data/rpc/amendments.json`:

```json
{ "laws": [
  { "id": "ra7659", "title": "...", "kind": "RA", "number": "7659",
    "approved": "1993-12-13", "effective": "1993-12-31",
    "changes": [ { "article": "114", "action": "amend" }, { "article": "266-A", "action": "insert" } ],
    "source": "<url>", "sha256": "<hex of fetched page>",
    "evidence": "<where the list entry was found>" }
] }
```

## Behavior

- `action` is one of `amend`, `insert`, `repeal`, `restore`.
- `id` is lower case kind plus number: `act`, `ca`, `ra`, `pd`, `bp`, `eo`.
- Laws are sorted by `effective`. When two laws take effect the same day, by `approved`, then by number.
- `changes[].article` uses the article id from the `edit-format` contract.
- A law that only changes how the code applies, without changing its text, is not listed here.
- `effective` comes from the law's own effectivity clause. When it cannot be determined, use `approved` and say so in `evidence`.

## Changes

- v1: initial.
