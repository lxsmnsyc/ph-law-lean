# Log: kernel

- Built `PhLaw/Kernel/{Text,Article,Cite}.lean` from the spike prototype. `Kernel.lean` imports the three.
- `contains_iff` (full search hit gives an offset, and the converse) proved with `natSearch_iff`, using only core `Nat.shiftRight_add`. Axioms: propext, Classical.choice, Quot.sound (from `simp`). The `cite` theorems alone depend on none.
- `importModules` in Lean 4.36 needs `loadExts := true` or the environment extension reads back empty. Found when `dump stub` printed no instruments.
- `dump` imports `PhLaw` and, when its olean exists, `PhLawTest.Stub`, so the stub is dumpable.
- Contract update 381b5b2 (one-version dump shape, heading "") matches what `dump` prints.
- `cite` timing: whole file 0.75 s against 0.72 s base for a 10,000-byte article, so about 0.03 s. Full search `⊨` about 0.28 s.
