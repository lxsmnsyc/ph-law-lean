/-!
# Martial law and the writ of habeas corpus: Art. VII Sec. 18 as a state machine over days

The model follows the first paragraph of Sec. 18, and nothing outside the wording. Choices:

* One proclamation kind. Suspending the privilege of the writ and placing the country under
  martial law get the same rules in the text (period, report, revocation, extension), so the
  model has no tag for the two.
* `condition` stands for "in case of invasion or rebellion, when the public safety requires it"
  at proclamation, and for "if the invasion or rebellion shall persist and public safety requires
  it" at extension. The outside world changes it with the step `condition`. The model does not
  say who decides it.
* A day is one `tick`. `days` counts ticks since the last proclamation. `left` is the number of
  days the current period still covers. A tick needs `left > 0`. `expire` ends the proclamation
  at `left = 0`.
* `revoke` and `extend` carry the vote as a flag. The wording asks for Congress "voting jointly,
  by a vote of at least a majority of all its Members", so a step without `majority = true` is
  not lawful. The model does not count Members. `extend` also carries "upon the initiative of the
  President". No step lets the President set a revocation aside.
* Duties are not stops. The report within 48 hours is the step `report`, which sets `reported`.
  No other step reads `reported`. The wording does not say what follows a late or missing
  report. The convening of Congress within 24 hours, the Supreme Court decision within 30 days,
  the arrest rule of 3 days and the limits on the effect of martial law are not modeled: they
  do not change how long the proclamation lasts.
* The wording sets no limit on a new proclamation after a revocation or an expiry, so the model
  allows one, with the condition again required.
* The model puts no timing rule on extensions: an extension is lawful at any day while the
  proclamation is in force, so the no-cap witness extends at day 0.
* `cap` is `none` for the wording: any number of days per extension. `some c` is a model with an
  invented limit of `c` days per extension, used to show that a limit on each extension does not
  give a limit on the total.
-/

namespace PhLaw.Const.MartialLaw

/-- The state of the proclamation. -/
structure St where
  inForce : Bool
  condition : Bool
  reported : Bool
  days : Nat
  left : Nat
  deriving DecidableEq, Repr

/-- No proclamation, no invasion or rebellion. -/
def St.init : St := ⟨false, false, false, 0, 0⟩

/-- The steps of the model. -/
inductive Step where
  | condition (b : Bool)
  | proclaim (d : Nat)
  | report
  | revoke (majority : Bool)
  | extend (d : Nat) (initiative majority : Bool)
  | tick
  | expire
  deriving DecidableEq, Repr

/-- Whether an extension of `d` days is allowed under `cap`. -/
def extOk : Option Nat → Nat → Bool
  | none, _ => true
  | some c, d => decide (d ≤ c)

/-- One step. `none` means the step is not lawful in this state. -/
def step (cap : Option Nat) (s : St) : Step → Option St
  | .condition b => some { s with condition := b }
  | .proclaim d =>
    if s.inForce = false ∧ s.condition = true ∧ d ≤ 60 then
      some { s with inForce := true, reported := false, days := 0, left := d }
    else none
  | .report =>
    if s.inForce = true then some { s with reported := true } else none
  | .revoke m =>
    if s.inForce = true ∧ m = true then some { s with inForce := false, left := 0 } else none
  | .extend d i m =>
    if s.inForce = true ∧ i = true ∧ m = true ∧ s.condition = true ∧ extOk cap d = true then
      some { s with left := s.left + d }
    else none
  | .tick =>
    if s.inForce = true ∧ 0 < s.left then
      some { s with days := s.days + 1, left := s.left - 1 }
    else none
  | .expire =>
    if s.inForce = true ∧ s.left = 0 then some { s with inForce := false } else none

/-- Run a list of steps. -/
def run (cap : Option Nat) : St → List Step → Option St
  | s, [] => some s
  | s, x :: xs =>
    match step cap s x with
    | none => none
    | some t => run cap t xs

/-- A sequence is lawful from `s` when every step is lawful. -/
def Lawful (cap : Option Nat) (s : St) (xs : List Step) : Prop :=
  (run cap s xs).isSome = true

theorem run_append (cap : Option Nat) (s : St) (xs ys : List Step) :
    run cap s (xs ++ ys) = (run cap s xs).bind (fun t => run cap t ys) := by
  induction xs generalizing s with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.cons_append, run]
    cases step cap s x <;> simp [ih]

/-! ## Days -/

theorem run_ticks (cap : Option Nat) (k : Nat) :
    ∀ s : St, s.inForce = true → k ≤ s.left →
      run cap s (List.replicate k Step.tick) =
        some { s with days := s.days + k, left := s.left - k } := by
  induction k with
  | zero => intro s _ _; simp [run]
  | succ k ih =>
    intro s h1 h2
    have hs : step cap s Step.tick = some { s with days := s.days + 1, left := s.left - 1 } := by
      simp [step, h1]; omega
    rw [List.replicate_succ, run, hs]
    simp only
    rw [ih { s with days := s.days + 1, left := s.left - 1 } h1 (by simp; omega)]
    simp only [Option.some.injEq, St.mk.injEq, true_and]
    omega

/-- A step is plain when it is neither a proclamation nor an extension. -/
def Plain : Step → Bool
  | .proclaim _ => false
  | .extend _ _ _ => false
  | _ => true

theorem plain_bound (cap : Option Nat) (xs : List Step) :
    ∀ s t : St, s.days + s.left ≤ 60 → (∀ x ∈ xs, Plain x = true) →
      run cap s xs = some t → t.days + t.left ≤ 60 := by
  induction xs with
  | nil => intro s t h _ hr; simp [run] at hr; subst hr; exact h
  | cons x xs ih =>
    intro s t h hp hr
    have hx := hp x (by simp)
    have hxs : ∀ y ∈ xs, Plain y = true := fun y hy => hp y (by simp [hy])
    simp only [run] at hr
    cases hst : step cap s x with
    | none => rw [hst] at hr; simp at hr
    | some u =>
      rw [hst] at hr
      simp only at hr
      apply ih u t _ hxs hr
      cases x <;> simp [Plain] at hx
      all_goals
        simp [step] at hst
        first
          | (obtain ⟨hc, rfl⟩ := hst; simp_all <;> omega)
          | (obtain rfl := hst; simp_all <;> omega)

/-- The first proclamation alone: from a state with no proclamation, one proclamation followed
by steps that are not proclamations and not extensions never leaves the privilege suspended or
martial law in place for more than 60 days. -/
theorem first_proclamation_at_most_60 (cap : Option Nat) (d : Nat) (xs : List Step)
    (s t : St) (hs : s.inForce = false)
    (hp : ∀ x ∈ xs, Plain x = true)
    (hr : run cap s (Step.proclaim d :: xs) = some t) : t.days + t.left ≤ 60 := by
  simp only [run] at hr
  cases hst : step cap s (Step.proclaim d) with
  | none => rw [hst] at hr; simp at hr
  | some u =>
    rw [hst] at hr
    simp only at hr
    simp [step, hs] at hst
    obtain ⟨⟨_, hd⟩, hu⟩ := hst
    subst hu
    exact plain_bound cap xs _ t (by simp; omega) hp hr

/-! ## No cap -/

def round : List Step := List.replicate 60 Step.tick ++ [Step.extend 60 true true]

def rounds : Nat → List Step
  | 0 => []
  | k + 1 => round ++ rounds k

theorem run_rounds (cap : Option Nat) (hc : cap = some 60 ∨ cap = none) (k : Nat) :
    ∀ s : St, s.inForce = true → s.condition = true → s.left = 60 →
      run cap s (rounds k) = some { s with days := s.days + 60 * k } := by
  induction k with
  | zero => intro s _ _ _; simp [rounds, run]
  | succ k ih =>
    intro s h1 h2 h3
    have hok : extOk cap 60 = true := by rcases hc with rfl | rfl <;> simp [extOk]
    have hr1 := run_ticks cap 60 s h1 (by omega)
    have hs2 : step cap { s with days := s.days + 60, left := s.left - 60 } (Step.extend 60 true true)
        = some { s with days := s.days + 60, left := 60 } := by
      simp [step, h1, h2, hok, h3]
    rw [rounds, round, List.append_assoc, run_append, hr1]
    simp only [Option.bind_some, List.singleton_append]
    rw [run, hs2]
    simp only
    rw [ih { s with days := s.days + 60, left := 60 } h1 h2 rfl]
    simp only [Option.some.injEq, St.mk.injEq, true_and]
    omega

def start : St := { St.init with condition := true }

theorem step_start : step none St.init (Step.condition true) = some start := by
  simp [step, start]

theorem step_proclaim60 (cap : Option Nat) :
    step cap start (Step.proclaim 60) =
      some { inForce := true, condition := true, reported := false, days := 0, left := 60 } := by
  simp [step, start, St.init]

/-- With the wording, for every `n` there is a lawful sequence after which the proclamation is in
force and has run for more than `n` days. One extension is enough. The sequence has no report
step. -/
theorem no_cap_one_extension (n : Nat) :
    ∃ (xs : List Step) (t : St), Lawful none St.init xs ∧ run none St.init xs = some t ∧
      t.inForce = true ∧ n < t.days ∧ ∀ x ∈ xs, x ≠ Step.report := by
  refine ⟨[Step.condition true, Step.proclaim 60, Step.extend n true true] ++
    List.replicate (n + 1) Step.tick, ?_⟩
  have h1 : run none St.init [Step.condition true, Step.proclaim 60, Step.extend n true true] =
      some { inForce := true, condition := true, reported := false, days := 0, left := 60 + n } := by
    simp [run, step, St.init, extOk]
  simp only [Lawful]
  rw [run_append, h1]
  simp only [Option.bind_some]
  rw [run_ticks none (n + 1) _ rfl (by simp; omega)]
  refine ⟨_, rfl, rfl, rfl, by simp, ?_⟩
  intro x hx
  simp [List.mem_replicate] at hx
  rcases hx with rfl | rfl | rfl | rfl <;> simp

/-- The same with each extension at most 60 days: the first limit copied to every extension.
The number of extensions has no limit, so the total has none. -/
theorem no_cap_capped_extensions (n : Nat) :
    ∃ (xs : List Step) (t : St), Lawful (some 60) St.init xs ∧
      run (some 60) St.init xs = some t ∧ t.inForce = true ∧ n < t.days := by
  refine ⟨[Step.condition true, Step.proclaim 60] ++ rounds (n + 1), ?_⟩
  have h1 : run (some 60) St.init [Step.condition true, Step.proclaim 60] =
      some { inForce := true, condition := true, reported := false, days := 0, left := 60 } := by
    simp [run, step, St.init]
  simp only [Lawful]
  rw [run_append, h1]
  simp only [Option.bind_some]
  rw [run_rounds (some 60) (Or.inl rfl) (n + 1) _ rfl rfl rfl]
  exact ⟨_, rfl, rfl, rfl, by simp; omega⟩

/-- A step that is lawful with a limit on each extension is lawful with the wording. -/
theorem step_cap_mono (c : Nat) (s t : St) (x : Step) :
    step (some c) s x = some t → step none s x = some t := by
  cases x <;> simp [step, extOk] <;> intros <;> simp_all

theorem run_cap_mono (c : Nat) (xs : List Step) :
    ∀ s t : St, run (some c) s xs = some t → run none s xs = some t := by
  induction xs with
  | nil => intro s t h; simpa [run] using h
  | cons x xs ih =>
    intro s t h
    simp only [run] at h ⊢
    cases hst : step (some c) s x with
    | none => rw [hst] at h; simp at h
    | some u =>
      rw [hst] at h
      simp only at h
      rw [step_cap_mono c s u x hst]
      exact ih u t h

/-! ## Revocation -/

theorem revoke_ends (cap : Option Nat) (s t : St) (m : Bool)
    (h : step cap s (Step.revoke m) = some t) :
    m = true ∧ s.inForce = true ∧ t.inForce = false := by
  simp [step] at h
  obtain ⟨⟨h1, h2⟩, h3⟩ := h
  subst h3
  exact ⟨h2, h1, rfl⟩

/-- From a state with no proclamation in force, a lawful step that puts it in force is a
proclamation of at most 60 days, and the condition holds in that state. -/
theorem only_proclaim_restores (cap : Option Nat) (s t : St) (x : Step)
    (hs : s.inForce = false) (h : step cap s x = some t) (ht : t.inForce = true) :
    ∃ d, x = Step.proclaim d ∧ d ≤ 60 ∧ s.condition = true := by
  cases x <;> simp [step, hs] at h
  all_goals first
    | (obtain ⟨⟨h1, h2⟩, h3⟩ := h; subst h3; exact ⟨_, rfl, h2, h1⟩)
    | (subst h; simp_all)
    | (obtain ⟨_, h3⟩ := h; subst h3; simp_all)

/-- After a revocation, the next lawful step that puts the proclamation in force again is a new
proclamation, which needs the condition again. -/
theorem revoked_needs_new_proclamation (cap : Option Nat) (s r t : St) (m : Bool) (x : Step)
    (hr : step cap s (Step.revoke m) = some r) (h : step cap r x = some t)
    (ht : t.inForce = true) :
    ∃ d, x = Step.proclaim d ∧ d ≤ 60 ∧ r.condition = true :=
  only_proclaim_restores cap r t x (revoke_ends cap s r m hr).2.2 h ht

/-- A revoked proclamation cannot be extended: an extension needs it in force. -/
theorem revoked_not_extendable (cap : Option Nat) (s r : St) (m : Bool) (d : Nat) (i m' : Bool)
    (hr : step cap s (Step.revoke m) = some r) : step cap r (Step.extend d i m') = none := by
  have := (revoke_ends cap s r m hr).2.2
  simp [step, this]

/-! ## Extension -/

/-- An extension is lawful only when the proclamation is in force, the President took the
initiative, Congress voted by a majority, and the condition holds. It adds `d` days, for any
`d` under the wording. -/
theorem extend_needs (cap : Option Nat) (s t : St) (d : Nat) (i m : Bool)
    (h : step cap s (Step.extend d i m) = some t) :
    s.inForce = true ∧ i = true ∧ m = true ∧ s.condition = true ∧ t.left = s.left + d := by
  simp [step] at h
  obtain ⟨⟨h1, h2, h3, h4, _⟩, h6⟩ := h
  subst h6
  exact ⟨h1, h2, h3, h4, rfl⟩

/-- The wording sets no limit on the length of one extension. -/
theorem extend_any_length (d : Nat) (s : St) (h1 : s.inForce = true) (h2 : s.condition = true) :
    step none s (Step.extend d true true) = some { s with left := s.left + d } := by
  simp [step, h1, h2, extOk]

end PhLaw.Const.MartialLaw
