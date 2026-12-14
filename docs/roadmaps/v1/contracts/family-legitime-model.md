---
name: family-legitime-model
version: 2
status: frozen
audience: public
defined_by: family-legitime
approved: 2026-12-14  # the user approved v1 and the v2 change request on 2026-12-14
---

# Contract: family-legitime-model

## Purpose

The legitimes of the compulsory heirs of a legitimate decedent under the Family Code's Art. 176, as in force today (RA 9255), read with the Civil Code articles the Family Code did not touch (Arts. 887 to 901). The `succession-model` stays as it is: it follows the Civil Code text alone. This model sits beside it.

## Interface

```lean
namespace PhLaw.Family.Legitime
open PhLaw.Civil.Legitime (Frac)

/-- Who survives the testator. Art. 176 has one class of illegitimate children.
    Adopted children count in `legit` (RA 8552 Sec. 18, RA 11642 Sec. 41 as read in family-refs). -/
structure Survivors where
  legit      : Nat    -- legitimate children and descendants
  ascendants : Bool   -- legitimate parents or ascendants; ignored when legit > 0
  spouse     : Bool
  illegit    : Nat    -- illegitimate children, one class (Family Code Art. 176)
  deriving DecidableEq

structure Legitimes where
  eachLegit    : Frac
  ascendants   : Frac
  spouse       : Frac
  eachIllegit  : Frac
  free         : Frac
  reduced      : Bool          -- Civil Code Art. 895 par. 3 cut the illegitimate children's legitimes
  articles     : List String   -- Civil Code articles as "888"; Family Code ones as "FC 176"
  deriving DecidableEq, Repr

def legitimes (s : Survivors) : Legitimes
def total (s : Survivors) (l : Legitimes) : Frac

/-- The Civil Code model's survivors with every illegitimate child counted as natural. -/
def toCivil (s : Survivors) : PhLaw.Civil.Legitime.Survivors :=
  ⟨s.legit, s.ascendants, s.spouse, s.illegit, 0⟩

end PhLaw.Family.Legitime
```

```lean
-- two legitimate children and one illegitimate child, no spouse:
-- each legitimate child 1/4, the illegitimate child 1/8 (Art. 176); the Civil Code
-- model gives a spurious child 1/10 (Art. 895 par. 2)
#eval legitimes { legit := 2, ascendants := false, spouse := false, illegit := 1 }
```

## Design

- One class of illegitimate children, because Art. 176 gives "each illegitimate child" one-half of a legitimate child's legitime and draws no line between natural and other illegitimate children.
- Everything else comes from the Civil Code, unchanged: Arts. 888 and 889 (one-half to legitimate children or ascendants), the spouse's shares (Arts. 892, 893, 894, 897 to 900), the class totals of Arts. 894, 896, 899 and 901 split equally per head, and the Art. 895 par. 3 cut when the illegitimate children's legitimes exceed what is free after the spouse.
  - RA 9255 dropped Art. 176's 1988 sentence that kept "all other provisions in the Civil Code governing successional rights" (finding `family-art176-civil-sentence-dropped`). The Civil Code articles are still in force in the repo's text, unrepealed, so the model keeps them. The Design says this is a reading.
- Built on the Civil Code model, not beside it: `legitimes s` is the Civil model's result for `toCivil s`, with `eachNatural` as `eachIllegit` and "FC 176" added to `articles`. Under Art. 176 every illegitimate child stands where the Civil Code puts a natural child (one-half of a legitimate child).
- `cite` on Art. 176's last sentence as in force on 2013-06-15, and on each Civil Code article the Civil model already cites.
- Proved properties:
  - `agrees_with_civil`: for all survivors, `legitimes s` matches the Civil model on `toCivil s`, field by field. For all counts, by unfolding.
  - `illegit_half_legit`: with at least one legitimate child, at least one illegitimate child and no cut, each illegitimate child gets exactly one-half of a legitimate child's legitime. For all counts.
  - `total_le_one`, `free_eq`: carried over from the Civil model through `agrees_with_civil`, up to its bound of 20 per class. `spouse_first` and `total_eq_civil`: for all counts.
  - `spurious_gains`: with at least one legitimate child, when the Civil model gives a spurious child something and neither model makes a cut, Art. 176 gives that child exactly 5/4 of it. The two-children example above is the smallest case. Checked by `decide +kernel` up to 10 legitimate and 10 illegitimate children, because the Civil model's helpers are private.
  - `spurious_same_without_legit`: with no legitimate child and no cut, Art. 176 gives an illegitimate child the same share the Civil model gives a spurious child, since both split the class total per head. Same bound.
- Prior art: the `succession-model` in this repo.

Left out:

- Dates: today's law only. Legitimes before 1988-08-03 are the Civil model's.
- An illegitimate decedent (Civil Code Art. 903, Family Code Art. 176 says nothing on it), intestate shares, collation, disinheritance, reserva troncal, and money values. Each is its own rule.

## Behavior

- Plain and reducible, like the Civil model.
- No compulsory heir gives `free = 1/1` and every legitime `0/1`.

## Changes

- v1: initial draft.
