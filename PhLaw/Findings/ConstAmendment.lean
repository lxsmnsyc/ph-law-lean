import PhLaw.Const
import PhLaw.Const.Amendment

/-!
# Art. XVII: vote counts, joint or separate

Each finding is a theorem about the arithmetic model in `PhLaw.Const.Amendment`, with `cite`s
for the words it rests on. Sec. 1(1) and Sec. 3 say "a vote of three-fourths of all its
Members" and "a vote of two-thirds of all its Members". They do not say whether the two Houses
vote together or each alone, and the model gives both readings without choosing one. Art. VII
Sec. 18 says "voting jointly" outright, and Art. XVII does not. The model takes "all its
Members" to be the full size of the body. Chamber sizes are parameters. The instances use the
sizes the text itself names: twenty-four Senators and a House of "not more than two hundred and
fifty members, unless otherwise fixed by law". Law may have fixed another House size since, and
no other number is used.
-/

namespace PhLaw.Findings.ConstAmendment
open PhLaw PhLaw.Const.Amendment

cite sec1_three_fourths : const.art17.sec1 says "The Congress, upon a vote of three-fourths of all its Members"
cite sec1_proposers : const.art17.sec1 says "Any amendment to, or revision of, this Constitution may be proposed by"
cite sec3_two_thirds : const.art17.sec3 says "The Congress may, by a vote of two-thirds of all its Members, call a constitutional convention"
cite sec3_majority : const.art17.sec3 says "by a majority vote of all its Members, submit to the electorate the question of calling such a convention"
cite jointly_art7 : const.art7.sec18 says "The Congress, voting jointly, by a vote of at least a majority of all its Members"
cite senate_size : const.art6.sec2 says "The Senate shall be composed of twenty-four Senators"
cite house_size : const.art6.sec5 says "The House of Representatives shall be composed of not more than two hundred and fifty members, unless otherwise fixed by law"
cite initiative_12 : const.art17.sec2 says "upon a petition of at least twelve per centum of the total number of registered voters"
cite initiative_3 : const.art17.sec2 says "of which every legislative district must be represented by at least three per centum of the registered voters therein"
cite five_years : const.art17.sec2 says "No amendment under this section shall be authorized within five years following the ratification of this Constitution nor oftener than once every five years thereafter."
cite plebiscite_1 : const.art17.sec4 says "which shall be held not earlier than sixty days nor later than ninety days after the approval of such amendment or revision"
cite plebiscite_2 : const.art17.sec4 says "which shall be held not earlier than sixty days nor later than ninety days after the certification by the Commission on Elections of the sufficiency of the petition"

/-- Joint reading, any chamber sizes: when the House alone holds three-fourths of all Members of
both Houses, a joint three-fourths vote passes with no Senator in favor and every House Member in
favor. The condition is the same as `3 * s ≤ h`. -/
theorem joint_zero_senators (s h : Nat) (hc : 3 * (s + h) ≤ 4 * h) :
    passesJoint .threeFourths s h 0 h = true :=
  PhLaw.Const.Amendment.joint_zero_senators s h hc

/-- The same condition is also necessary for that vote. -/
theorem joint_zero_senators_iff (s h : Nat) :
    passesJoint .threeFourths s h 0 h = true ↔ 3 * s ≤ h :=
  PhLaw.Const.Amendment.joint_zero_senators_iff s h

/-- Joint reading with the sizes the text names (24 Senators, 250 House Members): no Senator in
favor and every House Member in favor passes three-fourths of all Members. -/
theorem joint_named_sizes :
    passesJoint .threeFourths senateNamed houseNamed 0 houseNamed = true :=
  PhLaw.Const.Amendment.joint_named_sizes

/-- Separate reading, 24 Senators, any House size: 7 or more Senators not in favor block
three-fourths of each House, whatever the House votes. -/
theorem separate_seven_block (h vs vh : Nat) (hv : vs ≤ senateNamed - 7) :
    passesSeparate .threeFourths senateNamed h vs vh = false :=
  PhLaw.Const.Amendment.separate_seven_block h vs vh hv

/-- Six Senators not in favor do not block, for any House size, when every House Member is in
favor. -/
theorem separate_six_do_not_block (h : Nat) :
    passesSeparate .threeFourths senateNamed h 18 h = true :=
  PhLaw.Const.Amendment.separate_six_do_not_block h

/-- Joint reading: every count that reaches three-fourths reaches two-thirds. -/
theorem joint_three_fourths_two_thirds (s h vs vh : Nat) :
    passesJoint .threeFourths s h vs vh = true → passesJoint .twoThirds s h vs vh = true :=
  PhLaw.Const.Amendment.joint_three_fourths_two_thirds s h vs vh

/-- Separate reading: every count that reaches three-fourths reaches two-thirds. -/
theorem separate_three_fourths_two_thirds (s h vs vh : Nat) :
    passesSeparate .threeFourths s h vs vh = true → passesSeparate .twoThirds s h vs vh = true :=
  PhLaw.Const.Amendment.separate_three_fourths_two_thirds s h vs vh

/-- With the named sizes, joint reading: 183 votes in favor reach two-thirds and not
three-fourths. -/
theorem joint_two_thirds_only :
    passesJoint .twoThirds senateNamed houseNamed 0 183 = true ∧
    passesJoint .threeFourths senateNamed houseNamed 0 183 = false :=
  PhLaw.Const.Amendment.joint_two_thirds_only

/-- With the named sizes, separate reading: 16 Senators and 167 House Members in favor reach
two-thirds of each House and not three-fourths. -/
theorem separate_two_thirds_only :
    passesSeparate .twoThirds senateNamed houseNamed 16 167 = true ∧
    passesSeparate .threeFourths senateNamed houseNamed 16 167 = false :=
  PhLaw.Const.Amendment.separate_two_thirds_only

/-- Three per centum in every district does not give twelve per centum overall. -/
theorem three_each_not_twelve :
    ∃ ds, threePercentEach ds = true ∧ twelvePercent ds = false :=
  PhLaw.Const.Amendment.three_each_not_twelve

/-- Twelve per centum overall does not give three per centum in every district. -/
theorem twelve_not_three_each :
    ∃ ds, twelvePercent ds = true ∧ threePercentEach ds = false :=
  PhLaw.Const.Amendment.twelve_not_three_each

/-- A petition meets Sec. 2 in the model when it meets both percentages and, as a model
assumption, has registered voters overall and in every district. -/
theorem petition_ok_iff (ds : List District) :
    petitionOk ds = true ↔ (0 < sumRegistered ds ∧ districtsPositive ds = true) ∧
      twelvePercent ds = true ∧ threePercentEach ds = true :=
  PhLaw.Const.Amendment.petition_ok_iff ds

/-- No authorized year is within 5 years of ratification. -/
theorem five_years_after_ratification (r : Nat) (ys : List Nat) (h : Spaced r ys) :
    ∀ y ∈ ys, r + 5 ≤ y :=
  PhLaw.Const.Amendment.spaced_after_ratification r ys h

/-- When authorized years are at least 5 apart and all at most `n`, 5 times the count of
authorized amendments is at most `n - r`. -/
theorem five_years_count (r n : Nat) (ys : List Nat) (h : Spaced r ys) (hr : r ≤ n)
    (hn : ∀ y ∈ ys, y ≤ n) : r + 5 * ys.length ≤ n :=
  PhLaw.Const.Amendment.spaced_count r n ys h hr hn

/-- A plebiscite day is in the window exactly when it is a day of the 31-day list. -/
theorem plebiscite_window_days (a p : Nat) : p ∈ windowDays a ↔ plebiscitePlace a p :=
  PhLaw.Const.Amendment.mem_windowDays a p

/-- The plebiscite window has 31 days. -/
theorem plebiscite_window_31 (a : Nat) : (windowDays a).length = 31 :=
  PhLaw.Const.Amendment.window_has_31_days a

end PhLaw.Findings.ConstAmendment
