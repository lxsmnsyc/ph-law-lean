# civil-succession outcome

## Built

- `PhLaw/Civil/Legitime.lean`: the contract's `Frac`, `Survivors`, `Legitimes` and
  `legitimes`, for a legitimate decedent under Arts. 887 to 901 (2018-08-17 text). Each
  fraction is a private constant with a `cite` on its article (888, 889, 892, 893, 894, 895
  pars. 1 to 3, 896, 897, 898, 899, 900, 901, and 887 for exclusion). `Frac` is not reduced.
  `≤` and `≈` compare by cross-multiplication, and `Repr` prints the reduced fraction.
  `total s l` (public) is the sum of every heir's legitime. When ascendants survive with
  legitimate children, `articles` starts with "887".
- Properties:
  - `total_le_one`: holds up to 20 per class for legitimate, natural and other illegitimate
    children, with and without ascendants and spouse. That is 37044 cases, checked by
    `decide +kernel` over a Bool scan.
  - `free_eq` (`free + total = 1`, written out by cross-multiplication): holds over the same
    bound. It follows from `total_le_one` by a lemma that holds for all counts.
  - `cut_fills_free`: when par. 3 cuts, spouse + illegitimate children ≈ 1/2. Holds up to 10
    per class, by `decide +kernel` (11^3 × 4 = 5324 cases). With bound 20 in
    the same scan as `total_le_one`, the module build passed 180 s and was killed.
  - `spurious_vs_natural`: when both classes survive, each other illegitimate child gets
    4/5 of each natural child's legitime, with or without legitimate children or a cut.
    Holds for all counts, by `simp` and `ac_rfl`.
  - `spouse_first`: holds for all counts, by `simp`.
  - `natural_vs_legit`: holds for all counts, by `simp` and `omega`. It requires `legit ≠ 0`.
- `PhLawTest/CivilLegitime.lean`: known values, at least one per article 888 to 901, and the
  contract's two examples.
- `PhLaw/Findings/CivilLegitime.lean` and `data/findings/civil-legitime.json`: the `model`
  finding `civil-legitime-cut-needed`. Without Art. 895 par. 3, one legitimate child, the
  spouse and two natural children would take 5/4 of the estate (`overflow_without_cut`).
  Every combination of three or fewer heirs that includes a legitimate child stays at or
  below the whole estate (`no_overflow_up_to_three`). One child, the spouse and one natural
  child take exactly 1/1 (`exactly_whole_three`). With the cut, the spouse takes 1/4,
  each natural child 1/8, and nothing is free (`cut_four_heirs`).
- Regenerated `PhLaw.lean`, `Audit.lean`, `README.md` and `FINDINGS.md`.

## Where

- Model: `PhLaw/Civil/Legitime.lean`. Finding: `PhLaw/Findings/CivilLegitime.lean`.
- Contract's worked example: checked against Arts. 888, 892 and 895. The arithmetic is right.

## Deviations

- `docs/roadmaps/v1/contracts/succession-model.change-request.md` is written. The user's
  approval is pending, and the model stays as built until then. It asks for these contract
  changes:
  - Add Art. 894 to the Design.
  - Split class totals per head by Art. 895 par. 2's ratio.
  - Apply Arts. 897 and 898 only with two or more legitimate children, so one child keeps
    Art. 892 par. 1's 1/4.
  - Add `legit > 0` to `natural_vs_legit`.
  - List the public instances.
  - Give every empty class `0/1`.
  - Make `total` public, and note that `DecidableEq` is structural while `≈` is equality by
    value.
  - List "887" in `articles` when Art. 887 (2) excludes ascendants.
- No other file outside the owned and shared paths was touched.

## Gotchas

- `simp only [HasEquiv.Equiv]` leaves `instHasEquivFrac.1` folded. Add `instHasEquivFrac`
  to the simp set, or use `show` with the cross-multiplied equation.
- `simpa [LE.le, instLEFrac]` on a `Frac` hypothesis hits max recursion. Use a type
  ascription (`have h1 : t.num * 1 ≤ 1 * t.den := h`).
- Background builds were killed with exit 144 and no output, three times. Build in the
  foreground.
- `gen_lean.py civil --check` passes. The hand-written `Legitime.lean` beside the generated
  modules is not flagged.

## Build time

- `PhLaw.Civil.Legitime`: 63 s in the last foreground build (135 s in one run under load).
  The two bounded `decide +kernel` scans are most of it, and the module is about 25 s without
  them. lean peaked at about 1 GB.
- The findings module and the test module take 8.1 s each.
- Full check: `lake build` ok, `uv run pytest -q` 1765 passed and 7 skipped (160 s),
  `bash tools/audit.sh` ok (754 names).
