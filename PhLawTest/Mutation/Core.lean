import PhLaw.Kernel.Replay
import PhLaw.Kernel

/-
Mutation testing of the replay check, the generic part.

A mutant changes one step of `PhLaw.rpc.steps` and leaves the others alone.
`checkSteps` passes every step before the changed one, so the whole check
rejects the mutant when the changed step fails, replayed from the state after
the steps before it. `mutant_rejected` proves that once.

Replaying the changed step in the kernel costs a full 379-article state per
edit, and one step has 97 edits, so a replay per mutant is too slow. Each
mutant is rejected by a witness instead: one article `p` where every replay
that succeeds must give a text other than the text in force on the step's date.
Two kinds of witness:

- `u p` (untouched): no edit of the mutant touches article `p`, so a replay
  leaves `p` as it was before the step, and that differs from the text in
  force after the step. This rejects a dropped edit, or a law moved away.
- `w i` (written): edit `i` of the mutant writes article `p`, and no later edit
  touches `p`, so a replay leaves `p` with that edit's value, and that differs
  from the text in force after the step. This rejects a changed byte, or a law
  moved in.

A mutant with no witness is not proved rejected. The `mutation` outcome lists
each one and why it is equivalent.
-/
namespace PhLawTest.mutation

set_option linter.unusedSimpArgs false

open PhLaw

/-! ### What a replay does to one article -/

/-- The slot an edit writes: its text, or `none` for a repeal. -/
def _root_.PhLaw.Edit.value : Edit → Option Text
  | .replace _ t => some t
  | .insert _ t => some t
  | .repeal _ => none

theorem apply_get (e : Edit) (s s' : State) (h : e.apply s = some s') (p : Nat) :
    s'[p]? = if p = e.pos then some e.value else s[p]? := by
  cases e with
  | replace q t =>
    rw [Edit.apply_eq] at h
    simp only [Edit.applySpec] at h
    split at h
    · rename_i hlt
      cases h
      by_cases hq : p = q
      · subst hq
        simp [Edit.pos, Edit.value, List.getElem?_set, hlt]
      · simp [Edit.pos, Edit.value, List.getElem?_set, hq, Ne.symm hq]
    · contradiction
  | insert q t =>
    rw [Edit.apply_eq] at h
    simp only [Edit.applySpec] at h
    split at h
    · rename_i hs
      cases h
      have hlt : q < s.length := by
        cases Nat.lt_or_ge q s.length with
        | inl h => exact h
        | inr h => simp [List.getElem?_eq_none h] at hs
      by_cases hq : p = q
      · subst hq
        simp [Edit.pos, Edit.value, List.getElem?_set, hlt]
      · simp [Edit.pos, Edit.value, List.getElem?_set, hq, Ne.symm hq]
    · contradiction
  | repeal q =>
    rw [Edit.apply_eq] at h
    simp only [Edit.applySpec] at h
    split at h
    · rename_i hs
      cases h
      have hlt : q < s.length := by
        cases Nat.lt_or_ge q s.length with
        | inl h => exact h
        | inr h => simp [List.getElem?_eq_none h] at hs
      by_cases hq : p = q
      · subst hq
        simp [Edit.pos, Edit.value, List.getElem?_set, hlt]
      · simp [Edit.pos, Edit.value, List.getElem?_set, hq, Ne.symm hq]
    · contradiction

theorem replay_append :
    ∀ (a b : List Edit) (s : State),
      replay s (a ++ b) = (replay s a).bind (fun s' => replay s' b)
  | [], _, _ => by simp [replay]
  | e :: a, b, s => by
    simp only [List.cons_append, replay]
    cases e.apply s <;> simp [replay_append a b]

/-- A replay leaves every article that no edit touches as it was. -/
theorem replay_untouched (p : Nat) :
    ∀ (es : List Edit) (s r : State), replay s es = some r →
      (∀ e ∈ es, e.pos ≠ p) → r[p]? = s[p]?
  | [], s, r, h, _ => by simp [replay] at h; subst h; rfl
  | e :: es, s, r, h, hp => by
    simp only [replay] at h
    split at h
    · rename_i s' hs
      have ih := replay_untouched p es s' r h (fun e' he' => hp e' (List.mem_cons_of_mem _ he'))
      rw [ih, apply_get e s s' hs p]
      have : e.pos ≠ p := hp e (List.mem_cons_self ..)
      simp [Ne.symm this]
    · contradiction

/-- After a replay, an article holds the value of the last edit that wrote it. -/
theorem replay_written (es1 : List Edit) (e : Edit) (es2 : List Edit) (s r : State)
    (h : replay s (es1 ++ e :: es2) = some r) (hp : ∀ e' ∈ es2, e'.pos ≠ e.pos) :
    r[e.pos]? = some e.value := by
  rw [replay_append] at h
  cases h1 : replay s es1 with
  | none => simp [h1] at h
  | some s1 =>
    simp only [h1, Option.bind_some] at h
    simp only [replay] at h
    cases h2 : e.apply s1 with
    | none => simp [h2] at h
    | some s2 =>
      simp only [h2] at h
      have := replay_untouched e.pos es2 s2 r h hp
      rw [this, apply_get e s1 s2 h2 e.pos]
      simp

/-! ### Witnesses -/

/-- A reason a mutant of one step fails. -/
inductive Hint where
  | u (p : Nat)
  | w (i : Nat)

/-- The witness holds for the edits `es` of a step on date `d`, replayed from
state `e`. -/
def Hint.holds (arts : List Article) (e : State) (d : Date) (es : List Edit) : Hint → Bool
  | .u p => es.all (fun x => x.pos != p) && e[p]? != (stateAt arts d)[p]?
  | .w i =>
    match es.drop i with
    | [] => false
    | x :: later =>
      later.all (fun y => y.pos != x.pos) && (some x.value) != (stateAt arts d)[x.pos]?

theorem hint_sound (arts : List Article) (e : State) (d : Date) (es : List Edit) (hint : Hint)
    (hh : hint.holds arts e d es = true) (r : State) (hr : replay e es = some r) :
    (r == stateAt arts d) = false := by
  cases hb : (r == stateAt arts d)
  · rfl
  · exfalso
    have heq : r = stateAt arts d := eq_of_beq hb
    rw [heq] at hr
    cases hint with
    | u p =>
      simp only [Hint.holds, Bool.and_eq_true, List.all_eq_true, bne_iff_ne, ne_eq] at hh
      have := replay_untouched p es e _ hr (fun x hx => by simpa using hh.1 x hx)
      exact hh.2 this.symm
    | w i =>
      simp only [Hint.holds] at hh
      cases hd : es.drop i with
      | nil => simp [hd] at hh
      | cons x later =>
        simp only [hd, Bool.and_eq_true, List.all_eq_true, bne_iff_ne, ne_eq] at hh
        have hs : es = es.take i ++ x :: later := by
          have := List.take_append_drop i es
          rw [hd] at this
          exact this.symm
        rw [hs] at hr
        have := replay_written (es.take i) x later e _ hr (fun y hy => by simpa using hh.1 y hy)
        exact hh.2 this.symm

/-! ### From one step to the whole check -/

/-- The state `checkSteps` holds after it passed `pre`: the articles' text on
the date of the last step, or `s` when `pre` is empty. -/
def endState (arts : List Article) : State → List Step → State
  | s, [] => s
  | _, st :: rest => endState arts (stateAt arts st.date) rest

/-- The history with step `k` given the edits `es` and its own date. -/
def mutate (steps : List Step) (k : Nat) (es : List Edit) : List Step :=
  match steps.drop k with
  | [] => steps
  | x :: post => steps.take k ++ ⟨x.date, es⟩ :: post

theorem checkSteps_prefix (arts : List Article) :
    ∀ (pre : List Step) (s : State) (l : List Step),
      checkSteps arts s (pre ++ l) = true → checkSteps arts s pre = true
  | [], _, _, _ => rfl
  | st :: rest, s, l, h => by
    simp only [List.cons_append, checkSteps] at h ⊢
    split at h
    · rename_i s' hr
      simp only [Bool.and_eq_true] at h ⊢
      exact ⟨h.1, checkSteps_prefix arts rest s' l h.2⟩
    · contradiction

theorem checkSteps_append (arts : List Article) :
    ∀ (pre : List Step) (s : State) (l : List Step),
      checkSteps arts s pre = true →
        checkSteps arts s (pre ++ l) = checkSteps arts (endState arts s pre) l
  | [], _, _, _ => rfl
  | st :: rest, s, l, h => by
    simp only [List.cons_append, checkSteps] at h ⊢
    split at h
    · rename_i s' hr
      simp only [Bool.and_eq_true] at h ⊢
      have e : s' = stateAt arts st.date := eq_of_beq h.1
      subst e
      rw [h.1, Bool.true_and]
      simp only [endState]
      exact checkSteps_append arts rest _ l h.2
    · contradiction

/-- If the history passes, a mutant of step `k` with a witness fails the whole
check. -/
theorem mutant_rejected (arts : List Article) (s0 : State) (steps : List Step)
    (k : Nat) (es : List Edit) (x : Step) (post : List Step) (hint : Hint)
    (hd : steps.drop k = x :: post) (h : checkSteps arts s0 steps = true)
    (hh : hint.holds arts (endState arts s0 (steps.take k)) x.date es = true) :
    checkSteps arts s0 (mutate steps k es) = false := by
  have hsplit : steps.take k ++ x :: post = steps := by
    have := List.take_append_drop k steps
    rw [hd] at this
    exact this
  rw [← hsplit] at h
  have hp := checkSteps_prefix arts _ s0 _ h
  have hm : mutate steps k es = steps.take k ++ ⟨x.date, es⟩ :: post := by
    simp [mutate, hd]
  rw [hm, checkSteps_append arts _ s0 _ hp]
  generalize endState arts s0 (steps.take k) = E at hh ⊢
  simp only [checkSteps]
  split
  · rename_i r hr
    simp [hint_sound arts E x.date es hint hh r hr]
  · rfl

/-! ### The mutants

A mutant is `(k, es)`: step `k` of the history gets the edits `es`. Laws are
given as `ls`, one list of laws per step, so a step's edits are its laws' edits
joined in law order. -/

/-- A mutant: the index of the step it changes, and that step's new edits. -/
abbrev Mutant := Nat × List Edit

def flat (ls : List (List Edit)) : List Edit := ls.flatten

/-- Drop edit `j` of every step, one mutant per edit. -/
def dropMutants (ls : List (List (List Edit))) : List Mutant :=
  (List.range ls.length).flatMap fun k =>
    let es := flat (ls.getD k [])
    (List.range es.length).map fun j => (k, es.eraseIdx j)

/-- Swap edits `j` and `j + 1` of the same step, one mutant per adjacent pair. -/
def swapMutants (ls : List (List (List Edit))) : List Mutant :=
  (List.range ls.length).flatMap fun k =>
    let es := flat (ls.getD k [])
    (List.range (es.length - 1)).map fun j =>
      (k, es.take j ++ match es.drop j with
        | a :: b :: r => b :: a :: r
        | r => r)

/-- The text with the lowest bit of its middle byte flipped. -/
def flipByte (t : Text) : Text := ⟨t.len, t.val ^^^ (1 <<< (8 * (t.len / 2)))⟩

-- `tools/gen_mutation.py` flips the same byte. That is not proved: the kernel
-- checks every witness, so a different flip would fail `<kind>_proved`.
def _root_.PhLaw.Edit.flip : Edit → Option Edit
  | .replace p t => some (.replace p (flipByte t))
  | .insert p t => some (.insert p (flipByte t))
  | .repeal _ => none

/-- Flip one byte in the text of every `replace` and `insert`. -/
def byteMutants (ls : List (List (List Edit))) : List Mutant :=
  (List.range ls.length).flatMap fun k =>
    let es := flat (ls.getD k [])
    (List.range es.length).filterMap fun j =>
      match es[j]?.bind Edit.flip with
      | some e => some (k, es.set j e)
      | none => none

/-- Move each law to the date of the step before it and to the date of the
step after it. Moved to the step before, its edits join the end of that step.
Moved to the step after, its edits leave its own step. Either way the first
step that differs from the real history is the one changed here. For step `k`:
first each law of step `k + 1` moved back to it, then each law of step `k`
moved forward. A law moved back also stays in step `k + 1`. That later copy
does not matter: `checkSteps` fails at step `k`, the first changed step. -/
def dateMutants (ls : List (List (List Edit))) : List Mutant :=
  (List.range ls.length).flatMap fun k =>
    let here := ls.getD k []
    if k + 1 < ls.length then
      ((ls.getD (k + 1) []).map fun law => (k, flat here ++ law)) ++
      ((List.range here.length).map fun l => (k, flat (here.eraseIdx l)))
    else []

/-- Whether the hint for each mutant holds. A mutant with no hint is `false`. -/
def proved (arts : List Article) (s0 : State) (steps : List Step) :
    List Mutant → List (Option Hint) → List Bool
  | m :: ms, h :: hs =>
    (match h, steps.drop m.1 with
      | some hint, x :: _ => hint.holds arts (endState arts s0 (steps.take m.1)) x.date m.2
      | _, _ => false) :: proved arts s0 steps ms hs
  | _, _ => []

theorem rejected_of (arts : List Article) (s0 : State) (steps : List Step)
    (h : checkSteps arts s0 steps = true) :
    ∀ (ms : List Mutant) (hs : List (Option Hint)) (i : Nat) (m : Mutant),
      ms[i]? = some m → (proved arts s0 steps ms hs)[i]? = some true →
      checkSteps arts s0 (mutate steps m.1 m.2) = false
  | [], _, i, m, hm, _ => by simp at hm
  | m :: ms, [], i, m', hm, hf => by simp [proved] at hf
  | m :: ms, hint :: hs, 0, m', hm, hf => by
    simp only [List.getElem?_cons_zero, Option.some.injEq] at hm
    subst hm
    simp only [proved, List.getElem?_cons_zero, Option.some.injEq] at hf
    cases hint with
    | none => simp at hf
    | some hint =>
      cases hd : steps.drop m.1 with
      | nil => simp [hd] at hf
      | cons x post =>
        simp only [hd] at hf
        exact mutant_rejected arts s0 steps m.1 m.2 x post hint hd h hf
  | m :: ms, hint :: hs, i + 1, m', hm, hf => by
    simp only [List.getElem?_cons_succ] at hm
    simp only [proved, List.getElem?_cons_succ] at hf
    exact rejected_of arts s0 steps h ms hs i m' hm hf

end PhLawTest.mutation
