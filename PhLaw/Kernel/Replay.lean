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

/-- Applies one edit, or `none` when the state is not what the edit expects. -/
def Edit.apply : Edit → State → Option State
  | .replace p t, s => if p < s.length then some (s.set p (some t)) else none
  | .insert p t, s =>
    match s[p]? with
    | some none => some (s.set p (some t))
    | _ => none
  | .repeal p, s =>
    match s[p]? with
    | some (some _) => some (s.set p none)
    | _ => none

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

/-- Every listed position is touched by some edit in `es`. -/
def touchesAll (es : List Edit) (ps : List Nat) : Bool :=
  ps.all (fun p => es.any (fun e => e.pos == p))

end PhLaw
