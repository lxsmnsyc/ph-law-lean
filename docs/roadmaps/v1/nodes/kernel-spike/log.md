# Log: kernel-spike

- 2026-12-11: branch renamed to `spike/kernel-spike`, reset to `main` (5c42e42).
- Lean 4.36.0: `String` is now `{toByteArray, isValidUTF8}`, `Char` is `{val : UInt32, valid}`, `UInt8` is `{toBitVec : BitVec 8}`. `decide +kernel` on small string ops works.
- Plan: generator `spike/gen.py` writes test files to `spike/gen/`. Encodings: base-256 `Nat` (GMP literals in the kernel), `List UInt8`, `List Nat`, `String` (via `toList`). Each with a full search and an offset-hinted check.
- First nat run: hint 0.0-0.1 s over base, full search about 2 s on 10 kB, replay of 300 whole-article edits by `decide +kernel` about 2 s. `rfl` fails in the elaborator (max recursion depth), so use `decide +kernel`.
- `List UInt8` / `List Nat` / `String`: the kernel hits "deep recursion detected" on a 10,000-element list (the def itself for lists, the `toList` for strings). Added `set_option maxRecDepth 200000` to every prelude to give them a fair run.
- `mkListLit` is in `MetaM`; fixed the list preludes.
- Timing is noisy: other agents load the machine. `run.py` takes the best of 3 runs and also prints user+sys.
- `spike/CiteNat.lean`: working `text!`, `date!`, `cite` prototype on the nat encoding. Elaborator finds the offset with `evalExpr` and a GMP loop; kernel checks only that offset. A wrong offset fails in the kernel; a missing quote and a repealed date fail in `cite` with id, date and quote.
- Background runs kept dying with exit 144 (something outside this node kills background shells). Ran the suite in the foreground in small groups instead.
- `String`: `containsAt` with a hint on a 10 kB text times out at 120 s. On a 1 kB text it ran over 180 s before it was killed. The kernel goes through `String.toList` on a byte-array string. Dropped.
- `List Nat` / `List UInt8`: cite cases pass with `maxRecDepth 200000` (literal 0.6 s, hint 0.2 s, search 0.4 s over the base). Replay data (400 lists of 600) fails at `def init` with "maximum recursion depth" after 13 s. Dropped.
- `Nat.log2` is not GMP-accelerated in the kernel: 50 checks of `Nat.log2 (1 <<< 4800)` take 1.1 s more than 50 additions. Moved to `structure Text where len val`, so no `log2`. Full search on 10 kB went from 1.2 s to 0.2 s.
- Added in-place splice replay (300 edits of delete 40 / insert 50 bytes): 5.9 s in one theorem, 4.9 s grouped per article.
- `CiteNat.lean` now uses the structure and an `app_unexpander`, so kernel errors print `text!"..."` instead of a 50-digit number.
- A timed-out `str_replay_decide` left an orphan `lean` running for 11 minutes, because the timeout killed `lake` and not its child. Killed it. `run.py` now starts each case in its own process group and kills the group on timeout.
- Final check of `spike/CiteNat.lean` passed but took 232 s real with 2 s user and 13 s sys: the machine was saturated by other sessions. The table rows were taken when real and user+sys matched.
