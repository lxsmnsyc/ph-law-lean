import PhLaw.Civil

/-!
# Legitimes of a legitimate decedent's compulsory heirs: Civil Code Arts. 887 to 901

`legitimes` computes, from who survives the testator, the legitime of each heir of each class
and the free portion, as exact fractions of the hereditary estate. Every fraction it uses is a
constant below, and each constant is checked with `cite` against its article as in force on
2018-08-17, the latest version of the Code in this repo.

The model follows the Civil Code text as printed. It leaves out the Family Code (whose Art. 176
gives every illegitimate child one-half of a legitimate child's legitime), an illegitimate
decedent (Art. 903), Art. 900 par. 2 (marriage in articulo mortis), reserva troncal (Art. 891),
legal separation (Art. 892 par. 1, second sentence), the division among ascendants (Art. 890),
collation, disinheritance, intestate shares and the money value of an estate.

Reading choices, where the text leaves a step open:

- Art. 897 and Art. 898 give the spouse "a portion equal to the legitime of each of the
  legitimate children" when illegitimate children also survive. Both say "children" in the
  plural. With one legitimate child the model keeps Art. 892 par. 1 (one-fourth), as the
  contract's worked example does.
- Arts. 894, 896, 899 and 901 give "the illegitimate children" a total. The model divides that
  total per head with Art. 895 par. 2's ratio, which applies "in every case": each child who is
  neither an acknowledged natural child nor a natural child by legal fiction takes four-fifths
  of what each natural child takes.
- Art. 895 par. 3's cut is pro rata: each illegitimate child's share is scaled by the same
  factor, so the ratios of pars. 1 and 2 survive the cut.
-/

namespace PhLaw.Civil.Legitime
open PhLaw

/-! ## Types -/

/-- An exact fraction of the estate. No Mathlib, so a small type of our own:
`num / den` with `den > 0`, compared by cross-multiplication. Values are not reduced:
`⟨2, 4⟩` and `⟨1, 2⟩` are the same share, and `≈` says so. -/
structure Frac where
  num : Nat
  den : Nat
  deriving DecidableEq

/-- Who survives the testator, as Art. 887 sorts them. Counts are per head;
descendants who take by representation count as the child they represent. -/
structure Survivors where
  /-- Legitimate children and descendants (887 (1)). -/
  legit      : Nat
  /-- Legitimate parents or ascendants (887 (2)); ignored when `legit > 0`. -/
  ascendants : Bool
  /-- Widow or widower (887 (3)). -/
  spouse     : Bool
  /-- Acknowledged natural children and natural children by legal fiction (887 (4)). -/
  natural    : Nat
  /-- Other illegitimate children (887 (5), Art. 287). -/
  spurious   : Nat
  deriving DecidableEq, Repr

/-- The legitime of each heir of each class, the free portion, and the article each number
comes from. A class with no heir has legitime `0/1`. -/
structure Legitimes where
  eachLegit     : Frac
  /-- The whole ascendants' legitime (Art. 890 divides it). -/
  ascendants    : Frac
  spouse        : Frac
  eachNatural   : Frac
  eachSpurious  : Frac
  free          : Frac
  /-- Art. 895 par. 3 cut the illegitimate children's legitimes. -/
  reduced       : Bool
  /-- The articles the numbers come from, in ascending order, e.g. `["888", "892", "895"]`. -/
  articles      : List String
  deriving DecidableEq

/-! ## Comparing fractions -/

/-- `a ≤ b` by cross-multiplication. -/
instance : LE Frac := ⟨fun a b => a.num * b.den ≤ b.num * a.den⟩

/-- `a ≈ b`: the same share, by cross-multiplication. -/
instance : HasEquiv Frac := ⟨fun a b => a.num * b.den = b.num * a.den⟩

instance (a b : Frac) : Decidable (a ≤ b) :=
  inferInstanceAs (Decidable (a.num * b.den ≤ b.num * a.den))
instance (a b : Frac) : Decidable (a ≈ b) :=
  inferInstanceAs (Decidable (a.num * b.den = b.num * a.den))

/-- Prints the reduced fraction, e.g. `1/8`. -/
instance : Repr Frac where
  reprPrec f _ :=
    let g := Nat.gcd f.num f.den
    if g = 0 then "0/0" else s!"{f.num / g}/{f.den / g}"

instance : Repr Legitimes where
  reprPrec l _ :=
    s!"\{ eachLegit := {repr l.eachLegit}, ascendants := {repr l.ascendants}, " ++
    s!"spouse := {repr l.spouse}, eachNatural := {repr l.eachNatural}, " ++
    s!"eachSpurious := {repr l.eachSpurious}, free := {repr l.free}, " ++
    s!"reduced := {l.reduced}, articles := {repr l.articles} }"

/-! ## Arithmetic (private) -/

private def zero : Frac := ⟨0, 1⟩
private def one : Frac := ⟨1, 1⟩

private def add (a b : Frac) : Frac := ⟨a.num * b.den + b.num * a.den, a.den * b.den⟩

/-- `a - b`, `0` when `b` is larger. -/
private def sub (a b : Frac) : Frac := ⟨a.num * b.den - b.num * a.den, a.den * b.den⟩

private def mul (a b : Frac) : Frac := ⟨a.num * b.num, a.den * b.den⟩

/-- `k` heads, each with share `a`. -/
private def times (k : Nat) (a : Frac) : Frac := ⟨k * a.num, a.den⟩

/-- `a` split among `k` heads; `0` when `k = 0`. -/
private def per (a : Frac) (k : Nat) : Frac := if k = 0 then zero else ⟨a.num, a.den * k⟩

/-- `a / b`; `0` when `b` is zero. -/
private def div (a b : Frac) : Frac := if b.num = 0 then zero else ⟨a.num * b.den, a.den * b.num⟩

/-! ## The fractions of the Code, each with its article -/

-- Art. 887: who is a compulsory heir, and who excludes whom.
cite compulsory_ascendants : civil.art887 at 2018-08-17 says "(2) In default of the foregoing, legitimate parents and ascendants"
cite compulsory_not_excluded : civil.art887 at 2018-08-17 says "Compulsory heirs mentioned in Nos. 3, 4, and 5 are not excluded by those in Nos. 1 and 2; neither do they exclude one another."

/-- Art. 888: the legitimate children's legitime is one-half. -/
private def legit888 : Frac := ⟨1, 2⟩
cite legit888_text : civil.art888 at 2018-08-17 says "The legitime of legitimate children and descendants consists of one-half of the hereditary estate"
cite free888_text : civil.art888 at 2018-08-17 says "The latter may freely dispose of the remaining half, subject to the rights of illegitimate children and of the surviving spouse"

/-- Art. 889: the ascendants' legitime is one-half. -/
private def asc889 : Frac := ⟨1, 2⟩
cite asc889_text : civil.art889 at 2018-08-17 says "The legitime of legitimate parents or ascendants consists of one-half of the hereditary estates of their children and descendants."

/-- Art. 892 par. 1: the spouse with one legitimate child takes one-fourth. -/
private def spouse892 : Frac := ⟨1, 4⟩
cite spouse892_one : civil.art892 at 2018-08-17 says "If only one legitimate child or descendant of the deceased survives, the widow or widower shall be entitled to one-fourth of the hereditary estate."
cite spouse892_many : civil.art892 at 2018-08-17 says "If there are two or more legitimate children or descendants, the surviving spouse shall be entitled to a portion equal to the legitime of each of the legitimate children or descendants."
cite spouse892_free : civil.art892 at 2018-08-17 says "In both cases, the legitime of the surviving spouse shall be taken from the portion that can be freely disposed of by the testator."

/-- Art. 893: the spouse with ascendants takes one-fourth. -/
private def spouse893 : Frac := ⟨1, 4⟩
cite spouse893_text : civil.art893 at 2018-08-17 says "If the testator leaves no legitimate descendants, but leaves legitimate ascendants, the surviving spouse shall have a right to one-fourth of the hereditary estate."

/-- Art. 894: the spouse with illegitimate children takes one-third. -/
private def spouse894 : Frac := ⟨1, 3⟩
/-- Art. 894: the illegitimate children with the spouse take another third. -/
private def illegit894 : Frac := ⟨1, 3⟩
cite thirds894_text : civil.art894 at 2018-08-17 says "If the testator leaves illegitimate children, the surviving spouse shall be entitled to one-third of the hereditary estate of the deceased and the illegitimate children to another third."

/-- Art. 895 par. 1: each natural child takes one-half of a legitimate child's legitime. -/
private def natural895 : Frac := ⟨1, 2⟩
cite natural895_text : civil.art895 at 2018-08-17 says "The legitime of each of the acknowledged natural children and each of the natural children by legal fiction shall consist of one-half of the legitime of each of the legitimate children or descendants."

/-- Art. 895 par. 2: each other illegitimate child takes four-fifths of a natural child's. -/
private def spurious895 : Frac := ⟨4, 5⟩
cite spurious895_text : civil.art895 at 2018-08-17 says "shall be equal in every case to four-fifths of the legitime of an acknowledged natural child."
cite cut895_text : civil.art895 at 2018-08-17 says "provided that in no case shall the total legitime of such illegitimate children exceed that free portion, and that the legitime of the surviving spouse must first be fully satisfied."

/-- Art. 896: the illegitimate children with ascendants take one-fourth. -/
private def illegit896 : Frac := ⟨1, 4⟩
cite illegit896_text : civil.art896 at 2018-08-17 says "Illegitimate children who may survive with legitimate parents or ascendants of the deceased shall be entitled to one-fourth of the hereditary estate"

cite spouse897_text : civil.art897 at 2018-08-17 says "such surviving spouse shall be entitled to a portion equal to the legitime of each of the legitimate children"
cite spouse898_text : civil.art898 at 2018-08-17 says "the share of the surviving spouse shall be the same as that provided in the preceding article."

/-- Art. 899: the spouse with ascendants and illegitimate children takes one-eighth. -/
private def spouse899 : Frac := ⟨1, 8⟩
/-- Art. 899: the illegitimate children with ascendants and the spouse take one-fourth. -/
private def illegit899 : Frac := ⟨1, 4⟩
cite spouse899_text : civil.art899 at 2018-08-17 says "such surviving spouse shall be entitled to one-eighth of the hereditary estate of the deceased"
cite illegit899_text : civil.art899 at 2018-08-17 says "the illegitimate children shall be entitled to one-fourth of the estate which shall be taken also from the disposable portion."

/-- Art. 900 par. 1: the spouse alone takes one-half. -/
private def spouse900 : Frac := ⟨1, 2⟩
cite spouse900_text : civil.art900 at 2018-08-17 says "If the only survivor is the widow or widower, she or he shall be entitled to one-half of the hereditary estate of the deceased spouse"

/-- Art. 901: the illegitimate children alone take one-half. -/
private def illegit901 : Frac := ⟨1, 2⟩
cite illegit901_text : civil.art901 at 2018-08-17 says "When the testator dies leaving illegitimate children and no other compulsory heirs, such illegitimate children shall have a right to one-half of the hereditary estate of the deceased."

/-! ## The function -/

/-- Ascendants take only in default of legitimate children (Art. 887 (2)). -/
private def ascTake (s : Survivors) : Bool := s.ascendants && s.legit == 0

private def hasIllegit (s : Survivors) : Bool := s.natural + s.spurious != 0

/-- Each legitimate child: Art. 888's half, split equally. -/
private def eachLegitOf (s : Survivors) : Frac := per legit888 s.legit

/-- The spouse: Arts. 892, 893, 894, 897, 898, 899, 900. -/
private def spouseOf (s : Survivors) : Frac :=
  if !s.spouse then zero
  else if s.legit = 1 then spouse892
  else if s.legit ≠ 0 then eachLegitOf s          -- 892 par. 2, 897, 898
  else if s.ascendants then (if hasIllegit s then spouse899 else spouse893)
  else if hasIllegit s then spouse894 else spouse900

/-- Natural children's shares before any cut: with legitimate children, Art. 895 par. 1;
without, each natural child's part of the class total, by Art. 895 par. 2's ratio. -/
private def naturalUncut (s : Survivors) : Frac :=
  if s.legit ≠ 0 then mul (eachLegitOf s) natural895
  else
    let pool := if s.ascendants then (if s.spouse then illegit899 else illegit896)
                else if s.spouse then illegit894 else illegit901
    -- heads, counting each spurious child as four-fifths of a natural child
    div pool (add ⟨s.natural, 1⟩ (times s.spurious spurious895))

/-- The illegitimate children's total before any cut. -/
private def illegitUncut (s : Survivors) : Frac :=
  add (times s.natural (naturalUncut s)) (times s.spurious (mul (naturalUncut s) spurious895))

/-- What is left of the free portion after the spouse (Art. 895 par. 3, with Art. 888 par. 2). -/
private def available (s : Survivors) : Frac := sub (sub one legit888) (spouseOf s)

/-- Art. 895 par. 3 cuts: legitimate children survive, and the illegitimate children's total
exceeds the free portion left after the spouse. -/
private def cut (s : Survivors) : Bool := s.legit ≠ 0 && !decide (illegitUncut s ≤ available s)

/-- Each natural child, after any cut. -/
private def naturalOf (s : Survivors) : Frac :=
  if s.natural = 0 then zero
  else if cut s then mul (naturalUncut s) (div (available s) (illegitUncut s))
  else naturalUncut s

/-- Each other illegitimate child, after any cut. -/
private def spuriousOf (s : Survivors) : Frac :=
  if s.spurious = 0 then zero
  else if cut s then mul (mul (naturalUncut s) spurious895) (div (available s) (illegitUncut s))
  else mul (naturalUncut s) spurious895

private def ascOf (s : Survivors) : Frac := if ascTake s then asc889 else zero

/-- The articles used, in ascending order. -/
private def articlesOf (s : Survivors) : List String :=
  let il := hasIllegit s
  let both := s.natural != 0 && s.spurious != 0
  (if s.ascendants && s.legit ≠ 0 then ["887"] else []) ++
  (if s.legit ≠ 0 then ["888"] else []) ++
  (if ascTake s then ["889"] else []) ++
  (if s.spouse && s.legit ≠ 0 then ["892"] else []) ++
  (if s.spouse && ascTake s && !il then ["893"] else []) ++
  (if s.spouse && s.legit = 0 && !s.ascendants && il then ["894"] else []) ++
  (if il && (s.legit ≠ 0 || both) then ["895"] else []) ++
  (if ascTake s && il && !s.spouse then ["896"] else []) ++
  (if s.spouse && s.legit ≥ 2 && s.natural != 0 then ["897"] else []) ++
  (if s.spouse && s.legit ≥ 2 && s.spurious != 0 then ["898"] else []) ++
  (if s.spouse && ascTake s && il then ["899"] else []) ++
  (if s.spouse && s.legit = 0 && !s.ascendants && !il then ["900"] else []) ++
  (if !s.spouse && s.legit = 0 && !s.ascendants && il then ["901"] else [])

/-- The legitimes of all heirs together. -/
private def totalOf (s : Survivors) : Frac :=
  add (add (add (add (times s.legit (eachLegitOf s)) (ascOf s)) (spouseOf s))
    (times s.natural (naturalOf s))) (times s.spurious (spuriousOf s))

/-- The legitimes of a legitimate decedent's compulsory heirs under Arts. 887 to 901. -/
def legitimes (s : Survivors) : Legitimes where
  eachLegit    := eachLegitOf s
  ascendants   := ascOf s
  spouse       := spouseOf s
  eachNatural  := naturalOf s
  eachSpurious := spuriousOf s
  free         := sub one (totalOf s)
  reduced      := cut s
  articles     := articlesOf s

/-! ## Properties -/

/-- The legitimes of every heir in `l` together, with the head counts of `s`:
`legit × eachLegit + ascendants + spouse + natural × eachNatural + spurious × eachSpurious`. -/
def total (s : Survivors) (l : Legitimes) : Frac :=
  add (add (add (add (times s.legit l.eachLegit) l.ascendants) l.spouse)
    (times s.natural l.eachNatural)) (times s.spurious l.eachSpurious)

/-- `f k` for every `k ≤ n`. -/
private def upTo (n : Nat) (f : Nat → Bool) : Bool :=
  match n with
  | 0 => f 0
  | n + 1 => f (n + 1) && upTo n f

private theorem upTo_spec : ∀ {n : Nat} {f : Nat → Bool}, upTo n f = true → ∀ k ≤ n, f k = true
  | 0, f, h, k, hk => by
    have : k = 0 := by omega
    subst this; simpa [upTo] using h
  | n + 1, f, h, k, hk => by
    simp only [upTo, Bool.and_eq_true] at h
    by_cases hk' : k = n + 1
    · subst hk'; exact h.1
    · exact upTo_spec h.2 k (by omega)

/-- `p` holds for every `Survivors` with legitimate-children count `l` and at most `n` natural
and other illegitimate children. One row of `everyUpTo`: a row is checked by its own theorem,
so the kernel frees its caches between rows. -/
private def row (n : Nat) (p : Survivors → Bool) (l : Nat) : Bool :=
  upTo n fun a => upTo n fun b =>
    p ⟨l, true, true, a, b⟩ && p ⟨l, true, false, a, b⟩ &&
    p ⟨l, false, true, a, b⟩ && p ⟨l, false, false, a, b⟩

/-- `p` holds for every `Survivors` with at most `n` heads in each counted class. -/
private def everyUpTo (n : Nat) (p : Survivors → Bool) : Bool :=
  upTo n (row n p)

private theorem upTo_of_all {n : Nat} {f : Nat → Bool} (h : ∀ k ≤ n, f k = true) :
    upTo n f = true := by
  induction n with
  | zero => simpa [upTo] using h 0 (Nat.le_refl 0)
  | succ n ih =>
    simp only [upTo, Bool.and_eq_true]
    exact ⟨h (n + 1) (Nat.le_refl _), ih fun k hk => h k (by omega)⟩

private theorem everyUpTo_spec {n : Nat} {p : Survivors → Bool} (h : everyUpTo n p = true)
    (s : Survivors) (hl : s.legit ≤ n) (ha : s.natural ≤ n) (hb : s.spurious ≤ n) :
    p s = true := by
  have h1 := upTo_spec h s.legit hl
  have h2 := upTo_spec h1 s.natural ha
  have h3 := upTo_spec h2 s.spurious hb
  cases s with
  | mk l asc sp a b =>
    simp only [Bool.and_eq_true] at h3
    cases asc <;> cases sp <;> simp_all

private theorem total_le_one_0 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 0 = true := by
  decide +kernel

private theorem total_le_one_1 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 1 = true := by
  decide +kernel

private theorem total_le_one_2 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 2 = true := by
  decide +kernel

private theorem total_le_one_3 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 3 = true := by
  decide +kernel

private theorem total_le_one_4 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 4 = true := by
  decide +kernel

private theorem total_le_one_5 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 5 = true := by
  decide +kernel

private theorem total_le_one_6 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 6 = true := by
  decide +kernel

private theorem total_le_one_7 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 7 = true := by
  decide +kernel

private theorem total_le_one_8 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 8 = true := by
  decide +kernel

private theorem total_le_one_9 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 9 = true := by
  decide +kernel

private theorem total_le_one_10 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 10 = true := by
  decide +kernel

private theorem total_le_one_11 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 11 = true := by
  decide +kernel

private theorem total_le_one_12 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 12 = true := by
  decide +kernel

private theorem total_le_one_13 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 13 = true := by
  decide +kernel

private theorem total_le_one_14 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 14 = true := by
  decide +kernel

private theorem total_le_one_15 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 15 = true := by
  decide +kernel

private theorem total_le_one_16 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 16 = true := by
  decide +kernel

private theorem total_le_one_17 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 17 = true := by
  decide +kernel

private theorem total_le_one_18 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 18 = true := by
  decide +kernel

private theorem total_le_one_19 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 19 = true := by
  decide +kernel

private theorem total_le_one_20 : row 20 (fun s => decide (total s (legitimes s) ≤ one)) 20 = true := by
  decide +kernel

private theorem total_le_one_check : everyUpTo 20 (fun s => decide (total s (legitimes s) ≤ one)) = true :=
  upTo_of_all fun l hl => by
    have hc : l = 0 ∨ l = 1 ∨ l = 2 ∨ l = 3 ∨ l = 4 ∨ l = 5 ∨ l = 6 ∨ l = 7 ∨ l = 8 ∨ l = 9 ∨ l = 10 ∨ l = 11 ∨ l = 12 ∨ l = 13 ∨ l = 14 ∨ l = 15 ∨ l = 16 ∨ l = 17 ∨ l = 18 ∨ l = 19 ∨ l = 20 := by omega
    rcases hc with h0 | h1 | h2 | h3 | h4 | h5 | h6 | h7 | h8 | h9 | h10 | h11 | h12 | h13 | h14 | h15 | h16 | h17 | h18 | h19 | h20
    · subst h0; exact total_le_one_0
    · subst h1; exact total_le_one_1
    · subst h2; exact total_le_one_2
    · subst h3; exact total_le_one_3
    · subst h4; exact total_le_one_4
    · subst h5; exact total_le_one_5
    · subst h6; exact total_le_one_6
    · subst h7; exact total_le_one_7
    · subst h8; exact total_le_one_8
    · subst h9; exact total_le_one_9
    · subst h10; exact total_le_one_10
    · subst h11; exact total_le_one_11
    · subst h12; exact total_le_one_12
    · subst h13; exact total_le_one_13
    · subst h14; exact total_le_one_14
    · subst h15; exact total_le_one_15
    · subst h16; exact total_le_one_16
    · subst h17; exact total_le_one_17
    · subst h18; exact total_le_one_18
    · subst h19; exact total_le_one_19
    · subst h20; exact total_le_one_20

/-- The legitimes of all heirs never exceed the whole estate, so `free` is never cut at zero.
Bound: proved for every combination with up to 20 legitimate, 20 natural and 20 other
illegitimate children, with and without ascendants and spouse (`decide +kernel`). -/
theorem total_le_one (s : Survivors)
    (hl : s.legit ≤ 20) (hn : s.natural ≤ 20) (hs : s.spurious ≤ 20) :
    total s (legitimes s) ≤ ⟨1, 1⟩ :=
  of_decide_eq_true (everyUpTo_spec total_le_one_check s hl hn hs)

private theorem cut_fills_free_0 : row 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) 0 = true := by
  decide +kernel

private theorem cut_fills_free_1 : row 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) 1 = true := by
  decide +kernel

private theorem cut_fills_free_2 : row 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) 2 = true := by
  decide +kernel

private theorem cut_fills_free_3 : row 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) 3 = true := by
  decide +kernel

private theorem cut_fills_free_4 : row 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) 4 = true := by
  decide +kernel

private theorem cut_fills_free_5 : row 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) 5 = true := by
  decide +kernel

private theorem cut_fills_free_6 : row 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) 6 = true := by
  decide +kernel

private theorem cut_fills_free_7 : row 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) 7 = true := by
  decide +kernel

private theorem cut_fills_free_8 : row 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) 8 = true := by
  decide +kernel

private theorem cut_fills_free_9 : row 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) 9 = true := by
  decide +kernel

private theorem cut_fills_free_10 : row 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) 10 = true := by
  decide +kernel

private theorem cut_fills_free_check : everyUpTo 10 (fun s => !(legitimes s).reduced ||
      decide (total s { legitimes s with eachLegit := zero, ascendants := zero } ≈ ⟨1, 2⟩)) = true :=
  upTo_of_all fun l hl => by
    have hc : l = 0 ∨ l = 1 ∨ l = 2 ∨ l = 3 ∨ l = 4 ∨ l = 5 ∨ l = 6 ∨ l = 7 ∨ l = 8 ∨ l = 9 ∨ l = 10 := by omega
    rcases hc with h0 | h1 | h2 | h3 | h4 | h5 | h6 | h7 | h8 | h9 | h10
    · subst h0; exact cut_fills_free_0
    · subst h1; exact cut_fills_free_1
    · subst h2; exact cut_fills_free_2
    · subst h3; exact cut_fills_free_3
    · subst h4; exact cut_fills_free_4
    · subst h5; exact cut_fills_free_5
    · subst h6; exact cut_fills_free_6
    · subst h7; exact cut_fills_free_7
    · subst h8; exact cut_fills_free_8
    · subst h9; exact cut_fills_free_9
    · subst h10; exact cut_fills_free_10

/-- When Art. 895 par. 3 cuts, the illegitimate children's total is exactly what is free after
the spouse: spouse + illegitimate children = 1/2 (the free half of Art. 888 par. 2).
Bound: up to 10 per class (`decide +kernel`). A bound of 20 together with `total_le_one`
made the module build too slow. -/
theorem cut_fills_free (s : Survivors)
    (hl : s.legit ≤ 10) (hn : s.natural ≤ 10) (hs : s.spurious ≤ 10)
    (h : (legitimes s).reduced = true) :
    total s { legitimes s with eachLegit := ⟨0, 1⟩, ascendants := ⟨0, 1⟩ } ≈ ⟨1, 2⟩ := by
  have hb := everyUpTo_spec cut_fills_free_check s hl hn hs
  simp only [h, Bool.not_true, Bool.false_or, decide_eq_true_eq] at hb
  exact hb

private theorem sub_add_of_le (t : Frac) (h : t ≤ one) : add (sub one t) t ≈ one := by
  have h1 : t.num * 1 ≤ 1 * t.den := h
  have h' : t.num ≤ t.den := by omega
  show ((1 * t.den - t.num * 1) * t.den + t.num * (1 * t.den)) * 1 = 1 * (1 * t.den * t.den)
  simp only [Nat.one_mul, Nat.mul_one]
  rw [← Nat.add_mul, Nat.sub_add_cancel h']

/-- `free` is one minus the legitimes of all heirs: `free + total = 1` exactly, written out by
cross-multiplication. Bound: the same as `total_le_one`, from which it follows. -/
theorem free_eq (s : Survivors)
    (hl : s.legit ≤ 20) (hn : s.natural ≤ 20) (hs : s.spurious ≤ 20) :
    (legitimes s).free.num * (total s (legitimes s)).den +
      (total s (legitimes s)).num * (legitimes s).free.den =
    (legitimes s).free.den * (total s (legitimes s)).den := by
  have h := sub_add_of_le _ (total_le_one s hl hn hs)
  have h2 : ((legitimes s).free.num * (total s (legitimes s)).den +
      (total s (legitimes s)).num * (legitimes s).free.den) * 1 =
      1 * ((legitimes s).free.den * (total s (legitimes s)).den) := h
  simpa only [Nat.mul_one, Nat.one_mul] using h2

/-- When Art. 895 par. 3 cuts, the spouse's legitime is what it would be with no illegitimate
child at all ("the legitime of the surviving spouse must first be fully satisfied").
Bound: none, proved for all counts. -/
theorem spouse_first (s : Survivors) (h : (legitimes s).reduced = true) :
    (legitimes s).spouse = (legitimes { s with natural := 0, spurious := 0 }).spouse := by
  have hl : s.legit ≠ 0 := by
    simp only [legitimes, cut, Bool.and_eq_true, ne_eq, decide_eq_true_eq] at h
    exact h.1
  simp [legitimes, spouseOf, eachLegitOf, hl]

/-- Without a cut, each natural child gets exactly one-half of a legitimate child's legitime
(Art. 895 par. 1), and each other illegitimate child four-fifths of that (Art. 895 par. 2).
Bound: none, proved for all counts. -/
theorem natural_vs_legit (s : Survivors) (hl : s.legit ≠ 0)
    (h : (legitimes s).reduced = false) :
    (s.natural ≠ 0 → (legitimes s).eachNatural ≈
        ⟨(legitimes s).eachLegit.num, 2 * (legitimes s).eachLegit.den⟩) ∧
    (s.spurious ≠ 0 → (legitimes s).eachSpurious ≈
        ⟨4 * (legitimes s).eachLegit.num, 5 * (2 * (legitimes s).eachLegit.den)⟩) := by
  have hc : cut s = false := h
  refine ⟨fun hn => ?_, fun hs => ?_⟩
  · simp [legitimes, naturalOf, hn, hc, naturalUncut, hl, eachLegitOf, per, mul, natural895,
      legit888, HasEquiv.Equiv, instHasEquivFrac]
    omega
  · simp [legitimes, spuriousOf, hs, hc, naturalUncut, hl, eachLegitOf, per, mul, natural895,
      spurious895, legit888, HasEquiv.Equiv, instHasEquivFrac]
    omega

/-- Whenever natural and other illegitimate children both survive, each other illegitimate
child gets four-fifths of each natural child's legitime (Art. 895 par. 2, "in every case"):
with or without legitimate children, with or without the cut of par. 3.
Bound: none, proved for all counts. -/
theorem spurious_vs_natural (s : Survivors) (hn : s.natural ≠ 0) (hs : s.spurious ≠ 0) :
    (legitimes s).eachSpurious ≈
      ⟨4 * (legitimes s).eachNatural.num, 5 * (legitimes s).eachNatural.den⟩ := by
  simp only [legitimes, naturalOf, spuriousOf, hn, hs, ite_false]
  show _ = _
  split <;> simp only [mul, spurious895] <;> ac_rfl

end PhLaw.Civil.Legitime
