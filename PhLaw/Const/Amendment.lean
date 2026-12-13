/-!
# Art. XVII: vote counts for amending the Constitution, joint or separate

The model counts votes under Art. XVII and nothing else. Choices:

* Exact integer arithmetic. A fraction `p/q` "of all its Members" is reached by `votes` out of
  `total` when `p * total ≤ q * votes`. Three-fourths is `3 * total ≤ 4 * votes`, two-thirds is
  `2 * total ≤ 3 * votes`. "A majority vote of all its Members" is more than half of all
  Members: `total < 2 * votes`.
* `s` is the number of Senators and `h` the number of Members of the House. `vs ≤ s` and `vh ≤ h`
  are the votes in favor. Abstentions and absences count as votes not in favor. The model takes
  "all its Members" to be the full size of the body: `s`, `h` or `s + h`. It does not model
  vacancies.
* The text of Sec. 1(1) and Sec. 3 says "a vote of three-fourths of all its Members" and "a vote
  of two-thirds of all its Members" and does not say whether the two Houses vote together or each
  alone. The model gives both readings and does not choose one. `passesJoint` counts
  `vs + vh` against `s + h`. `passesSeparate` needs the fraction in the Senate and in the House.
* Chamber sizes are parameters. The text names the Senate as "twenty-four Senators" (Art. VI
  Sec. 2) and the House as "not more than two hundred and fifty members, unless otherwise fixed
  by law" (Art. VI Sec. 5). `senateNamed` and `houseNamed` are the numbers the text itself names.
  Law may have fixed another House size since. The instances use only these two numbers.
* Sec. 2 (initiative): a district is its number of registered voters and the number of those who
  signed. "The total number of registered voters" is the sum over the districts, so every
  registered voter is in exactly one district. The model does not check that signers are at most
  registered voters. The five-year rule is on whole years: no authorized amendment before
  `ratification + 5`, and any two authorized amendments at least 5 years apart. The text does not
  say how to count the boundary day, and the model does not model days there.
* Sec. 4 (plebiscite): days are numbers. `a` is the day of approval (Sec. 1 route) or of the
  certification by the Commission on Elections (Sec. 2 route). The plebiscite day `p` is allowed
  when `a + 60 ≤ p ≤ a + 90`. "Not earlier than sixty days nor later than ninety days" is read
  as both ends included. The model does not count the votes cast at the plebiscite.
* Revision and amendment follow the same vote rule in Sec. 1, so the model does not tell them
  apart.
-/

namespace PhLaw.Const.Amendment

/-! ## Thresholds -/

/-- The rules of vote count in Art. XVII. -/
inductive Thresh where
  | threeFourths
  | twoThirds
  | majority
  deriving DecidableEq, Repr

/-- Whether `votes` of `total` Members reach the threshold. Exact integer arithmetic. -/
def reaches : Thresh → Nat → Nat → Bool
  | .threeFourths, votes, total => decide (3 * total ≤ 4 * votes)
  | .twoThirds, votes, total => decide (2 * total ≤ 3 * votes)
  | .majority, votes, total => decide (total < 2 * votes)

/-- The two Houses vote as one body: `vs + vh` of `s + h`. -/
def passesJoint (t : Thresh) (s h vs vh : Nat) : Bool := reaches t (vs + vh) (s + h)

/-- Each House votes alone and each must reach the threshold of its own Members. -/
def passesSeparate (t : Thresh) (s h vs vh : Nat) : Bool := reaches t vs s && reaches t vh h

/-- The Senate size the text names (Art. VI Sec. 2). -/
def senateNamed : Nat := 24

/-- The House size the text names (Art. VI Sec. 5): "not more than two hundred and fifty
members, unless otherwise fixed by law". Law may have fixed another size since. -/
def houseNamed : Nat := 250

/-! ## Joint reading -/

/-- Whenever the House alone holds three-fourths of all Members of both Houses, a joint
three-fourths vote passes with every House Member in favor and no Senator in favor. -/
theorem joint_zero_senators (s h : Nat) (hc : 3 * (s + h) ≤ 4 * h) :
    passesJoint .threeFourths s h 0 h = true := by
  simp [passesJoint, reaches]
  omega

/-- The condition of `joint_zero_senators` is the same as `3 * s ≤ h`, and without it the vote
with no Senator in favor and every House Member in favor does not pass. -/
theorem joint_zero_senators_iff (s h : Nat) :
    passesJoint .threeFourths s h 0 h = true ↔ 3 * s ≤ h := by
  simp [passesJoint, reaches]
  omega

/-- With the sizes the text names, a joint three-fourths vote passes with all 24 Senators not in
favor and all 250 House Members in favor. -/
theorem joint_named_sizes :
    passesJoint .threeFourths senateNamed houseNamed 0 houseNamed = true := by
  decide

/-! ## Separate reading -/

/-- With 24 Senators, if at least 7 Senators are not in favor, a three-fourths vote of each House
does not pass, for every House size and every House vote. -/
theorem separate_seven_block (h vs vh : Nat) (hv : vs ≤ senateNamed - 7) :
    passesSeparate .threeFourths senateNamed h vs vh = false := by
  have hv' : vs ≤ 17 := by simp [senateNamed] at hv; omega
  have : reaches .threeFourths vs senateNamed = false := by
    have e : senateNamed = 24 := rfl
    simp only [reaches, e]
    simp
    omega
  simp [passesSeparate, this]

/-- Six Senators not in favor do not block: 18 Senators in favor and the whole House pass, for
every House size. So 7 is the least number that blocks. -/
theorem separate_six_do_not_block (h : Nat) :
    passesSeparate .threeFourths senateNamed h 18 h = true := by
  simp [passesSeparate, reaches, senateNamed]
  omega

/-! ## Sec. 1 against Sec. 3 -/

/-- Any count that reaches three-fourths of `t` reaches two-thirds of `t`. -/
theorem reaches_three_fourths_two_thirds (v t : Nat) :
    reaches .threeFourths v t = true → reaches .twoThirds v t = true := by
  simp [reaches]
  omega

/-- Any count that reaches two-thirds of a positive `t` is a majority of `t`. -/
theorem reaches_two_thirds_majority (v t : Nat) (ht : 0 < t) :
    reaches .twoThirds v t = true → reaches .majority v t = true := by
  simp [reaches]
  omega

/-- Under the joint reading, every count that reaches three-fourths reaches two-thirds. -/
theorem joint_three_fourths_two_thirds (s h vs vh : Nat) :
    passesJoint .threeFourths s h vs vh = true → passesJoint .twoThirds s h vs vh = true :=
  reaches_three_fourths_two_thirds _ _

/-- Under the separate reading, every count that reaches three-fourths reaches two-thirds. -/
theorem separate_three_fourths_two_thirds (s h vs vh : Nat) :
    passesSeparate .threeFourths s h vs vh = true → passesSeparate .twoThirds s h vs vh = true := by
  simp only [passesSeparate, Bool.and_eq_true]
  intro ⟨a, b⟩
  exact ⟨reaches_three_fourths_two_thirds _ _ a, reaches_three_fourths_two_thirds _ _ b⟩

/-- With the named sizes, joint reading: 183 votes in favor reach two-thirds and do not reach
three-fourths. -/
theorem joint_two_thirds_only :
    passesJoint .twoThirds senateNamed houseNamed 0 183 = true ∧
    passesJoint .threeFourths senateNamed houseNamed 0 183 = false := by
  decide

/-- With the named sizes, separate reading: 16 Senators and 167 House Members in favor reach
two-thirds in each House and do not reach three-fourths. -/
theorem separate_two_thirds_only :
    passesSeparate .twoThirds senateNamed houseNamed 16 167 = true ∧
    passesSeparate .threeFourths senateNamed houseNamed 16 167 = false := by
  decide

/-! ## Sec. 2: the initiative -/

/-- A legislative district: its registered voters and the number of them who signed. -/
structure District where
  registered : Nat
  signed : Nat
  deriving DecidableEq, Repr

def sumRegistered : List District → Nat
  | [] => 0
  | d :: ds => d.registered + sumRegistered ds

def sumSigned : List District → Nat
  | [] => 0
  | d :: ds => d.signed + sumSigned ds

/-- At least twelve per centum of all registered voters signed. -/
def twelvePercent (ds : List District) : Bool :=
  decide (12 * sumRegistered ds ≤ 100 * sumSigned ds)

/-- Every district has at least three per centum of its registered voters. -/
def threePercentEach (ds : List District) : Bool :=
  ds.all fun d => decide (3 * d.registered ≤ 100 * d.signed)

/-- Every district has at least one registered voter. -/
def districtsPositive (ds : List District) : Bool :=
  ds.all fun d => decide (0 < d.registered)

/-- The petition meets both conditions of Sec. 2. The model also requires at least one registered
voter overall and in every district, so an empty list of districts or a district with no
registered voters does not pass by default. -/
def petitionOk (ds : List District) : Bool :=
  decide (0 < sumRegistered ds) && districtsPositive ds && twelvePercent ds &&
    threePercentEach ds

theorem petition_ok_iff (ds : List District) :
    petitionOk ds = true ↔ (0 < sumRegistered ds ∧ districtsPositive ds = true) ∧
      twelvePercent ds = true ∧ threePercentEach ds = true := by
  simp [petitionOk, and_assoc]

/-- Three per centum in every district does not give twelve per centum overall. -/
theorem three_each_not_twelve :
    ∃ ds, threePercentEach ds = true ∧ twelvePercent ds = false :=
  ⟨[⟨100, 3⟩], by decide, by decide⟩

/-- Twelve per centum overall does not give three per centum in every district. -/
theorem twelve_not_three_each :
    ∃ ds, twelvePercent ds = true ∧ threePercentEach ds = false :=
  ⟨[⟨100, 24⟩, ⟨100, 0⟩], by decide, by decide⟩

/-- Authorized amendment years under Sec. 2, after `prev`: the first is at least 5 years after
`prev`, and each is at least 5 years after the one before. `prev` starts as the year of
ratification. -/
def Spaced : Nat → List Nat → Prop
  | _, [] => True
  | prev, y :: ys => prev + 5 ≤ y ∧ Spaced y ys

/-- No authorized year is within 5 years of ratification. -/
theorem spaced_after_ratification (r : Nat) (ys : List Nat) (h : Spaced r ys) :
    ∀ y ∈ ys, r + 5 ≤ y := by
  induction ys generalizing r with
  | nil => intro y hy; simp at hy
  | cons z zs ih =>
    intro y hy
    obtain ⟨h1, h2⟩ := h
    simp only [List.mem_cons] at hy
    rcases hy with rfl | hy
    · exact h1
    · have := ih z h2 y hy
      omega

/-- Counting: if every authorized year is at most `n` and ratification is at most `n`, then
5 times the number of authorized amendments is at most `n - r`. -/
theorem spaced_count (r n : Nat) (ys : List Nat) (h : Spaced r ys) (hr : r ≤ n)
    (hn : ∀ y ∈ ys, y ≤ n) : r + 5 * ys.length ≤ n := by
  induction ys generalizing r with
  | nil => simpa using hr
  | cons z zs ih =>
    obtain ⟨h1, h2⟩ := h
    have hz : z ≤ n := hn z (by simp)
    have := ih z h2 hz (fun y hy => hn y (by simp [hy]))
    simp only [List.length_cons]
    omega

/-! ## Sec. 4: the plebiscite window -/

/-- `p` is a day on which the plebiscite may be held, `a` being the day of approval or of
certification. -/
def plebiscitePlace (a p : Nat) : Prop := a + 60 ≤ p ∧ p ≤ a + 90

/-- The days in the window, in order. -/
def windowDays (a : Nat) : List Nat := List.range' (a + 60) 31

theorem mem_windowDays (a p : Nat) : p ∈ windowDays a ↔ plebiscitePlace a p := by
  simp [windowDays, plebiscitePlace, List.mem_range'_1]
  omega

/-- The window has 31 days. -/
theorem window_has_31_days (a : Nat) : (windowDays a).length = 31 := by
  simp [windowDays]

end PhLaw.Const.Amendment
