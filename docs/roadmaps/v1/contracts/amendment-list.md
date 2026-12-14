---
name: amendment-list
version: 4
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
- `changes[].article` uses the article id from the `edit-format` contract, in the numbering of the instrument's base text (`data/<id>/instrument.json`). A law that prints other numbers, because the instrument was renumbered, is mapped to that numbering by article heading, and `evidence` says so. A renumbering with no change of words is not an entry. (v4, from labor-survey: the Labor Code uses its pre-2015 Lawphil consolidated numbering.)
- A law that only changes how the code applies, without changing its text, is not listed here.
- Express repeal: a repealing clause that names an article as its own item (for example "Article 197 of Act No. 3815") is a `repeal`, even when a catch-all about inconsistent laws follows.
- Implied repeal: a clause that repeals named articles only "insofar as inconsistent" (for example PD 1602 Sec. 3 on Arts. 195 to 199) is not listed. It becomes a finding instead.
- Restore: only when a law expressly restores or revives an article's earlier text (for example EO 187, EO 191). Repealing an amending law or a repealing law does not by itself bring back the earlier text (Administrative Code of 1987, Book I, Sec. 14). The user decided this on 2026-12-11. Such a repeal with no express revival is not listed. It becomes a finding when the text still in force comes from a repealed law.
- Headings of Books, Titles and Chapters are not modeled. A law that changes only those (Act No. 4116) is not listed.
- `effective` comes from the law's own effectivity clause and its publication date. For a law effective after publication, find the publication date (Official Gazette, Supreme Court decisions, the law's own record) for every law approved after 1986-01-01 and every article amended twice within one year. When it cannot be found, use `approved` and say so in `evidence`.

## Changes

- v1: initial.
- v3: restore only on express revival (user decision 2026-12-11).
- v2: changes as objects, rules for express and implied repeal, restore, headings, and publication dates. From the survey review.
