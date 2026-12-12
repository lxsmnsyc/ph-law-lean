import PhLaw.Rpc
import PhLawTest.Mutation.Core
import PhLawTest.Mutation.Data

/-
Mutation tests for the replay check in `PhLaw/Rpc.lean`.

`history_ok` says the check passes. These theorems say it is not vacuous: break
the history in one of four ways and the check fails.

For each kind of mutant (`drop`, `swap`, `byte`, `date`):

- `<kind>_count`: the kernel builds the mutants from `steps` and counts them.
  The count equals the length of the generated hint list.
- `<kind>_proved`: the kernel checks the hint of every mutant that has one. The
  mutants whose hint holds are exactly the mutants that have a hint.
- `<kind>_rejected`: every mutant whose hint holds makes `checkSteps` on the
  mutated history `false`. It follows from `<kind>_proved`, `history_ok` and
  `mutant_rejected`.

A mutant with no hint is not proved rejected. `swap` has only such mutants:
swapping two edits on different articles gives the same state. The kernel does
not prove that. It proves `steps_distinct` (no step has two edits on one
article) and `swap_no_hints`; the claim that every swap is equivalent rests on
`steps_distinct` plus the argument in the outcome of the `mutation` node, not on
a commute proof.

`<kind>_all_hinted` and `swap_no_hints` stop the `<kind>_rejected` theorems
from holding vacuously: they fix which mutants have a hint. `<kind>_total`
ties each count to `edits` and `stepLaws`, not only to a literal.
-/
namespace PhLawTest.mutation

open PhLaw PhLaw.rpc

/-- The state the replay starts from. -/
def start : State := stateAt articles (date! 1932-01-01)

/-- The mutants are mutants of the real history: the laws of each step, joined,
are the step's edits. -/
theorem stepLaws_eq : stepLaws.map (fun ls => flat ls) = steps.map (·.edits) := by
  rfl

theorem drop_count : (dropMutants stepLaws).length = dropHints.length := by
  decide +kernel

theorem swap_count : (swapMutants stepLaws).length = swapHints.length := by
  decide +kernel

theorem byte_count : (byteMutants stepLaws).length = byteHints.length := by
  decide +kernel

theorem date_count : (dateMutants stepLaws).length = dateHints.length := by
  decide +kernel

theorem drop_proved :
    proved articles start steps (dropMutants stepLaws) dropHints = dropHints.map Option.isSome := by
  decide +kernel

theorem swap_proved :
    proved articles start steps (swapMutants stepLaws) swapHints = swapHints.map Option.isSome := by
  decide +kernel

theorem byte_proved :
    proved articles start steps (byteMutants stepLaws) byteHints = byteHints.map Option.isSome := by
  decide +kernel

theorem date_proved :
    proved articles start steps (dateMutants stepLaws) dateHints = dateHints.map Option.isSome := by
  decide +kernel

def distinct : List Nat → Bool
  | [] => true
  | x :: xs => !xs.contains x && distinct xs

/-- No step edits one article twice. So edits of one step commute, which is why
every swap is equivalent. -/
theorem steps_distinct : steps.all (fun st => distinct (st.edits.map Edit.pos)) = true := by
  decide +kernel

theorem drop_all_hinted : dropHints.all Option.isSome = true := by decide +kernel
theorem byte_all_hinted : byteHints.all Option.isSome = true := by decide +kernel
theorem date_all_hinted : dateHints.all Option.isSome = true := by decide +kernel
theorem swap_no_hints : swapHints.all Option.isNone = true := by decide +kernel

/-- One drop per edit. -/
theorem drop_total : dropHints.length = edits.length ∧ edits.length = 287 := by
  decide +kernel

/-- One byte change per `replace` and `insert`. -/
theorem byte_total :
    byteHints.length = (edits.filter fun e => match e with | .repeal _ => false | _ => true).length
      ∧ byteHints.length = 272 := by
  decide +kernel

/-- One swap per adjacent pair of edits in a step. -/
theorem swap_total :
    swapHints.length = (steps.map fun st => st.edits.length - 1).sum ∧ swapHints.length = 210 := by
  decide +kernel

/-- Each law moves back unless it is in the first step, and forward unless it
is in the last. -/
theorem date_total :
    dateHints.length = (stepLaws.map List.length).sum - (stepLaws.head?.map List.length).getD 0
      + ((stepLaws.map List.length).sum - (stepLaws.getLast?.map List.length).getD 0)
      ∧ dateHints.length = 163 := by
  decide +kernel

/-- Dropping any one edit of any step makes the check fail, when its hint says so. -/
theorem drop_rejected (i : Nat) (m : Mutant) (hm : (dropMutants stepLaws)[i]? = some m)
    (hf : (dropHints.map Option.isSome)[i]? = some true) :
    checkSteps articles start (mutate steps m.1 m.2) = false :=
  rejected_of articles start steps history_ok _ _ i m hm (drop_proved ▸ hf)

/-- Swapping two adjacent edits of a step. No swap has a hint today. -/
theorem swap_rejected (i : Nat) (m : Mutant) (hm : (swapMutants stepLaws)[i]? = some m)
    (hf : (swapHints.map Option.isSome)[i]? = some true) :
    checkSteps articles start (mutate steps m.1 m.2) = false :=
  rejected_of articles start steps history_ok _ _ i m hm (swap_proved ▸ hf)

/-- Changing one byte of the text of any `replace` or `insert`. -/
theorem byte_rejected (i : Nat) (m : Mutant) (hm : (byteMutants stepLaws)[i]? = some m)
    (hf : (byteHints.map Option.isSome)[i]? = some true) :
    checkSteps articles start (mutate steps m.1 m.2) = false :=
  rejected_of articles start steps history_ok _ _ i m hm (byte_proved ▸ hf)

/-- Moving any law to the date of the step before or after it. -/
theorem date_rejected (i : Nat) (m : Mutant) (hm : (dateMutants stepLaws)[i]? = some m)
    (hf : (dateHints.map Option.isSome)[i]? = some true) :
    checkSteps articles start (mutate steps m.1 m.2) = false :=
  rejected_of articles start steps history_ok _ _ i m hm (date_proved ▸ hf)

/-- A check of `mutate` against the real `checkSteps`, with no hint: the first
step is cheap to fail. Drops the first edit of the first date's edits. -/
theorem direct_drop_first :
    checkSteps articles start (mutate steps 0 ((flat (stepLaws.getD 0 [])).eraseIdx 0)) = false := by
  decide +kernel

/-- The same for a law moved to the date before it: the second step's law joins
the first step. -/
theorem direct_date_first :
    checkSteps articles start
      (mutate steps 0 (flat (stepLaws.getD 0 []) ++ (stepLaws.getD 1 []).getD 0 [])) = false := by
  decide +kernel

end PhLawTest.mutation
