/-
Dated text encoding.

A text is its UTF-8 bytes as one base-256 `Nat`, little endian, with the byte
count stored beside it. The kernel computes `+`, `%`, `<<<`, `>>>` and `==` on
`Nat` literals with GMP, so a slice check on a 10 kB text is three operations.
-/
namespace PhLaw

/-- `YYYYMMDD`, for example `20260101`. -/
abbrev Date := Nat

/-- UTF-8 text. `len` is the byte count. It is stored because the kernel
computes `Nat.log2` by unfolding, at about 22 ms per call. `val` has byte `i`
of the text as base-256 digit `i`. -/
structure Text where
  len : Nat
  val : Nat
  deriving DecidableEq

/-- The UTF-8 bytes of `s` as a `Text`. Run by the elaborator, not the kernel. -/
def encodeText (s : String) : Text := Id.run do
  let b := s.toUTF8
  let mut n : Nat := 0
  for i in [0:b.size] do
    n := n * 256 + (b.get! (b.size - 1 - i)).toNat
  return ⟨b.size, n⟩

/-- The string behind a `Text`. Run by `#quote` and `dump`, not the kernel. -/
def decodeText (t : Text) : String := Id.run do
  let mut b : ByteArray := .empty
  let mut m := t.val
  for _ in [0:t.len] do
    b := b.push (m % 256).toUInt8
    m := m / 256
  return String.fromUTF8! b

/-- The quote `q` sits at byte offset `i` of `t`. -/
def containsAt (q t : Text) (i : Nat) : Bool :=
  decide (i + q.len ≤ t.len) && (t.val >>> (8 * i)) % (1 <<< (8 * q.len)) == q.val

/-- Compares `q` with the low bytes of `t`, then of `t >>> 8`, for `k + 1` positions. -/
def natSearch (q mask : Nat) : Nat → Nat → Bool
  | 0, t => t % mask == q
  | k + 1, t => t % mask == q || natSearch q mask k (t >>> 8)

/-- Full search for `q` in `t`. -/
def contains (q t : Text) : Bool :=
  decide (q.len ≤ t.len) && natSearch q.val (1 <<< (8 * q.len)) (t.len - q.len) t.val

theorem natSearch_iff (q mask : Nat) :
    ∀ (k t : Nat), natSearch q mask k t = true ↔
      ∃ j, j ≤ k ∧ (t >>> (8 * j)) % mask = q := by
  intro k
  induction k with
  | zero =>
    intro t
    simp only [natSearch, beq_iff_eq]
    constructor
    · intro h
      exact ⟨0, Nat.le_refl 0, by simpa using h⟩
    · rintro ⟨j, hj, h⟩
      have : j = 0 := by omega
      subst this
      simpa using h
  | succ k ih =>
    intro t
    simp only [natSearch, Bool.or_eq_true, beq_iff_eq, ih]
    constructor
    · rintro (h | ⟨j, hj, h⟩)
      · exact ⟨0, by omega, by simpa using h⟩
      · refine ⟨j + 1, by omega, ?_⟩
        have e : 8 * (j + 1) = 8 + 8 * j := by omega
        rw [e, Nat.shiftRight_add]
        exact h
    · rintro ⟨j, hj, h⟩
      cases j with
      | zero => exact Or.inl (by simpa using h)
      | succ j =>
        refine Or.inr ⟨j, by omega, ?_⟩
        have e : 8 * (j + 1) = 8 + 8 * j := by omega
        rw [e, Nat.shiftRight_add] at h
        exact h

/-- The full search finds a quote exactly when some offset passes `containsAt`. -/
theorem contains_iff (q t : Text) :
    contains q t = true ↔ ∃ i, containsAt q t i = true := by
  unfold contains containsAt
  simp only [Bool.and_eq_true, decide_eq_true_eq, natSearch_iff, beq_iff_eq]
  constructor
  · rintro ⟨h, j, hj, hm⟩
    exact ⟨j, by omega, hm⟩
  · rintro ⟨i, hi, hm⟩
    exact ⟨by omega, i, by omega, hm⟩

end PhLaw
