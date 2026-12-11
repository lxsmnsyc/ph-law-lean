/-
Prototype of `text!`, `date!` and `cite` on the base-256 `Nat` encoding.

The elaborator finds the byte offset of the quote. The kernel checks only
that offset with `decide +kernel`. Run: `lake env lean spike/CiteNat.lean`.
-/
import Lean
open Lean Elab Term Meta Command

namespace Spike

/-- UTF-8 bytes of a text as one number, little endian: byte `i` is
base-256 digit `i`. `len` is the byte count. It is stored because the kernel
computes `Nat.log2` without GMP. -/
structure Text where
  len : Nat
  val : Nat
  deriving DecidableEq

/-- `YYYYMMDD`. -/
abbrev Date := Nat

def encodeText (s : String) : Text := Id.run do
  let b := s.toUTF8
  let mut n : Nat := 0
  for i in [0:b.size] do
    n := n * 256 + (b.get! (b.size - 1 - i)).toNat
  return ⟨b.size, n⟩

def decodeText (t : Text) : String := Id.run do
  let mut b : ByteArray := .empty
  let mut m := t.val
  for _ in [0:t.len] do
    b := b.push (m % 256).toUInt8
    m := m / 256
  return String.fromUTF8! b

elab "text!" s:str : term => do
  let t := encodeText s.getString
  return mkApp2 (mkConst ``Text.mk) (mkRawNatLit t.len) (mkRawNatLit t.val)

/-- Shows `Text.mk 23 9712...` as `text! "..."` in messages. -/
@[app_unexpander Text.mk] def unexpandText : PrettyPrinter.Unexpander
  | `($_ $l:num $v:num) => `(text! $(Syntax.mkStrLit (decodeText ⟨l.getNat, v.getNat⟩)))
  | _ => throw ()

syntax "date! " num "-" num "-" num : term
macro_rules
  | `(date! $y - $m - $d) =>
    let n := y.getNat * 10000 + m.getNat * 100 + d.getNat
    `(($(Syntax.mkNumLit (toString n)) : Date))

/-- The quote `q` sits at byte offset `i` of `t`. -/
def containsAt (q t : Text) (i : Nat) : Bool :=
  decide (i + q.len ≤ t.len) && (t.val >>> (8 * i)) % (1 <<< (8 * q.len)) == q.val

def natSearch (q mask : Nat) : Nat → Nat → Bool
  | 0, t => t % mask == q
  | k + 1, t => t % mask == q || natSearch q mask k (t >>> 8)

/-- Full search, for the `Decidable` instance behind `⊨`. -/
def contains (q t : Text) : Bool :=
  decide (q.len ≤ t.len) && natSearch q.val (1 <<< (8 * q.len)) (t.len - q.len) t.val

structure Article where
  id : String
  history : List (Date × Option Text)

def article (id : String) (h : List (Date × Option Text)) : Article := ⟨id, h⟩

/-- The text in force on `d`: the last version dated on or before `d`. -/
def Article.at (a : Article) (d : Date) : Option Text :=
  a.history.foldl (fun acc (v : Date × Option Text) => if v.1 ≤ d then v.2 else acc) none

def ContainsAt (a : Article) (d : Date) (s : Text) : Prop :=
  ∃ i, ((a.at d).map fun t => containsAt s t i) = some true

/-- Search in the elaborator, at run time with GMP numbers. -/
def findOffset (q t : Text) : Option Nat := Id.run do
  if q.len > t.len then return none
  let mask := 1 <<< (8 * q.len)
  let mut u := t.val
  for i in [0:t.len - q.len + 1] do
    if u % mask == q.val then return some i
    u := u >>> 8
  return none

syntax "cite " ident " : " term " at " term " says " str : command

elab_rules : command
  | `(cite $n:ident : $a:term at $d:term says $s:str) => do
    let q := encodeText s.getString
    -- Evaluate the article's text on the date in the elaborator.
    let (t?, aid) ← liftTermElabM do
      let ty := mkApp (mkConst ``Option [0]) (mkConst ``Text)
      let e ← instantiateMVars (← elabTerm (← `(Article.at $a $d)) (some ty))
      let t? ← unsafe evalExpr (Option Text) ty e
      let idE ← instantiateMVars (← elabTerm (← `(Article.id $a)) (some (mkConst ``String)))
      let aid ← unsafe evalExpr String (mkConst ``String) idE
      return (t?, aid)
    let some t := t?
      | throwError "cite: Art. {aid} has no text on {d}"
    let some i := findOffset q t
      | throwError "cite: Art. {aid} on {d} does not contain {repr s.getString}"
    -- The kernel checks only the offset the elaborator found.
    let iLit := Syntax.mkNumLit (toString i)
    elabCommand (← `(theorem $n : ContainsAt $a $d (text! $s) :=
      Exists.intro $iLit (by decide +kernel)))

end Spike

open Spike

def art12 : Article := article "12" [
  (date! 1932-01-01, some (text! "The following are exempt from criminal liability: 1. An imbecile or an insane person. 2. A person under nine years of age.")),
  (date! 2006-05-20, some (text! "The following are exempt from criminal liability: 1. An imbecile or an insane person. 2. A person under fifteen years of age."))]

cite age_nine : art12 at date! 1990-01-01 says "under nine years of age"
cite age_fifteen : art12 at date! 2026-01-01 says "under fifteen years of age"

#print axioms age_nine

/-- error: cite: Art. 12 on date! 2026-01-01 does not contain "under nine years of age" -/
#guard_msgs in
cite age_bad : art12 at date! 2026-01-01 says "under nine years of age"

/-- error: cite: Art. 12 has no text on date! 1900-01-01 -/
#guard_msgs in
cite age_early : art12 at date! 1900-01-01 says "imbecile"

-- A wrong offset fails in the kernel, so the hint is not trusted.
/--
error: Tactic `decide` proved that the proposition
  Option.map (fun t => containsAt (text!"under nine years of age") t 60) (art12.at 19900101) = some true
is false
-/
#guard_msgs in
theorem bad_offset : ContainsAt art12 (date! 1990-01-01) (text! "under nine years of age") :=
  Exists.intro 60 (by decide +kernel)

-- The full search behind `⊨`, for theorems that combine quotes.
example : (art12.at (date! 1990-01-01)).map (contains (text! "insane person")) = some true := by
  decide +kernel
