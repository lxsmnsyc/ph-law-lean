import PhLaw.Kernel.Text

/-!
A cheaper `contains` for kernel runs that search long texts.

The kernel evaluates structural recursion through `brecOn`, which builds a large term for each
position `natSearch` passes. A search over a text of 100 kB held hundreds of megabytes that way.
`Nat.rec` used directly costs a fraction of that. The compiler cannot compile `Nat.rec`, so
`contains` is the code `implemented_by` points to, and `containsRec_eq` proves the two equal.
-/
namespace PhLaw

/-- `natSearch` by `Nat.rec` directly. -/
noncomputable def natSearchRec (q mask k : Nat) : Nat → Bool :=
  Nat.rec (motive := fun _ => Nat → Bool)
    (fun t => t % mask == q)
    (fun _ ih t => t % mask == q || ih (t >>> 8))
    k

theorem natSearchRec_eq (q mask : Nat) :
    ∀ (k t : Nat), natSearchRec q mask k t = natSearch q mask k t
  | 0, _ => rfl
  | k + 1, t => by
    show (t % mask == q || natSearchRec q mask k (t >>> 8)) = _
    rw [natSearchRec_eq q mask k]
    rfl

/-- `contains` with `natSearchRec`. -/
@[implemented_by contains]
noncomputable def containsRec (q t : Text) : Bool :=
  decide (q.len ≤ t.len) && natSearchRec q.val (1 <<< (8 * q.len)) (t.len - q.len) t.val

theorem containsRec_eq (q t : Text) : containsRec q t = contains q t := by
  unfold containsRec contains
  rw [natSearchRec_eq]

end PhLaw
