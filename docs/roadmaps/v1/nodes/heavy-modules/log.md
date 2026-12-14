# heavy-modules log

- Baseline, `-DElab.async=false`, one module at a time: Legitime 3.22 GB / 26.7 s, Sunsets 2.37 GB / 13.9 s, NircRefs 3.52 GB / 60.4 s, CivilRefs 2.37 GB / 64.1 s.
- Legitime: splitting `everyUpTo` into one theorem per legit count (rows) took the total_le_one scan from 3.2 GB to 1.0 GB. Rows for `cut_fills_free` too.
- Sunsets: the one culprit was `total_words`. `Nat.rec` alone overflowed the kernel stack on `ordinance.sec1` (28216 bytes, lazy accumulator chain). Fixed with a non-accumulating counter in 256-byte blocks. Counting still held 2.1 GB because `v / 256` on the whole text copies it per byte, so each block counts on `v % 256^256` (`cnt_mod`). Slicing the 311 provisions into 12 theorems gave the final drop.
- NircRefs: all 18 group theorems were about 2 s each. The 3 GB came from `report_table` (reportOf over all refs) and from `containsWindowed` (`natSearch` by `brecOn`). New `Kernel/Search.lean` holds `containsRec`. `report_table` is now 18 per-group theorems joined by `reportOf_append`.
- CivilRefs: `ids_match` (Nat.repr of 2270 numbers) held 1.8 GB; `report_table` held 2.5 GB. Both split.
- Gotcha: `set_option synthInstance... in` before a doc comment attaches to the next declaration; inserting helpers between them dropped the options.
