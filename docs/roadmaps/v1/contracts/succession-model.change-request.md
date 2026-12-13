# Change request: succession-model v1

From `civil-succession`, 2026-12-14. The build follows the approved Interface. These items
are gaps in the Design that the build had to fill; each is built as described and waits for
the user's approval.

1. **Art. 894 is missing from the Design.** The spouse list names Arts. 892, 893, 897, 898,
   899, 900 and the illegitimate list Arts. 895, 896, 899, 901. Art. 894 (spouse and
   illegitimate children, no legitimate child or ascendant: one-third each, one-third free) is
   in the range 888 to 901 and is the only rule for that combination. Built, cited
   (`thirds894_text`), tested. Proposed Design text: add 894 to both lists.

2. **Class totals split per head.** Arts. 894, 896, 899 and 901 give "the illegitimate
   children" a total. The build divides it per head with Art. 895 par. 2's ratio, which applies
   "in every case": each other illegitimate child takes four-fifths of each natural child.
   Proposed: state this in the Design. Backing theorems: `spurious_vs_natural` (all counts:
   whenever both classes survive, each other illegitimate child gets four-fifths of each
   natural child's legitime, with or without legitimate children and with or without the
   cut) and `cut_fills_free` (up to 20 per class: when par. 3 cuts, spouse plus illegitimate
   children is exactly 1/2, so the cut fills exactly what is free after the spouse).

3. **Art. 897/898 with one legitimate child.** Both say "legitimate children" (plural) and give
   the spouse "a portion equal to the legitime of each". With one child, read literally, the
   spouse would take 1/2. The contract's worked example gives 1/4 (Art. 892 par. 1); the build
   does the same and applies 897/898 only with two or more children. Proposed: state this
   reading in the Design.

4. **`natural_vs_legit` needs `legit > 0`.** Without legitimate children `eachLegit` is 0 and
   natural children still take a share, so the property as worded cannot hold. Built as:
   `legit ≠ 0 → reduced = false → (natural ≠ 0 → eachNatural ≈ eachLegit / 2) ∧
   (spurious ≠ 0 → eachSpurious ≈ 4/5 · eachLegit / 2)`. Proved for all counts.

5. **Public instances not in the Interface.** `Frac` needs a comparison to state the properties
   and write tests. Added: `LE Frac` and `HasEquiv Frac` (cross-multiplication), their
   `Decidable` instances, `Repr Frac` (prints the reduced fraction), `Repr Legitimes`, and derived
   `DecidableEq` on `Frac`, `Survivors`, `Legitimes`. All arithmetic (`add`, `sub`, `mul`, ...),
   the cited constants are `private`. Also public: `def total (s : Survivors) (l : Legitimes) :
   Frac`, the sum of every heir's legitime, so that `total_le_one`, `free_eq` and
   `cut_fills_free` can be restated in other modules. Derived `DecidableEq` on `Frac` and
   `Legitimes` is structural: `⟨2, 4⟩ ≠ ⟨1, 2⟩` under `=`. `≈` is equality by value
   (`a.num * b.den = b.num * a.den`); compare shares with `≈`. Proposed: list the instances
   and `total` in the Interface.

6. **A class with no heir has legitime `0/1`.** The Behavior section says this only for the
   empty `Survivors`. The build gives `eachNatural = 0/1` when `natural = 0` (and the same for
   every class), so tests and `free` agree. Proposed: say so in the Interface docstring.

7. **Art. 887 in `articles`.** When ascendants survive with legitimate children, `articles`
   starts with "887": Art. 887 (2) excludes them. Proposed: say so in the Interface docstring.

No change to the contract's bound: `total_le_one` and `free_eq` hold for all 37044
combinations up to 20 per class. `cut_fills_free`, which the contract does not list, is
proved up to 10 per class: a second scan at 20 pushed the module build past 180 s.
The contract's worked example is arithmetically right (checked against Arts. 888, 892, 895).
