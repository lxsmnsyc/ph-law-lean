# Change request: spl-penalty-model

From the worker of `spl-penalties`. The contract is not edited. `PhLaw/Spl/Model.lean` follows it and adds the items below, because the text of the six laws prescribes penalties that `Term` and `Fine` as written cannot hold.

## Additions to `Term`

- `lifeToDeath`: RA 9165 Secs. 4, 5, 6, 8, 11, 16, 19 and 27 prescribe "life imprisonment to death", one penalty of two. `life` and `death` alone cannot say it, and a clause has one `prison`.
- `yearsToLife (lo : Days)`: RA 9165 Sec. 11(2) prescribes "twenty (20) years and one (1) day to life imprisonment". `years lo hi` has no top.
- `shift (n : Int)`: RA 10175 Secs. 4(b)(2), 4(b)(3), 4(c)(2), 5 via 8 and 6, and RA 9262 Sec. 6(a), second paragraph, prescribe a penalty "one degree higher", "one degree lower" or "two degrees lower" than a penalty fixed elsewhere. The Act holds no figure for them.

`islRange` is `none` for these; `islExcluded` is true for `lifeToDeath` and `yearsToLife`, false for `shift`; `barredByRa9346` is true for `lifeToDeath`.

## Additions to `Fine`

- `atLeast (lo : Nat)`: RA 10175 Sec. 8 ("at least Two hundred thousand pesos ... up to a maximum amount commensurate to the damage incurred") and RA 9165 Sec. 91 ("not less than Five hundred thousand pesos") print no top.
- `multipleCap (lo hi cap : Nat)`: BP 22 Sec. 1 caps the multiple: "which fine shall in no case exceed Two Hundred Thousand Pesos". `multiple lo hi` has no cap.

## Values differing from the contract's example

- BP 22's fine is `multipleCap 0 2 200000`, not `multiple 1 2`. The text reads "a fine of not less than but not more than double the amount of the check": no figure follows "not less than", in both saved copies. A lower bound of 1 would be invented. A finding records it (`spl-penalties-bp22-fine-blank`).
- `Clause.prison` for BP 22 holds `years ⟨30⟩ ⟨360⟩` as in the contract's usage block, but the law has two clauses (the second paragraph repeats the penalty), so the usage example's result is a list of two.
- A `Fine.pesos 0 hi` stands for "not more than hi" (no lower figure printed); `value (lo, some hi)` means more than `lo` and not more than `hi`.

## Other points

- `Clause.section` is declared as `«section»` because `section` is a keyword.
- `islRange .specialLaw (.rpc p)` is the span of `p` for both ranges (the penalty the law fixes); `none` for destierro. `islRange .rpcLaw (.years _ _)` is `none`.
- `higherDegree` takes the first whole penalty (scale 1, then scale 2) that `lowerDegree` brings down to the argument, then other blocks of rungs, then the pair "reclusion perpetua to death". `lowerDegree` is not injective (reclusion perpetua, and the pair, both lower to reclusion temporal), so a choice was needed.
