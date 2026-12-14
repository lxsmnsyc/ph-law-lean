---
name: succession-model
version: 2
status: frozen
audience: public
defined_by: civil-succession
approved: 2026-12-14  # the user approved the design and the v2 change request on 2026-12-14
---

# Contract: succession-model

## Purpose

The legitimes of the compulsory heirs of a legitimate decedent under Civil Code Arts. 888 to 901, as printed in the Civil Code text in this repo, as a computable Lean function with proved properties. Read by people who want to compute or check a legitime, and by findings.

## Interface

```lean
namespace PhLaw.Civil.Legitime

/-- An exact fraction of the estate. No Mathlib, so a small type of our own:
    `num / den` with `den > 0`, compared by cross-multiplication. -/
structure Frac where
  num : Nat
  den : Nat
  deriving DecidableEq   -- structural: ⟨2, 4⟩ ≠ ⟨1, 2⟩ under `=`

instance : LE Frac            -- a ≤ b by cross-multiplication, Decidable
instance : HasEquiv Frac      -- a ≈ b iff a.num * b.den = b.num * a.den, Decidable; compare shares with ≈
instance : Repr Frac          -- prints the reduced fraction

/-- Who survives the testator, as Art. 887 sorts them. Counts are per head;
    descendants who take by representation count as the child they represent. -/
structure Survivors where
  legit      : Nat    -- legitimate children and descendants (887 (1))
  ascendants : Bool   -- legitimate parents or ascendants (887 (2)); ignored when legit > 0
  spouse     : Bool   -- widow or widower (887 (3))
  natural    : Nat    -- acknowledged natural children and natural children by legal fiction (887 (4))
  spurious   : Nat    -- other illegitimate children (887 (5), Art. 287)
  deriving DecidableEq

/-- The legitime of each heir of each class, the free portion, and the article each number comes from.
    A class with no heir gets `0/1`. `articles` starts with "887" when Art. 887 (2) excludes
    surviving ascendants because legitimate children survive. -/
structure Legitimes where
  eachLegit     : Frac
  ascendants    : Frac         -- the whole ascendants' legitime (Art. 890 divides it)
  spouse        : Frac
  eachNatural   : Frac
  eachSpurious  : Frac
  free          : Frac
  reduced       : Bool         -- Art. 895 par. 3 cut the illegitimate children's legitimes
  articles      : List String  -- e.g. ["888", "892", "895"]
  deriving DecidableEq, Repr

def legitimes (s : Survivors) : Legitimes

/-- The sum of every heir's legitime: each count times its per-head share, plus the ascendants and the spouse. -/
def total (s : Survivors) (l : Legitimes) : Frac

end PhLaw.Civil.Legitime
```

```lean
-- one legitimate child and the spouse: child 1/2, spouse 1/4, free 1/4
#eval legitimes { legit := 1, ascendants := false, spouse := true, natural := 0, spurious := 0 }
-- one legitimate child, the spouse and 2 acknowledged natural children:
-- each natural child 1/4 by Art. 895 par. 1, but only 1/4 is free after the spouse,
-- so par. 3 cuts the two to 1/8 each and the free portion to 0
```

## Design

- `Survivors`: the five classes of Art. 887, nothing finer. Art. 887 says classes (3) to (5) never exclude anyone, and (2) takes only "in default of" (1), so `ascendants` is ignored when `legit > 0`.
- `legitimes`: one clause per article, each in the order the Code states it:
  - Art. 888: legitimate children, one-half, split equally.
  - Art. 889: ascendants, one-half, when there are no legitimate children.
  - Arts. 892, 893, 894, 897, 898, 899, 900: the spouse's share for each combination. Arts. 897 and 898 say "legitimate children" and apply with two or more; with one legitimate child the spouse takes 1/4 under Art. 892 par. 1.
  - Arts. 894, 895, 896, 899, 901: the illegitimate children's shares: natural children one-half of a legitimate child's, the others four-fifths of a natural child's (the 1950 classes, as printed). Where an article gives "the illegitimate children" a total (Arts. 894, 896, 899, 901), the total is split per head with Art. 895 par. 2's ratio, which applies "in every case": each other illegitimate child takes four-fifths of each natural child.
  - Art. 895 par. 3: the illegitimate children's total is cut to what is left of the free portion after the spouse, pro rata. `reduced` says when this happened.
  - `free` is what is left.
- `Frac`: exact, no rounding, no floats. Shares like "one-half of four-fifths of one-half of one-half split among n" stay exact.
- Arithmetic on `Frac` and the cited constants are private. The public surface is the Interface above.
- Every fraction in the function is tied to its article with `cite` on the article's text as in force today (2018-08-17 version).
- Proved properties:
  - `total_le_one`: the legitimes of all heirs never exceed the whole estate, so `free` is never negative.
  - `free_eq`: `free` equals one minus the sum of the legitimes.
  - `spouse_first`: when Art. 895 par. 3 cuts, the spouse's legitime is unchanged ("must first be fully satisfied").
  - `natural_vs_legit`: with at least one legitimate child and without a cut, each natural child gets exactly half of a legitimate child's legitime, and each other illegitimate child four-fifths of that.
  - `spurious_vs_natural`: whenever both illegitimate classes survive, each other illegitimate child gets four-fifths of each natural child's legitime, with or without the cut.
  - `cut_fills_free`: when Art. 895 par. 3 cuts, the spouse plus the illegitimate children take exactly 1/2, so the cut fills exactly what is free after the spouse. Proved up to 10 heirs per class: at 20 the module build passes 180 s.
  - `total_le_one` and `free_eq` are proved for every combination with up to 20 heirs per class (37044 cases) by `decide +kernel`. Properties that reduce to linear arithmetic are proved for all counts with `omega`. The outcome says which is which.
- A finding (category `model`): without Art. 895 par. 3, one legitimate child, the spouse and two natural children would get more than the whole estate. The theorem names the smallest such combination. This shows why the cut exists.
- Prior art: the RPC penalty model and the NIRC `tax-model` in this repo (plain reducible data, each number cited). Philippine bar review tables of legitimes give the same numbers but prove nothing.

Left out:

- The Family Code's changes. Family Code Art. 176 gives every illegitimate child one-half of a legitimate child's legitime and drops the natural/spurious split. The Family Code is not an instrument in this repo yet, so it cannot be cited. `civil-refs` or `family-code` records the conflict; this model follows the Civil Code text.
- An illegitimate decedent (Art. 903), Art. 900 par. 2 (marriage in articulo mortis), reserva troncal (Art. 891), legal separation (Art. 892 par. 1, second sentence), collation, disinheritance, intestate shares (Arts. 978 to 1014), and the money value of an estate. Each is its own rule; add one later as its own node.

## Behavior

- Data and the function are plain and reducible, so theorems unfold them with `decide +kernel`.
- `Survivors` with no compulsory heir gives `free = 1/1` and every legitime zero.

## Changes

- v1: initial draft.
- v2: change request from `civil-succession`, approved 2026-12-14. Adds Art. 894, the per-head split of class totals, the reading of Arts. 897/898 with one child, `legit ≠ 0` on `natural_vs_legit`, the public instances and `total`, `0/1` for an empty class, "887" in `articles`, and `spurious_vs_natural` and `cut_fills_free` (bound 10).
