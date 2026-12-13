# civil-refs log

- Read brief, contracts, civil-edits outcome, archived civil-survey and civil-base outcomes.
- Python pass over `data/civil/versions/2018-08-17.json`: 224 "article(s) N" lists, 376 numbers named, 19 (source, target) pairs whose target has no text. All targets are Book I articles repealed by EO 209. None names Arts. 2093-2123 or 2140-2141 (RA 11057).
- Wrote a byte-level Python mirror of the Lean scanner (window 64 + 96 bytes) to generate the written lists; it agrees with an unwindowed regex.
- Spike: helpers + group0 + `ids_match` built in 18 s, 2.4 GB peak RSS. Full computed section (14 groups of at most 45 kB) built in 78 s.
- Phrase scan (5 phrases, 14 groups): `contains` with 512-byte windows took ~37 s for group 0 alone (5 passes). A bit-accumulating single pass took ~57 s, a non-tail `|||` recursion over 3 min, and `findKey` per phrase was also slow. Kept: first-byte dispatch with tail accumulator, 88-byte windows. Whole module 382 s.
- Proof kinds: the brief says a finding that rests on a law outside the repo is `read`. 10 findings switched to `read`. Lean: the two reference findings, Art. 2 (EO 200 is in the replay) and Art. 48 (Constitution is in the repo).
- Full check: lake build ok (385 jobs), pytest 1764 passed 7 skipped, audit ok (744 names).
- Orchestrator rulings: phrase scan dropped; outside-law wording checked on Lawphil (see outcome Sources); fixed RA 6809 'Unless otherwise provided', BP 129 wording, dropped PD 20/BP 877 claim.
- Recheck after rulings: lake build ok (385 jobs), pytest 1764 passed 7 skipped, audit ok (742 names). Module build 135 s.
- Review fixes applied (see outcome Review fixes).
