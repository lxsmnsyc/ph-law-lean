import PhLaw.Const
import PhLaw.Const.MartialLaw

/-!
# Art. VII Sec. 18: martial law and the writ of habeas corpus

Each finding is a theorem about the state machine in `PhLaw.Const.MartialLaw`, for all
sequences of steps, with `cite`s for the words it rests on. The model has one proclamation kind
for martial law and for the suspension of the privilege of the writ, one flag for "invasion or
rebellion, when the public safety requires it", and flags for the President's initiative and the
vote of Congress. It does not count Members, name who decides the condition, or say what a
court may do. The report, the convening of Congress, the review and the 3-day charge are not
steps that end the proclamation: the wording gives them no such effect.
-/

namespace PhLaw.Findings.ConstMartialLaw
open PhLaw PhLaw.Const.MartialLaw

cite sixty_days : const.art7.sec18 says "for a period not exceeding sixty days"
cite condition : const.art7.sec18 says "In case of invasion or rebellion, when the public safety requires it"
cite report_48h : const.art7.sec18 says "Within forty-eight hours from the proclamation of martial law or the suspension of the privilege of the writ of habeas corpus, the President shall submit a report in person or in writing to the Congress."
cite revoke_majority : const.art7.sec18 says "The Congress, voting jointly, by a vote of at least a majority of all its Members in regular or special session, may revoke such proclamation or suspension"
cite revoke_final : const.art7.sec18 says "which revocation shall not be set aside by the President"
cite extend_initiative : const.art7.sec18 says "Upon the initiative of the President, the Congress may, in the same manner, extend such proclamation or suspension"
cite extend_period : const.art7.sec18 says "for a period to be determined by the Congress, if the invasion or rebellion shall persist and public safety requires it"
cite convene_24h : const.art7.sec18 says "The Congress, if not in session, shall, within twenty-four hours following such proclamation or suspension, convene in accordance with its rules without need of a call"
cite review_30d : const.art7.sec18 says "must promulgate its decision thereon within thirty days from its filing"
cite charged_3d : const.art7.sec18 says "shall be judicially charged within three days, otherwise he shall be released"

/-- One proclamation, with no extension, covers at most 60 days: after the proclamation and any
number of ticks, reports, revocations and expiries, the days run and the days left add up to at
most 60. -/
theorem first_proclamation (d : Nat) (xs : List Step) (s t : St) (hs : s.inForce = false)
    (hp : ∀ x ∈ xs, Plain x = true) (hr : run none s (Step.proclaim d :: xs) = some t) :
    t.days + t.left ≤ 60 :=
  first_proclamation_at_most_60 none d xs s t hs hp hr

/-- For every `n`, a lawful sequence leaves the proclamation in force after more than `n` days.
A single extension of `n` days is enough, and no report step is needed. -/
theorem no_cap (n : Nat) :
    ∃ (xs : List Step) (t : St), Lawful none St.init xs ∧ run none St.init xs = some t ∧
      t.inForce = true ∧ n < t.days ∧ ∀ x ∈ xs, x ≠ Step.report :=
  no_cap_one_extension n

/-- The same holds when every extension is at most 60 days and every step is also lawful under
the wording. -/
theorem no_cap_with_capped_extensions (n : Nat) :
    ∃ (xs : List Step) (t : St), Lawful (some 60) St.init xs ∧ Lawful none St.init xs ∧
      run (some 60) St.init xs = some t ∧ t.inForce = true ∧ n < t.days := by
  obtain ⟨xs, t, h1, h2, h3, h4⟩ := no_cap_capped_extensions n
  refine ⟨xs, t, h1, ?_, h2, h3, h4⟩
  simp [Lawful, run_cap_mono 60 xs _ t h2]

/-- An extension is lawful only with the President's initiative, a majority vote of Congress and
the condition, and it adds `d` days for any `d`. Extension takes the joint majority vote through
"in the same manner" in the text. -/
theorem extension_conditions (s t : St) (d : Nat) (i m : Bool)
    (h : step none s (Step.extend d i m) = some t) :
    s.inForce = true ∧ i = true ∧ m = true ∧ s.condition = true ∧ t.left = s.left + d :=
  extend_needs none s t d i m h

/-- After a revocation, a step that puts a proclamation in force is a new proclamation of at
most 60 days, which needs the condition again. -/
theorem revocation_stands (s r t : St) (m : Bool) (x : Step)
    (hr : step none s (Step.revoke m) = some r) (h : step none r x = some t)
    (ht : t.inForce = true) :
    ∃ d, x = Step.proclaim d ∧ d ≤ 60 ∧ r.condition = true :=
  revoked_needs_new_proclamation none s r t m x hr h ht

/-- No extension is lawful after a revocation. -/
theorem revoked_no_extension (s r : St) (m : Bool) (d : Nat) (i m' : Bool)
    (hr : step none s (Step.revoke m) = some r) : step none r (Step.extend d i m') = none :=
  revoked_not_extendable none s r m d i m' hr

end PhLaw.Findings.ConstMartialLaw
