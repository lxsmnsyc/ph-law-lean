# Log: gen-lean

- Branch `feat/gen-lean`, reset to `main` at `ba0606b`.
- Data: 368 articles in 1932, 379 in 2022-08-23, 83 laws on 77 dates, 287 edits (261 replace, 15 repeal, 11 insert). Base text 205 kB, edit text 247 kB.
- Design: state is one `Option Text` per article in latest-version order. Edits carry the position (`Nat`). `Edit.apply` checks what `tools/replay.py` checks (insert needs an empty slot, repeal needs text), so a replay that gives `some` proves those checks too.
- Article histories and edits are separate literals. The kernel compares them, so `replay_ok` is not true by definition sharing.
- One module per Book and Title, 21 modules. Title ranges read from the headings in `data/rpc/sources/act3815.html`. Art. 0 goes with the Preliminary Title.
- Version files are not in sorted-key order (`replay.py` writes `date` first). Dump sorts keys. The round-trip test re-serializes each file with sorted keys and compares bytes.
