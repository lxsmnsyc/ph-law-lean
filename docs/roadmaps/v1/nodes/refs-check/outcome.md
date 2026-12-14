# refs-check outcome

## Built

- `PhLaw/Kernel/Ref.lean`: `Ref` (key of the source unit, key of the target), `Ref.ok live r` (some live key starts with the target key), `liveAt` and `liveProv` (the keys of units that have text), `merge` and `okMerge` (one pass over live keys and references sorted by target, with `okAll_of_okMerge`), `okAll_append`, `anyStarts_iff`.
- `tools/gen_refs.py`: the reader and the generator. It writes `data/refs/<id>.json` (every reference, its quotes, whether it resolves, the finding that covers it, other-law mentions, counts of what is out of scope), `PhLaw/Refs/<Id>.lean` (8 modules), `PhLaw/Refs/Cross.lean` and `PhLaw/Refs.lean`.
- Each module has `live` (a list of keys), `live_ok` (equal to what the kernel computes from the real articles or provisions), `resolved0..` (lists of 100 references, each proved by `decide +kernel`), `resolved_ok` and `resolved_real` (the same on the real units), `failing` (each with its finding id), one `fail_<source>_<target>` theorem per failing reference, and `count`.
- `PhLaw/Findings/RefsCheck.lean` and `data/findings/refs-check.json`: 2 new findings.
- `tools/audit_axioms.py` audits every theorem in `PhLaw/Refs/` and `PhLaw/Kernel/Ref.lean`. `Audit.lean`, `PhLaw.lean`, `README.md` and `FINDINGS.md` regenerated.
- `tests/test_refs_check.py`: 43 tests.

## Reader rules

- Reads today's text only: the latest version of rpc, nirc, civil, family, act4103; the one text of const, ra9346, ra9344.
- A reference is a number after "Article", "Art.", "Section" or "Sec." (any case). A list is read: ", ", ", and ", " and ", " or ", " and/or ", " to ". A range "N to M" gives its two ends. After a number it skips a paragraph label `(a)`, ", paragraph N" and ", No. N". A suffix is read with or without a dash (`125-A`).
- The law after the list decides the target. "of this Code", "of this Act", "of this Title" or no law: the unit's own instrument. "of the Civil Code", "of the Revised Penal Code", "of the Family Code", "of the NIRC" or National Internal Revenue Code, "of the Constitution", "of the Indeterminate Sentence Law", "of Republic Act No. 386, 8424, 9344, 9346", "of Act No. 3815, 4103", "of Executive Order No. 209": that instrument. Any other law ("of Republic Act No. 7942", "Act 666, sections 6 and 18") is an other-law mention.
- "Section N, Article X of the Constitution" and "Article X of the Constitution" (Roman) give a Constitution target `art<N>.sec<M>` or `art<N>`. An Article target resolves when any Section of it has text.
- The Constitution's own references come from `data/const/references.json` (`tools/const_refs.py`), not read again. The test checks that the reader's own Roman reads are among them.
- In a code of Articles (rpc, civil, family) a "Section N" of its own is a division and is not read. In a code of Sections an own "Article N" likewise. Across instruments the keyword does not matter: RA 9344 says "Section 202 of the Revised Penal Code" and the reader takes it as Art. 202.
- A reference resolves when some unit with text today has the target as the start of its key (keys: `PhLaw/Kernel/Numbering.lean`). For the Constitution, only the Articles (not the Preamble or the Ordinance) are live, so an Ordinance key cannot match an Article by accident.
- The same source and target are one reference, with the number of mentions and the quotes kept in the JSON.

## Counts

Mentions are numbers the reader took. References are distinct pairs of source unit and target unit.

| instrument | mentions | references | resolved | fail (linked finding) | to another instrument | other-law mentions | out of scope: relative | out of scope: words | out of scope: division |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rpc | 85 | 78 | 74 | 4 | 0 | 10 | 99 | 2 | 0 |
| nirc | 355 | 266 | 266 | 0 | 1 | 17 | 189 | 0 | 0 |
| civil | 308 | 297 | 278 | 19 | 0 | 0 | 150 | 0 | 1 |
| family | 76 | 70 | 69 | 1 | 2 | 1 | 33 | 0 | 0 |
| act4103 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| const | 25 | 25 | 25 | 0 | 0 | 0 | 9 | 0 | 0 |
| ra9344 | 22 | 22 | 21 | 1 | 2 | 4 | 4 | 0 | 0 |
| ra9346 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| total | 872 | 759 | 734 | 25 | 6 | 32 | 484 | 7 | 1 |

"To another instrument" is part of the references column: family to civil 2, nirc to rpc 1, ra9344 to rpc 2, ra9346 to const 1. Those are proved in `PhLaw/Refs/Cross.lean`. The 25 that fail:

- civil, 19: Arts. 305, 308, 368, 887, 1287, 1489, 1490, 1811, 2206, 2261, 2262, 2264 and 2266 name Book I articles the Family Code repealed. Finding `civil-refs-dead-references`.
- family, 1: Art. 249 names Art. 235. Finding `family-art249-repealed-ref`.
- rpc, 4: Arts. 12, 13, 24 and 68 name Art. 80, repealed from 1977-08-15. Arts. 13 and 68: `contradiction-arts13-68-101-vs-ra9344-sec6`. Arts. 12 and 24: new `refs-check-art80-named-by-12-24`.
- ra9344, 1: Sec. 58 names "Section 202" of the code, which RA 11862 repealed from 2022-07-15. New `refs-check-ra9344-names-art202`.

Out of scope, counted and not proved: 484 relative phrases ("the preceding article", "this section", "any article"; a loose count, it includes uses that name no unit), 7 numbers in words (act4103 has 5: "section five hereof", "section two hundred and fifty-nine of ..."; rpc 2), 1 division (Civil Art. 2047, "Section 4, Chapter 3, Title I of this Book"). Mentions of Titles, Chapters and Books are not read at all.

Other-law mentions (32, listed in `data/refs/<id>.json` under `other_law`): NIRC 17 (Republic Acts 337, 7171, 7942, 8240, 6388, 7160, 10863, 10963, 11032, 11641, Act 2613, PD 612 and 898, EO 79), rpc 10 (the Acts and General Orders repealed by Art. 367), family 1 (PD 603), ra9344 4 (the UN Convention, the Family Courts Act, PD 968, "the same Rule").

## Findings

New, in `data/findings/refs-check.json` (reference, Lean):

- `refs-check-art80-named-by-12-24`: Arts. 12 and 24 name Art. 80, which has no text (PD 1179, 1977). Cites for the words, a theorem for the history, `fail_12_80`, `fail_24_80`.
- `refs-check-ra9344-names-art202`: RA 9344 Sec. 58 names "Section 202" of the code, Art. 202, which has no text since RA 11862. A cite, a theorem for the history, `ra9344_rpc_fail_sec58_202`.

## Build cost

`/usr/bin/time -l lake env lean <file> -o /dev/null`, dependencies built, loaded machine.

| module | peak RSS | user CPU |
|---|---:|---:|
| `Kernel/Ref` | 0.40 GB | 0.2 s |
| `Refs/Act4103` | 0.62 GB | 0.2 s |
| `Refs/Civil` | 0.88 GB | 4.0 s |
| `Refs/Const` | 0.65 GB | 0.5 s |
| `Refs/Family` | 0.65 GB | 0.5 s |
| `Refs/Nirc` | 0.68 GB | 0.7 s |
| `Refs/Ra9344` | 0.63 GB | 0.3 s |
| `Refs/Ra9346` | 0.62 GB | 0.2 s |
| `Refs/Rpc` | 0.66 GB | 0.6 s |
| `Refs/Cross` | 0.67 GB | 0.4 s |
| `Findings/RefsCheck` | 0.63 GB | 0.2 s |

About 8 s of CPU in all. Most of each module's RSS is the import of the instrument module.

## Gotchas and limits

- The theorems prove that each listed reference resolves. They do not prove that the list holds every reference in the text. That is the reader's job, and `tests/test_refs_check.py` checks the Lean lists against its output and that every number after "Article" or "Section" lies inside a list it took. A cite for each mention would cost one theorem per reference, with no gain a test does not give.
- Resolution is at the unit, not the paragraph. "Section 6(E)" resolves to Sec. 6. Wrong paragraph labels are in `nirc-refs-dangling-labels` and the findings next to it.
- Ranges give two ends, not the units between them. A reference to a Chapter, Title or Book is not read.
- `merge` needs the list sorted by target and the live keys sorted. The numbering proofs give sorted live keys. The generator checks the chunk before it writes it.
- The kernel cost is in walking the live list, not in comparing keys. A scan per reference, with `List.isPrefixOf` or a hand-written prefix check, cost 22 to 30 s on the Civil Code. A witness index per reference walked the list: 9.5 s. The sorted pass is 4 s.
- A literal `live` plus `live_ok` is cheaper than computing `liveAt` inside every theorem.
- `Section173` (NIRC Sec. 199, no space) is a typo the reader takes as Sec. 173. It resolves, so no finding.
- A second reader would catch what this one misses (an unusual list shape). The shapes seen in today's text are in the tests.
