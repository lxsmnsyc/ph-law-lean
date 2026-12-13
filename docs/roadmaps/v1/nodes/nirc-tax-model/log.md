# Log: nirc-tax-model

- Nothing existed at start. Branch reset to main (45afc6e), built from there.
- Row membership: `over < income` or `income = 0`, and `income <= upTo`. The first row has `over = 0`, so income 0 needs the `income = 0` case. `Row.has` is private.
- `tax` is `find?` on rows, then `base * 100 + (income - excess) * rate`. `excess` is `0` for the first row, which prints no excess.
- `s1998`, `s1999`, `s2000` share rows below the top row (private `rows1997`). They differ in the top rate (34, 33, 32). All cite the 1998-01-01 text; the proviso gives 33 and 32.
- Years: s1998 (1998), s1999 (1999), s2000 (2000 to 2007), s2008 (2008 to 2017), s2018 (2018 to 2022), s2023 (2023 on). The 1997 text states 1998 to 2000 itself. The end of s2000 and s2008 comes from the date of the next replacing law (RA 9504 for taxable year 2008, RA 10963 from 2018). Not read from a statement in Sec. 24.
- s2008 keeps the "Over P5000,000" row as over = 5_000_000, excess = 500_000, so P500,001 to P5,000,000 is `none`. nirc-typos left that row as the print of two web copies (no scan).
- Proof method: unfold `tax` with `simp only`, `repeat' split` on the `find?` matches, then `simp at *; omega`. Hypotheses must be moved into the goal first (`revert ha hb`), because `split` only works on the goal. No general lemma on sorted rows; per-schedule case splits were simpler and ran in seconds.
- `simp_all` drops the match hypotheses and loses the facts omega needs: use `simp at *` instead.
- Comparison theorems (`s2023_vs_s2018`, `s2018_vs_s2000`) sit in `IncomeTax.lean`, not in the findings module, because they unfold the private `Row.has`. The findings module restates them under its own names.
- Crossover by hand: 2018 top tax 0.35 i - 390,000; 2000 top 0.32 i - 35,000; equal at 11,833,333.33. Lean confirms: P11,833,334 is the first income taxed more.
- `cite` cannot follow a doc comment: write a plain comment before it.
