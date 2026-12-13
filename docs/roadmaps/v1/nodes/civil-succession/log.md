# civil-succession log

## 2026-12-14

- Read GOAL, roadmap CLAUDE.md, brief, `succession-model` (approved), `finding-format`,
  `lean-text-api`, civil-edits outcome. Read Arts. 886 to 903 in
  `data/civil/versions/2018-08-17.json`. None of them was edited after 1950.
- Contract example checked against the text: one legitimate child 1/2 (888), spouse 1/4
  (892 par. 1), free after spouse 1/4; two natural children at 1/4 each (895 par. 1) = 1/2 > 1/4,
  so par. 3 cuts them to 1/8 each, free 0. Arithmetic is right.
- Art. 894 (spouse and illegitimate children only: 1/3 and 1/3) is in the range 888 to 901 but
  missing from the contract's Design lists. Built it; change request item 1.
- Reading choices (in the module docstring):
  - 897/898 say "children"; with one legitimate child the spouse keeps 892 par. 1's 1/4 (the
    contract's own example does this). Literal 897 with one child would give the spouse 1/2.
  - Class totals of 894, 896, 899, 901 are split per head by 895 par. 2's 4/5 ratio ("in every
    case").
  - 895 par. 3 cut is pro rata (each share times available / uncut total).
- `Frac` is not reduced; `≈` and `≤` compare by cross-multiplication. `Repr` prints the
  reduced fraction. Arithmetic and the cited constants are `private`, so the public surface is
  the contract's three structures, `legitimes`, the instances and the theorems/cites.
- First module build (function and cites only): 25 s, almost all of it loading `PhLaw.Civil`.
- `total_le_one` by `decide +kernel` over `everyUpTo 20` (21^3 x 4 = 37044 cases): passed on
  the first try. Module build with it: about 218 s wall, peak lean RSS about 1 GB. The bound
  stays at 20; no change request on the bound.
- `natural_vs_legit` first failed: `simp only` left `instHasEquivFrac.1` folded, so `omega` saw
  no linear goal. Full `simp` with `HasEquiv.Equiv, instHasEquivFrac` reduces both goals to
  `2 * (2 * L) = 2 * L * 2` style equalities; `omega` closes them.
- `spouse_first`: `simp [legitimes, spouseOf, eachLegitOf, hl]`, for all counts.
- Finding: `uncut` (private, in the findings module) rebuilds the shares without par. 3 from
  `legitimes`' own `eachLegit` and `spouse` and the 895 ratios. 1 + spouse + 2 natural = 5/4;
  every combination of at most 3 heirs with a legitimate child is at most 1 (bounded
  `decide +kernel`, l, n, p < 4).
- Detached rebuild after hand-back (scratchpad `b6.log`, 98.9 s wall): `spouse_first` and
  `natural_vs_legit` now compile. Only `sub_add_of_le` fails: `simp only` leaves
  `instHasEquivFrac.1 {num := t.den * t.den, den := t.den * t.den} {num := 1, den := 1}`.
  Fix: add `instHasEquivFrac` and `instLEFrac` to its simp set, then close
  `t.den * t.den * 1 = 1 * (t.den * t.den)`. Not yet applied or built.
- Review fixes: public `total`; `free_eq` restated by cross-multiplication; new
  `cut_fills_free` (bound 10) and `spurious_vs_natural` (all counts, `ac_rfl`); finding theorem
  `exactly_whole_three`; "887" in `articles`. Putting `cut_fills_free` at bound 20 in the same
  scan as `total_le_one` made the build pass 180 s, and the harness killed it (exit 144).
  With separate scans at bounds 20 and 10, the module builds in 63 s.
