import PhLaw.Const

/-!
# Spent and transitory provisions of the 1987 Constitution

The model sorts the provisions with a date, a period or a one-time rule into `spent`,
`partly-spent` and `live`, judged from the wording alone, against a fixed date, and counts the
words of the spent text. Choices:

* The "as of" date is the constant `asOf`, 2026-12-13, as a `Date` (`YYYYMMDD`). Only its year,
  `asOfYear`, is used. A rule is spent only when the latest year in which the text lets it
  operate (`Entry.endYear`) is before `asOfYear`.
* The text does not state the date of ratification. The model takes it to fall no later than
  `ratifiedByYear`, 1987. Basis: Art. XVIII Sec. 1 holds the first elections of Members of the
  Congress "under this Constitution" on the second Monday of May, 1987, and Sec. 27 gives effect
  "upon its ratification". Every period counted from ratification ends by `afterRatification`.
  A period in months is rounded up to whole years (six months is one year). So "one year" and
  "six months" end in 1988 and "five years" in 1992. A period that the text lets the Congress
  extend ("eighteen months", Art. XVIII Sec. 26) is not counted as ended: the extension is an
  event outside the text.
* "The first Congress" is taken to be the Congress of the Members first elected under Art.
  XVIII Sec. 1. Art. XVIII Sec. 2 says those Members "shall serve until noon of June 30, 1992".
  A duty on the first Congress ends in `firstTermsEndYear`, 1992.
* Sectoral seats (Art. VI Sec. 5(2)) last "three consecutive terms after the ratification". The
  first term ends in 1992 (Sec. 2). Each later House term is `houseTermYears`, three years (Art.
  VI Sec. 7). So the third term ends in `sectoralEndYear`, 1998. The model does not model
  early dissolution or a different start date, and Art. VI Sec. 7 lets law change the day a term
  begins.
* A section with no date, no period and no one-time act dated by the text is `live`. So is a
  section whose end is an event the text does not date ("until the Congress provides otherwise",
  "at the earliest possible time", "first appointed"). Events outside the text, such as a law
  passed or an election held, are not used.
* `partly-spent` is a section with a spent part and a rule that stays. The spent part is not
  counted as spent words. The words of a `partly-spent` section are counted apart.
* A word is a maximal run of bytes other than space (32) and line feed (10). The Constitution
  text has no other whitespace byte (checked by `tests/test_const_sunsets.py`). The count runs
  on the stored bytes of the `Text`, one byte per step.
* The whole Constitution is `allProvisions`, the 311 provisions registered by the generated
  parts. A test checks the list against `data/const/text.json`.
* Headings are not counted. The provisions have empty headings.
-/

namespace PhLaw.Const.Sunsets
open PhLaw

/-! ## Dates -/

/-- The "as of" date, `YYYYMMDD`. -/
def asOf : Date := 20261213

/-- The year of `asOf`. -/
def asOfYear : Nat := asOf / 10000

/-- Ratification fell no later than this year (see the module docstring). -/
def ratifiedByYear : Nat := 1987

/-- A period of `years` whole years counted from ratification ends no later than this year. -/
def afterRatification (years : Nat) : Nat := ratifiedByYear + years

/-- The Members first elected serve until noon of June 30 of this year (Art. XVIII Sec. 2). -/
def firstTermsEndYear : Nat := 1992

/-- The term of a Member of the House, in years (Art. VI Sec. 7). -/
def houseTermYears : Nat := 3

/-- The Senators elected in 1992 who obtain the first twelve places serve six years (Art. XVIII
Sec. 2). -/
def longSenatorYears : Nat := 6

/-- The year the third term after ratification ends: the first term ends in
`firstTermsEndYear`, two House terms follow. -/
def sectoralEndYear : Nat := firstTermsEndYear + 2 * houseTermYears

theorem as_of_year : asOfYear = 2026 := by decide +kernel

theorem sectoral_end_year : sectoralEndYear = 1998 := by decide +kernel

theorem one_year_end : afterRatification 1 = 1988 := by decide +kernel

theorem five_years_end : afterRatification 5 = 1992 := by decide +kernel

/-! ## Words -/

/-- Words of the low `n` bytes of `v`, byte 0 first. `inw` says the byte before was in a word.
`acc` counts the words that began so far. -/
def wordsAux : Nat → Nat → Bool → Nat → Nat
  | 0, _, _, acc => acc
  | n + 1, v, inw, acc =>
    let b := v % 256
    let sp := b == 32 || b == 10
    wordsAux n (v / 256) (!sp) (if !sp && !inw then acc + 1 else acc)

/-- The byte is a space or a newline. -/
def isSp (v : Nat) : Bool := v % 256 == 32 || v % 256 == 10

/-! The kernel evaluates structural recursion through `brecOn`, which builds a large term for
each byte it passes, and it reads a long accumulator chain lazily, so one text of 28216 bytes
(`ordinance.sec1`) made the kernel hold 2 GB and, with `Nat.rec` alone, overflow its stack. The
words are counted below by `Nat.rec` directly, with no accumulator, and in blocks of 256 bytes
so no chain is longer than a block. The compiler cannot compile `Nat.rec`, so `wordsAux` is the
code `implemented_by` points to. `wordsRec_eq` proves the two equal. -/

/-- Words that begin in the low `n` bytes of `v`; `inw` says the byte before was in a word. -/
noncomputable def cnt (n : Nat) : Nat → Bool → Nat :=
  Nat.rec (motive := fun _ => Nat → Bool → Nat)
    (fun _ _ => 0)
    (fun _ ih v inw => (if !isSp v && !inw then 1 else 0) + ih (v / 256) (!isSp v))
    n

/-- Whether the byte before byte `a` of `v` was in a word. -/
def lastInw (a v : Nat) (inw : Bool) : Bool :=
  if a = 0 then inw else !isSp (v / 256 ^ (a - 1))

theorem cnt_zero (v : Nat) (inw : Bool) : cnt 0 v inw = 0 := rfl

theorem cnt_succ (n v : Nat) (inw : Bool) :
    cnt (n + 1) v inw = (if !isSp v && !inw then 1 else 0) + cnt n (v / 256) (!isSp v) := rfl

theorem cnt_add : ∀ (a b v : Nat) (inw : Bool),
    cnt (a + b) v inw = cnt a v inw + cnt b (v / 256 ^ a) (lastInw a v inw)
  | 0, b, v, inw => by simp [cnt_zero, lastInw]
  | a + 1, b, v, inw => by
    have h : a + 1 + b = (a + b) + 1 := by omega
    rw [h, cnt_succ, cnt_add a b (v / 256) (!isSp v), cnt_succ]
    have e1 : v / 256 / 256 ^ a = v / 256 ^ (a + 1) := by
      rw [Nat.div_div_eq_div_mul, Nat.pow_succ, Nat.mul_comm]
    have e2 : lastInw a (v / 256) (!isSp v) = lastInw (a + 1) v inw := by
      cases a with
      | zero => simp [lastInw]
      | succ a =>
        simp only [lastInw, Nat.succ_ne_zero, ite_false, Nat.add_sub_cancel]
        rw [Nat.div_div_eq_div_mul, Nat.pow_succ, Nat.mul_comm]
    rw [e1, e2, Nat.add_assoc]

/-- Only the low `n` bytes matter, so a block counts on its own 256 bytes and never copies the
whole text. -/
theorem cnt_mod : ∀ (n m v : Nat) (inw : Bool), n ≤ m → cnt n (v % 256 ^ m) inw = cnt n v inw
  | 0, _, _, _, _ => rfl
  | n + 1, m + 1, v, inw, h => by
    have e1 : v % 256 ^ (m + 1) % 256 = v % 256 := by
      apply Nat.mod_mod_of_dvd
      exact ⟨256 ^ m, by rw [Nat.pow_succ, Nat.mul_comm]⟩
    have e2 : isSp (v % 256 ^ (m + 1)) = isSp v := by simp only [isSp, e1]
    have e3 : v % 256 ^ (m + 1) / 256 = v / 256 % 256 ^ m := by
      rw [Nat.pow_succ, Nat.mul_comm]
      exact Nat.mod_mul_right_div_self v 256 (256 ^ m)
    rw [cnt_succ, cnt_succ, e2, e3, cnt_mod n m (v / 256) (!isSp v) (by omega)]

/-- Words of `q` blocks of 256 bytes. -/
noncomputable def blocks (q : Nat) : Nat → Bool → Nat :=
  Nat.rec (motive := fun _ => Nat → Bool → Nat)
    (fun _ _ => 0)
    (fun _ ih v inw => cnt 256 (v % 256 ^ 256) inw + ih (v / 256 ^ 256) (lastInw 256 v inw))
    q

theorem blocks_eq : ∀ (q v : Nat) (inw : Bool), blocks q v inw = cnt (256 * q) v inw
  | 0, v, inw => by rw [Nat.mul_zero, cnt_zero]; rfl
  | q + 1, v, inw => by
    have h : 256 * (q + 1) = 256 + 256 * q := by omega
    rw [h, cnt_add, ← blocks_eq q]
    show cnt 256 (v % 256 ^ 256) inw + _ = _
    rw [cnt_mod 256 256 v inw (Nat.le_refl _)]
    rfl

/-- The words of the low `n` bytes of `v`, with no byte before. -/
noncomputable def wordsRec (n v : Nat) : Nat :=
  blocks (n / 256) v false +
    cnt (n % 256) (v / 256 ^ (256 * (n / 256)) % 256 ^ 256) (lastInw (256 * (n / 256)) v false)

/-- The code of `wordsRec`. -/
def wordsImpl (n v : Nat) : Nat := wordsAux n v false 0

theorem wordsAux_eq_cnt : ∀ (n v : Nat) (inw : Bool) (acc : Nat),
    wordsAux n v inw acc = acc + cnt n v inw
  | 0, v, inw, acc => by rw [cnt_zero]; rfl
  | n + 1, v, inw, acc => by
    rw [cnt_succ]
    show wordsAux n (v / 256) (!isSp v) (if !isSp v && !inw then acc + 1 else acc) = _
    rw [wordsAux_eq_cnt]
    by_cases h : (!isSp v && !inw) = true <;> simp [h] <;> omega

theorem wordsRec_eq (n v : Nat) : wordsRec n v = wordsImpl n v := by
  unfold wordsRec wordsImpl
  rw [wordsAux_eq_cnt, blocks_eq, cnt_mod _ 256 _ _ (by omega), ← cnt_add, Nat.zero_add]
  congr 1
  omega

attribute [implemented_by wordsImpl] wordsRec

/-- The number of words of a text. -/
def wordCount (t : Text) : Nat := wordsRec t.len t.val

theorem word_count_empty : wordCount (text! "") = 0 := by decide +kernel

theorem word_count_example : wordCount (text! "  one two\nthree  four ") = 4 := by decide +kernel

theorem word_count_blank_run : wordCount (text! " \n \n ") = 0 := by decide +kernel

/-! ## The classification -/

inductive Status where
  | spent
  | partlySpent
  | live
  deriving DecidableEq, Repr

/-- A classified provision. `endYear` is the latest year in which the spent rule, or the spent
part, can operate. It is `none` for a live provision. -/
structure Entry where
  prov : Provision
  status : Status
  endYear : Option Nat

/-- The entry is consistent with `asOfYear`: a live entry has no end year, any other entry has one
before `asOfYear`. -/
def endsOk (e : Entry) : Bool :=
  match e.status, e.endYear with
  | .live, none => true
  | .live, some _ => false
  | _, none => false
  | _, some y => decide (y < asOfYear)

/-- Entries with the given status. -/
def withStatus (s : Status) (es : List Entry) : List Entry := es.filter (·.status == s)

/-- The words of the provisions of the entries. -/
def entryWords (es : List Entry) : Nat := es.foldl (fun a e => a + wordCount e.prov.text) 0

/-- The words of a list of provisions. -/
def provWords (ps : List Provision) : Nat := ps.foldl (fun a p => a + wordCount p.text) 0

/-- Every provision of the Constitution, in order. -/
def allProvisions : List Provision := [
  PhLaw.const.preamble,
  PhLaw.const.art1.sec1,
  PhLaw.const.art2.sec1,
  PhLaw.const.art2.sec2,
  PhLaw.const.art2.sec3,
  PhLaw.const.art2.sec4,
  PhLaw.const.art2.sec5,
  PhLaw.const.art2.sec6,
  PhLaw.const.art2.sec7,
  PhLaw.const.art2.sec8,
  PhLaw.const.art2.sec9,
  PhLaw.const.art2.sec10,
  PhLaw.const.art2.sec11,
  PhLaw.const.art2.sec12,
  PhLaw.const.art2.sec13,
  PhLaw.const.art2.sec14,
  PhLaw.const.art2.sec15,
  PhLaw.const.art2.sec16,
  PhLaw.const.art2.sec17,
  PhLaw.const.art2.sec18,
  PhLaw.const.art2.sec19,
  PhLaw.const.art2.sec20,
  PhLaw.const.art2.sec21,
  PhLaw.const.art2.sec22,
  PhLaw.const.art2.sec23,
  PhLaw.const.art2.sec24,
  PhLaw.const.art2.sec25,
  PhLaw.const.art2.sec26,
  PhLaw.const.art2.sec27,
  PhLaw.const.art2.sec28,
  PhLaw.const.art3.sec1,
  PhLaw.const.art3.sec2,
  PhLaw.const.art3.sec3,
  PhLaw.const.art3.sec4,
  PhLaw.const.art3.sec5,
  PhLaw.const.art3.sec6,
  PhLaw.const.art3.sec7,
  PhLaw.const.art3.sec8,
  PhLaw.const.art3.sec9,
  PhLaw.const.art3.sec10,
  PhLaw.const.art3.sec11,
  PhLaw.const.art3.sec12,
  PhLaw.const.art3.sec13,
  PhLaw.const.art3.sec14,
  PhLaw.const.art3.sec15,
  PhLaw.const.art3.sec16,
  PhLaw.const.art3.sec17,
  PhLaw.const.art3.sec18,
  PhLaw.const.art3.sec19,
  PhLaw.const.art3.sec20,
  PhLaw.const.art3.sec21,
  PhLaw.const.art3.sec22,
  PhLaw.const.art4.sec1,
  PhLaw.const.art4.sec2,
  PhLaw.const.art4.sec3,
  PhLaw.const.art4.sec4,
  PhLaw.const.art4.sec5,
  PhLaw.const.art5.sec1,
  PhLaw.const.art5.sec2,
  PhLaw.const.art6.sec1,
  PhLaw.const.art6.sec2,
  PhLaw.const.art6.sec3,
  PhLaw.const.art6.sec4,
  PhLaw.const.art6.sec5,
  PhLaw.const.art6.sec6,
  PhLaw.const.art6.sec7,
  PhLaw.const.art6.sec8,
  PhLaw.const.art6.sec9,
  PhLaw.const.art6.sec10,
  PhLaw.const.art6.sec11,
  PhLaw.const.art6.sec12,
  PhLaw.const.art6.sec13,
  PhLaw.const.art6.sec14,
  PhLaw.const.art6.sec15,
  PhLaw.const.art6.sec16,
  PhLaw.const.art6.sec17,
  PhLaw.const.art6.sec18,
  PhLaw.const.art6.sec19,
  PhLaw.const.art6.sec20,
  PhLaw.const.art6.sec21,
  PhLaw.const.art6.sec22,
  PhLaw.const.art6.sec23,
  PhLaw.const.art6.sec24,
  PhLaw.const.art6.sec25,
  PhLaw.const.art6.sec26,
  PhLaw.const.art6.sec27,
  PhLaw.const.art6.sec28,
  PhLaw.const.art6.sec29,
  PhLaw.const.art6.sec30,
  PhLaw.const.art6.sec31,
  PhLaw.const.art6.sec32,
  PhLaw.const.art7.sec1,
  PhLaw.const.art7.sec2,
  PhLaw.const.art7.sec3,
  PhLaw.const.art7.sec4,
  PhLaw.const.art7.sec5,
  PhLaw.const.art7.sec6,
  PhLaw.const.art7.sec7,
  PhLaw.const.art7.sec8,
  PhLaw.const.art7.sec9,
  PhLaw.const.art7.sec10,
  PhLaw.const.art7.sec11,
  PhLaw.const.art7.sec12,
  PhLaw.const.art7.sec13,
  PhLaw.const.art7.sec14,
  PhLaw.const.art7.sec15,
  PhLaw.const.art7.sec16,
  PhLaw.const.art7.sec17,
  PhLaw.const.art7.sec18,
  PhLaw.const.art7.sec19,
  PhLaw.const.art7.sec20,
  PhLaw.const.art7.sec21,
  PhLaw.const.art7.sec22,
  PhLaw.const.art7.sec23,
  PhLaw.const.art8.sec1,
  PhLaw.const.art8.sec2,
  PhLaw.const.art8.sec3,
  PhLaw.const.art8.sec4,
  PhLaw.const.art8.sec5,
  PhLaw.const.art8.sec6,
  PhLaw.const.art8.sec7,
  PhLaw.const.art8.sec8,
  PhLaw.const.art8.sec9,
  PhLaw.const.art8.sec10,
  PhLaw.const.art8.sec11,
  PhLaw.const.art8.sec12,
  PhLaw.const.art8.sec13,
  PhLaw.const.art8.sec14,
  PhLaw.const.art8.sec15,
  PhLaw.const.art8.sec16,
  PhLaw.const.art9A.sec1,
  PhLaw.const.art9A.sec2,
  PhLaw.const.art9A.sec3,
  PhLaw.const.art9A.sec4,
  PhLaw.const.art9A.sec5,
  PhLaw.const.art9A.sec6,
  PhLaw.const.art9A.sec7,
  PhLaw.const.art9A.sec8,
  PhLaw.const.art9B.sec1,
  PhLaw.const.art9B.sec2,
  PhLaw.const.art9B.sec3,
  PhLaw.const.art9B.sec4,
  PhLaw.const.art9B.sec5,
  PhLaw.const.art9B.sec6,
  PhLaw.const.art9B.sec7,
  PhLaw.const.art9B.sec8,
  PhLaw.const.art9C.sec1,
  PhLaw.const.art9C.sec2,
  PhLaw.const.art9C.sec3,
  PhLaw.const.art9C.sec4,
  PhLaw.const.art9C.sec5,
  PhLaw.const.art9C.sec6,
  PhLaw.const.art9C.sec7,
  PhLaw.const.art9C.sec8,
  PhLaw.const.art9C.sec9,
  PhLaw.const.art9C.sec10,
  PhLaw.const.art9C.sec11,
  PhLaw.const.art9D.sec1,
  PhLaw.const.art9D.sec2,
  PhLaw.const.art9D.sec3,
  PhLaw.const.art9D.sec4,
  PhLaw.const.art10.sec1,
  PhLaw.const.art10.sec2,
  PhLaw.const.art10.sec3,
  PhLaw.const.art10.sec4,
  PhLaw.const.art10.sec5,
  PhLaw.const.art10.sec6,
  PhLaw.const.art10.sec7,
  PhLaw.const.art10.sec8,
  PhLaw.const.art10.sec9,
  PhLaw.const.art10.sec10,
  PhLaw.const.art10.sec11,
  PhLaw.const.art10.sec12,
  PhLaw.const.art10.sec13,
  PhLaw.const.art10.sec14,
  PhLaw.const.art10.sec15,
  PhLaw.const.art10.sec16,
  PhLaw.const.art10.sec17,
  PhLaw.const.art10.sec18,
  PhLaw.const.art10.sec19,
  PhLaw.const.art10.sec20,
  PhLaw.const.art10.sec21,
  PhLaw.const.art11.sec1,
  PhLaw.const.art11.sec2,
  PhLaw.const.art11.sec3,
  PhLaw.const.art11.sec4,
  PhLaw.const.art11.sec5,
  PhLaw.const.art11.sec6,
  PhLaw.const.art11.sec7,
  PhLaw.const.art11.sec8,
  PhLaw.const.art11.sec9,
  PhLaw.const.art11.sec10,
  PhLaw.const.art11.sec11,
  PhLaw.const.art11.sec12,
  PhLaw.const.art11.sec13,
  PhLaw.const.art11.sec14,
  PhLaw.const.art11.sec15,
  PhLaw.const.art11.sec16,
  PhLaw.const.art11.sec17,
  PhLaw.const.art11.sec18,
  PhLaw.const.art12.sec1,
  PhLaw.const.art12.sec2,
  PhLaw.const.art12.sec3,
  PhLaw.const.art12.sec4,
  PhLaw.const.art12.sec5,
  PhLaw.const.art12.sec6,
  PhLaw.const.art12.sec7,
  PhLaw.const.art12.sec8,
  PhLaw.const.art12.sec9,
  PhLaw.const.art12.sec10,
  PhLaw.const.art12.sec11,
  PhLaw.const.art12.sec12,
  PhLaw.const.art12.sec13,
  PhLaw.const.art12.sec14,
  PhLaw.const.art12.sec15,
  PhLaw.const.art12.sec16,
  PhLaw.const.art12.sec17,
  PhLaw.const.art12.sec18,
  PhLaw.const.art12.sec19,
  PhLaw.const.art12.sec20,
  PhLaw.const.art12.sec21,
  PhLaw.const.art12.sec22,
  PhLaw.const.art13.sec1,
  PhLaw.const.art13.sec2,
  PhLaw.const.art13.sec3,
  PhLaw.const.art13.sec4,
  PhLaw.const.art13.sec5,
  PhLaw.const.art13.sec6,
  PhLaw.const.art13.sec7,
  PhLaw.const.art13.sec8,
  PhLaw.const.art13.sec9,
  PhLaw.const.art13.sec10,
  PhLaw.const.art13.sec11,
  PhLaw.const.art13.sec12,
  PhLaw.const.art13.sec13,
  PhLaw.const.art13.sec14,
  PhLaw.const.art13.sec15,
  PhLaw.const.art13.sec16,
  PhLaw.const.art13.sec17,
  PhLaw.const.art13.sec18,
  PhLaw.const.art13.sec19,
  PhLaw.const.art14.sec1,
  PhLaw.const.art14.sec2,
  PhLaw.const.art14.sec3,
  PhLaw.const.art14.sec4,
  PhLaw.const.art14.sec5,
  PhLaw.const.art14.sec6,
  PhLaw.const.art14.sec7,
  PhLaw.const.art14.sec8,
  PhLaw.const.art14.sec9,
  PhLaw.const.art14.sec10,
  PhLaw.const.art14.sec11,
  PhLaw.const.art14.sec12,
  PhLaw.const.art14.sec13,
  PhLaw.const.art14.sec14,
  PhLaw.const.art14.sec15,
  PhLaw.const.art14.sec16,
  PhLaw.const.art14.sec17,
  PhLaw.const.art14.sec18,
  PhLaw.const.art14.sec19,
  PhLaw.const.art15.sec1,
  PhLaw.const.art15.sec2,
  PhLaw.const.art15.sec3,
  PhLaw.const.art15.sec4,
  PhLaw.const.art16.sec1,
  PhLaw.const.art16.sec2,
  PhLaw.const.art16.sec3,
  PhLaw.const.art16.sec4,
  PhLaw.const.art16.sec5,
  PhLaw.const.art16.sec6,
  PhLaw.const.art16.sec7,
  PhLaw.const.art16.sec8,
  PhLaw.const.art16.sec9,
  PhLaw.const.art16.sec10,
  PhLaw.const.art16.sec11,
  PhLaw.const.art16.sec12,
  PhLaw.const.art17.sec1,
  PhLaw.const.art17.sec2,
  PhLaw.const.art17.sec3,
  PhLaw.const.art17.sec4,
  PhLaw.const.art18.sec1,
  PhLaw.const.art18.sec2,
  PhLaw.const.art18.sec3,
  PhLaw.const.art18.sec4,
  PhLaw.const.art18.sec5,
  PhLaw.const.art18.sec6,
  PhLaw.const.art18.sec7,
  PhLaw.const.art18.sec8,
  PhLaw.const.art18.sec9,
  PhLaw.const.art18.sec10,
  PhLaw.const.art18.sec11,
  PhLaw.const.art18.sec12,
  PhLaw.const.art18.sec13,
  PhLaw.const.art18.sec14,
  PhLaw.const.art18.sec15,
  PhLaw.const.art18.sec16,
  PhLaw.const.art18.sec17,
  PhLaw.const.art18.sec18,
  PhLaw.const.art18.sec19,
  PhLaw.const.art18.sec20,
  PhLaw.const.art18.sec21,
  PhLaw.const.art18.sec22,
  PhLaw.const.art18.sec23,
  PhLaw.const.art18.sec24,
  PhLaw.const.art18.sec25,
  PhLaw.const.art18.sec26,
  PhLaw.const.art18.sec27,
  PhLaw.const.ordinance.sec1,
  PhLaw.const.ordinance.sec2,
  PhLaw.const.ordinance.sec3,
  PhLaw.const.ordinance.sec4
]

/-- Art. XVIII, all 27 sections, in order. -/
def art18Entries : List Entry := [
  ⟨PhLaw.const.art18.sec1, .spent, some firstTermsEndYear⟩,
  ⟨PhLaw.const.art18.sec2, .spent, some (firstTermsEndYear + longSenatorYears)⟩,
  ⟨PhLaw.const.art18.sec3, .live, none⟩,
  ⟨PhLaw.const.art18.sec4, .live, none⟩,
  ⟨PhLaw.const.art18.sec5, .spent, some firstTermsEndYear⟩,
  ⟨PhLaw.const.art18.sec6, .live, none⟩,
  ⟨PhLaw.const.art18.sec7, .spent, some sectoralEndYear⟩,
  ⟨PhLaw.const.art18.sec8, .live, none⟩,
  ⟨PhLaw.const.art18.sec9, .live, none⟩,
  ⟨PhLaw.const.art18.sec10, .live, none⟩,
  ⟨PhLaw.const.art18.sec11, .live, none⟩,
  ⟨PhLaw.const.art18.sec12, .spent, some (afterRatification 1)⟩,
  ⟨PhLaw.const.art18.sec13, .live, none⟩,
  ⟨PhLaw.const.art18.sec14, .live, none⟩,
  ⟨PhLaw.const.art18.sec15, .spent, some (afterRatification 1)⟩,
  ⟨PhLaw.const.art18.sec16, .live, none⟩,
  ⟨PhLaw.const.art18.sec17, .live, none⟩,
  ⟨PhLaw.const.art18.sec18, .live, none⟩,
  ⟨PhLaw.const.art18.sec19, .live, none⟩,
  ⟨PhLaw.const.art18.sec20, .spent, some firstTermsEndYear⟩,
  ⟨PhLaw.const.art18.sec21, .partlySpent, some (afterRatification 1)⟩,
  ⟨PhLaw.const.art18.sec22, .live, none⟩,
  ⟨PhLaw.const.art18.sec23, .spent, some (afterRatification 5)⟩,
  ⟨PhLaw.const.art18.sec24, .live, none⟩,
  ⟨PhLaw.const.art18.sec25, .live, none⟩,
  ⟨PhLaw.const.art18.sec26, .partlySpent, some (afterRatification 1)⟩,
  ⟨PhLaw.const.art18.sec27, .partlySpent, some ratifiedByYear⟩]

/-- Every other provision with a date, a period, a "first" rule or an "until" rule. -/
def otherEntries : List Entry := [
  ⟨PhLaw.const.art6.sec5, .partlySpent, some sectoralEndYear⟩,
  ⟨PhLaw.const.art10.sec19, .spent, some firstTermsEndYear⟩,
  ⟨PhLaw.const.art17.sec2, .partlySpent, some (afterRatification 5)⟩,
  ⟨PhLaw.const.ordinance.sec4, .spent, some ratifiedByYear⟩,
  ⟨PhLaw.const.art4.sec1, .live, none⟩,
  ⟨PhLaw.const.art5.sec2, .live, none⟩,
  ⟨PhLaw.const.art8.sec8, .live, none⟩,
  ⟨PhLaw.const.art9B.sec1, .live, none⟩,
  ⟨PhLaw.const.art9C.sec1, .live, none⟩,
  ⟨PhLaw.const.art9D.sec1, .live, none⟩,
  ⟨PhLaw.const.art11.sec4, .live, none⟩,
  ⟨PhLaw.const.art11.sec7, .live, none⟩,
  ⟨PhLaw.const.art12.sec20, .live, none⟩,
  ⟨PhLaw.const.art13.sec17, .live, none⟩,
  ⟨PhLaw.const.art14.sec7, .live, none⟩,
  ⟨PhLaw.const.ordinance.sec1, .live, none⟩]

/-- All classified entries. -/
def entries : List Entry := art18Entries ++ otherEntries

/-! ## Coverage -/

/-- The Constitution has 311 provisions. -/
theorem all_count : allProvisions.length = 311 := by decide +kernel

/-- The 311 provisions have 311 different texts (compared as numbers, which the kernel does
fast), so the list has no provision twice. -/
theorem all_texts_unique : (allProvisions.map (·.text.val)).eraseDups.length = 311 := by
  decide +kernel

/-- Art. XVIII is classified section by section: the 27 entries are `art18.sec1` to
`art18.sec27`, in order. -/
theorem art18_ids : art18Entries.map (·.prov.id) =
    ["art18.sec1", "art18.sec2", "art18.sec3", "art18.sec4", "art18.sec5", "art18.sec6",
     "art18.sec7", "art18.sec8", "art18.sec9", "art18.sec10", "art18.sec11", "art18.sec12",
     "art18.sec13", "art18.sec14", "art18.sec15", "art18.sec16", "art18.sec17", "art18.sec18",
     "art18.sec19", "art18.sec20", "art18.sec21", "art18.sec22", "art18.sec23", "art18.sec24",
     "art18.sec25", "art18.sec26", "art18.sec27"] := by decide +kernel

/-- Every classified provision is one of the 311 (found by its text), and no provision is
classified twice. -/
theorem entries_in_constitution :
    entries.all (fun e => (allProvisions.map (·.text.val)).contains e.prov.text.val) = true := by
  decide +kernel

theorem entries_unique : (entries.map (·.prov.text.val)).eraseDups.length = entries.length := by
  decide +kernel

theorem entries_count : entries.length = 43 := by decide +kernel

/-- Every entry fits its end year: a live entry has none, a spent or partly-spent entry has one
before `asOfYear`. -/
theorem entries_end_ok : entries.all endsOk = true := by decide +kernel

/-! ## Counts -/

theorem art18_spent_count : (withStatus .spent art18Entries).length = 8 := by decide +kernel

theorem art18_partly_count : (withStatus .partlySpent art18Entries).length = 3 := by decide +kernel

theorem art18_live_count : (withStatus .live art18Entries).length = 16 := by decide +kernel

theorem spent_count : (withStatus .spent entries).length = 10 := by decide +kernel

theorem partly_count : (withStatus .partlySpent entries).length = 5 := by decide +kernel

theorem live_count : (withStatus .live entries).length = 28 := by decide +kernel

/-! ## Which provisions, with which end year -/

/-- The spent provisions, in order, each with its end year. -/
theorem spent_ids_and_years :
    (withStatus .spent entries).map (fun e => (e.prov.id, e.endYear)) =
      [("art18.sec1", some 1992), ("art18.sec2", some 1998), ("art18.sec5", some 1992),
       ("art18.sec7", some 1998), ("art18.sec12", some 1988), ("art18.sec15", some 1988),
       ("art18.sec20", some 1992), ("art18.sec23", some 1992), ("art10.sec19", some 1992),
       ("ordinance.sec4", some 1987)] := by decide +kernel

/-- The partly-spent provisions, in order, each with the end year of its spent part. -/
theorem partly_ids_and_years :
    (withStatus .partlySpent entries).map (fun e => (e.prov.id, e.endYear)) =
      [("art18.sec21", some 1988), ("art18.sec26", some 1988), ("art18.sec27", some 1987),
       ("art6.sec5", some 1998), ("art17.sec2", some 1992)] := by decide +kernel

/-- The live provisions, in order. -/
theorem live_ids :
    (withStatus .live entries).map (·.prov.id) =
      ["art18.sec3", "art18.sec4", "art18.sec6", "art18.sec8", "art18.sec9", "art18.sec10",
       "art18.sec11", "art18.sec13", "art18.sec14", "art18.sec16", "art18.sec17", "art18.sec18",
       "art18.sec19", "art18.sec22", "art18.sec24", "art18.sec25", "art4.sec1", "art5.sec2",
       "art8.sec8", "art9B.sec1", "art9C.sec1", "art9D.sec1", "art11.sec4", "art11.sec7",
       "art12.sec20", "art13.sec17", "art14.sec7", "ordinance.sec1"] := by decide +kernel

/-! ## Word counts and shares -/

/-- Words of the whole Constitution. -/
def totalWords : Nat := provWords allProvisions

/-- Words of the provisions classified `spent`. -/
def spentWords : Nat := entryWords (withStatus .spent entries)

/-- Words of the provisions classified `partly-spent`. -/
def partlyWords : Nat := entryWords (withStatus .partlySpent entries)

theorem provWords_foldl (ps : List Provision) (init : Nat) :
    ps.foldl (fun a p => a + wordCount p.text) init =
      init + ps.foldl (fun a p => a + wordCount p.text) 0 := by
  induction ps generalizing init with
  | nil => simp
  | cons p ps ih =>
    simp only [List.foldl_cons, Nat.zero_add]
    rw [ih (init + _), ih (wordCount p.text)]
    omega

theorem provWords_append (xs ys : List Provision) :
    provWords (xs ++ ys) = provWords xs + provWords ys := by
  simp only [provWords, List.foldl_append]
  exact provWords_foldl ys _ |>.trans (by rw [Nat.add_comm])

/-- The words of the provisions from `c` on are those of the next `k` plus those from `c + k`. -/
theorem provWords_slice (ps : List Provision) (c k c' : Nat) (h : c + k = c') :
    provWords (ps.drop c) = provWords ((ps.drop c).take k) + provWords (ps.drop c') := by
  subst h
  rw [← List.drop_drop, ← provWords_append, List.take_append_drop]

/-! The kernel keeps the intermediate terms of a theorem until it ends, and counting 162418 bytes
in one theorem held 2 GB. The count is split into twelve slices of about 14000 bytes, one
theorem each. -/

private theorem words_slice_0 : provWords ((allProvisions.drop 0).take 61) = 2235 := by
  decide +kernel

private theorem words_slice_1 : provWords ((allProvisions.drop 61).take 24) = 2220 := by
  decide +kernel

private theorem words_slice_2 : provWords ((allProvisions.drop 85).take 19) = 2283 := by
  decide +kernel

private theorem words_slice_3 : provWords ((allProvisions.drop 104).take 24) = 2244 := by
  decide +kernel

private theorem words_slice_4 : provWords ((allProvisions.drop 128).take 29) = 2071 := by
  decide +kernel

private theorem words_slice_5 : provWords ((allProvisions.drop 157).take 31) = 2127 := by
  decide +kernel

private theorem words_slice_6 : provWords ((allProvisions.drop 188).take 25) = 2131 := by
  decide +kernel

private theorem words_slice_7 : provWords ((allProvisions.drop 213).take 30) = 1975 := by
  decide +kernel

private theorem words_slice_8 : provWords ((allProvisions.drop 243).take 36) = 2134 := by
  decide +kernel

private theorem words_slice_9 : provWords ((allProvisions.drop 279).take 28) = 1479 := by
  decide +kernel

private theorem words_slice_10 : provWords ((allProvisions.drop 307).take 1) = 3976 := by
  decide +kernel

private theorem words_slice_11 : provWords (allProvisions.drop 308) = 184 := by
  decide +kernel

/-- The only count over all 311 provisions. The shares below use this theorem and do not count
again. -/
theorem total_words : totalWords = 25059 := by
  have h : totalWords = provWords (allProvisions.drop 0) := rfl
  have e0 := provWords_slice allProvisions 0 61 61 (by omega)
  have e1 := provWords_slice allProvisions 61 24 85 (by omega)
  have e2 := provWords_slice allProvisions 85 19 104 (by omega)
  have e3 := provWords_slice allProvisions 104 24 128 (by omega)
  have e4 := provWords_slice allProvisions 128 29 157 (by omega)
  have e5 := provWords_slice allProvisions 157 31 188 (by omega)
  have e6 := provWords_slice allProvisions 188 25 213 (by omega)
  have e7 := provWords_slice allProvisions 213 30 243 (by omega)
  have e8 := provWords_slice allProvisions 243 36 279 (by omega)
  have e9 := provWords_slice allProvisions 279 28 307 (by omega)
  have e10 := provWords_slice allProvisions 307 1 308 (by omega)
  have s0 := words_slice_0
  have s1 := words_slice_1
  have s2 := words_slice_2
  have s3 := words_slice_3
  have s4 := words_slice_4
  have s5 := words_slice_5
  have s6 := words_slice_6
  have s7 := words_slice_7
  have s8 := words_slice_8
  have s9 := words_slice_9
  have s10 := words_slice_10
  have s11 := words_slice_11
  omega


theorem spent_words : spentWords = 475 := by decide +kernel

theorem partly_words : partlyWords = 560 := by decide +kernel

/-- The spent words are 475 of 25059, so 1 per cent when rounded down. -/
theorem spent_share_percent : spentWords * 100 / totalWords = 1 := by
  simp [spent_words, total_words]

/-- In basis points, rounded down: 475 * 10000 / 25059 = 189, so 1.89 per cent. -/
theorem spent_share_basis_points : spentWords * 10000 / totalWords = 189 := by
  simp [spent_words, total_words]

/-- With the partly-spent sections counted in full as an upper bound: 1035 of 25059, 4 per cent
when rounded down. -/
theorem spent_or_partly_share_percent : (spentWords + partlyWords) * 100 / totalWords = 4 := by
  simp [spent_words, partly_words, total_words]

end PhLaw.Const.Sunsets
