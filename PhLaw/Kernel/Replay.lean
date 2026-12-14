import PhLaw.Kernel.Article
import PhLaw.Kernel.Cite

/-
The replay model, shared by every instrument with amendment history.

Hand-written. `tools/gen_lean.py <id>` writes each instrument's edits and
theorems against it (`PhLaw/<Id>/Edits.lean`, `PhLaw/<Id>.lean`).

An instrument's state on a date is one `Option Text` per article, in the order
of the latest version. `none` means the article is repealed or not yet
inserted. Edits name an article by its position in that list (`Nat`), never by
its `String` id, because the kernel compares strings slowly.

Each edit checks the state it expects, as `tools/replay.py` does: `insert` needs
an empty slot, `repeal` needs text. A failed check makes the whole replay
`none`, so a theorem that the replay gives `some s` also proves every check.
-/
namespace PhLaw

/-- One edit of an amending law. `pos` is the article's position in the latest
version. -/
inductive Edit where
  | replace (pos : Nat) (text : Text)
  | insert (pos : Nat) (text : Text)
  | repeal (pos : Nat)

/-- The texts of an instrument on one date, one entry per article. -/
abbrev State := List (Option Text)

def Edit.pos : Edit → Nat
  | .replace p _ => p
  | .insert p _ => p
  | .repeal p => p

/-- What an edit does, written for reading: the reference for `Edit.apply`. A
failed check gives `none`. `Edit.apply_eq` proves `Edit.apply` equal to it. -/
def Edit.applySpec : Edit → State → Option State
  | .replace p t, s => if p < s.length then some (s.set p (some t)) else none
  | .insert p t, s =>
    match s[p]? with
    | some none => some (s.set p (some t))
    | _ => none
  | .repeal p, s =>
    match s[p]? with
    | some (some _) => some (s.set p none)
    | _ => none

/-- Slot `p` of `s`, by `List.rec` directly. -/
def peekImpl : State → Nat → Option (Option Text)
  | [], _ => none
  | x :: _, 0 => some x
  | _ :: xs, n + 1 => peekImpl xs n

/-- Slot `p` of `s`. The kernel evaluates structural recursion through
`brecOn`, which builds a large term for each cell it passes. A replay of a few
dozen edits on a state of 2000 articles held over a gigabyte that way. `List.rec`
used directly costs a fraction of that. The compiler cannot compile `List.rec`,
so `peekImpl` is the code `implemented_by` points to. `peek_eq` proves them
equal. -/
@[implemented_by peekImpl]
noncomputable def peek (s : State) (p : Nat) : Option (Option Text) :=
  (List.rec (motive := fun _ => Nat → Option (Option Text))
    (fun _ => none)
    (fun x _ ih n => Nat.casesOn (motive := fun _ => Option (Option Text)) n
      (some x)
      (fun m => ih m))
    s) p

/-- `s` with slot `p` set to `v`, by `List.rec` directly. -/
def putImpl (v : Option Text) : State → Nat → State
  | [], _ => []
  | _ :: xs, 0 => v :: xs
  | x :: xs, n + 1 => x :: putImpl v xs n

/-- `s` with slot `p` set to `v`. Same reason and same pairing as `peek`;
`put_eq` proves it equal to `List.set`. -/
@[implemented_by putImpl]
noncomputable def put (v : Option Text) (s : State) (p : Nat) : State :=
  (List.rec (motive := fun _ => Nat → State)
    (fun _ => [])
    (fun x xs ih n => Nat.casesOn (motive := fun _ => State) n
      (v :: xs)
      (fun m => x :: ih m))
    s) p

/-- Writes `v` at position `p` when slot `p` exists and passes `ok`. -/
def modAt (v : Option Text) (ok : Option Text → Bool) (s : State) (p : Nat) : Option State :=
  match peek s p with
  | some x => if ok x then some (put v s p) else none
  | none => none

/-- Applies one edit, or `none` when the state is not what the edit expects. -/
def Edit.apply : Edit → State → Option State
  | .replace p t, s => modAt (some t) (fun _ => true) s p
  | .insert p t, s => modAt (some t) (fun x => x.isNone) s p
  | .repeal p, s => modAt none (fun x => x.isSome) s p

theorem peek_eq : ∀ (s : State) (p : Nat), peek s p = s[p]? := by
  intro s
  induction s with
  | nil => intro p; cases p <;> rfl
  | cons x xs ih =>
    intro p
    cases p with
    | zero => rfl
    | succ n => exact (ih n).trans (List.getElem?_cons_succ).symm

theorem put_eq (v : Option Text) : ∀ (s : State) (p : Nat), put v s p = s.set p v := by
  intro s
  induction s with
  | nil => intro p; cases p <;> rfl
  | cons x xs ih =>
    intro p
    cases p with
    | zero => rfl
    | succ n =>
      show x :: put v xs n = _
      rw [ih n]
      rfl

theorem modAt_eq (v : Option Text) (ok : Option Text → Bool) (s : State) (p : Nat) :
    modAt v ok s p =
      match s[p]? with
      | some x => if ok x then some (s.set p v) else none
      | none => none := by
  simp only [modAt, peek_eq, put_eq]

/-- `Edit.apply` does what `Edit.applySpec` says. -/
theorem Edit.apply_eq (e : Edit) (s : State) : e.apply s = e.applySpec s := by
  cases e with
  | replace p t =>
    simp only [Edit.apply, Edit.applySpec, modAt_eq]
    by_cases h : p < s.length
    · simp [h]
    · simp [h]
  | insert p t =>
    simp only [Edit.apply, Edit.applySpec, modAt_eq]
    cases s[p]? with
    | none => rfl
    | some x => cases x <;> rfl
  | repeal p =>
    simp only [Edit.apply, Edit.applySpec, modAt_eq]
    cases s[p]? with
    | none => rfl
    | some x => cases x <;> rfl

/-- Applies the edits in order. -/
def replay : State → List Edit → Option State
  | s, [] => some s
  | s, e :: es =>
    match e.apply s with
    | some s' => replay s' es
    | none => none

/-- The laws that took effect on one date, their edits in law order. -/
structure Step where
  date : Date
  edits : List Edit

/-- The text of every article in force on `d`. -/
def stateAt (arts : List Article) (d : Date) : State :=
  arts.map (fun a => a.at d)

/-- After each step the replayed state equals the articles' text on that date. -/
def checkSteps (arts : List Article) : State → List Step → Bool
  | _, [] => true
  | s, st :: rest =>
    match replay s st.edits with
    | some s' => s' == stateAt arts st.date && checkSteps arts s' rest
    | none => false

/-! ### Checking one step at a time

`checkSteps` over a whole history makes the kernel hold every intermediate state
at once. A generated root instead proves one small theorem per step, each with
its own kernel run, and joins them with `checkSteps_cons`. The statements of
`history_ok` and `replay_ok` do not change. -/

theorem checkSteps_nil (arts : List Article) (s : State) : checkSteps arts s [] = true := rfl

/-- One passing step, then the rest of the history from the state it reached. -/
theorem checkSteps_cons (arts : List Article) (s : State) (st : Step) (rest : List Step)
    (h1 : replay s st.edits = some (stateAt arts st.date))
    (h2 : checkSteps arts (stateAt arts st.date) rest = true) :
    checkSteps arts s (st :: rest) = true := by
  simp only [checkSteps, h1]
  simp [h2]

/-- Replaying `es` and then `fs` is replaying `es` and, if that works, `fs`. -/
theorem replay_append (es fs : List Edit) :
    ∀ s, replay s (es ++ fs) = (replay s es).bind (fun s' => replay s' fs) := by
  induction es with
  | nil => intro s; rfl
  | cons e es ih =>
    intro s
    simp only [List.cons_append, replay]
    cases e.apply s with
    | none => rfl
    | some s' => exact ih s'

/-- The state after the last step, or the start when there are no steps. -/
def lastState (arts : List Article) : State → List Step → State
  | s, [] => s
  | _, st :: rest => lastState arts (stateAt arts st.date) rest

/-- A history that passes `checkSteps` replays, as one edit list, to the state
of its last date. -/
theorem replay_of_checkSteps (arts : List Article) :
    ∀ (steps : List Step) (s : State), checkSteps arts s steps = true →
      replay s (steps.flatMap (·.edits)) = some (lastState arts s steps) := by
  intro steps
  induction steps with
  | nil => intro s _; rfl
  | cons st rest ih =>
    intro s h
    simp only [checkSteps] at h
    cases hr : replay s st.edits with
    | none => simp [hr] at h
    | some s' =>
      simp only [hr, Bool.and_eq_true, beq_iff_eq] at h
      obtain ⟨hs, hrest⟩ := h
      subst hs
      simp only [List.flatMap_cons, replay_append, hr, Option.bind_some, lastState]
      exact ih _ hrest

/-- Replaying `es` then `fs`, given the state in between. Joins the chunk
theorems of one big step (see `patch`). -/
theorem replay_chunks (s m1 m2 : State) (es fs : List Edit)
    (h1 : replay s es = some m1) (h2 : replay m1 fs = some m2) :
    replay s (es ++ fs) = some m2 := by
  rw [replay_append, h1]
  exact h2

/-- `s` with every position whose bit is set in `m` taken from `c` instead. A
generated root uses it to name the state after the first chunks of a big step:
positions that those chunks wrote hold their final value, the rest still hold
the old one. It is a plain function, so each chunk theorem checks its own
equation by computation and `patch` adds nothing to trust. `i` is the position
of the head. -/
def patch (m : Nat) : Nat → State → State → State
  | i, x :: xs, y :: ys => (if m.testBit i then y else x) :: patch m (i + 1) xs ys
  | _, _, _ => []

/-- Every listed position is touched by some edit in `es`. -/
def touchesAll (es : List Edit) (ps : List Nat) : Bool :=
  ps.all (fun p => es.any (fun e => e.pos == p))

end PhLaw
