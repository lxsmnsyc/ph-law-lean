import Lean.Elab.Command
import Lean.Meta.Eval
import PhLaw.Kernel.Article

/-
The elaborators: `text!`, `date!`, `⊨[date]`, `cite`, `#quote`, `#history` and
`register_instrument`.

`cite` searches the text in the elaborator, with GMP numbers at run time, and
gives the kernel only the offset it found. The kernel rechecks that one offset
with `decide +kernel`, so a wrong offset fails and nothing here is trusted.
-/
namespace PhLaw

open Lean Elab Term Meta Command

/-- An ISO date, `YYYY-MM-DD`. -/
declare_syntax_cat phdate
syntax num "-" num "-" num : phdate

/-! ### Names that only `Dump` and this file use -/

namespace Internal

/-- Leap years of the Gregorian calendar. -/
def isLeap (y : Nat) : Bool :=
  y % 4 == 0 && (y % 100 != 0 || y % 400 == 0)

/-- A real calendar date: month 1 to 12, day valid for the month and year. -/
def isValidDate (y m d : Nat) : Bool :=
  let days := if m == 2 then (if isLeap y then 29 else 28)
    else if m == 4 || m == 6 || m == 9 || m == 11 then 30 else 31
  1 ≤ m && m ≤ 12 && 1 ≤ d && d ≤ days

private def pad (n width : Nat) : String :=
  let s := toString n
  "".pushn '0' (width - s.length) ++ s

/-- `20260101` as `2026-01-01`. -/
def formatDate (d : Date) : String :=
  s!"{pad (d / 10000) 4}-{pad (d / 100 % 100) 2}-{pad (d % 100) 2}"

end Internal

open Internal

/-- `YYYYMMDD` for an ISO date. Needs a 4-digit year, 2-digit month and day,
and a date that exists. -/
private def parseDate : TSyntax `phdate → CoreM Date
  | `(phdate| $y:num - $m:num - $d:num) => do
    let text (n : TSyntax `num) := (n.raw.isLit? numLitKind).getD ""
    let (ys, ms, ds) := (text y, text m, text d)
    unless ys.length == 4 && ms.length == 2 && ds.length == 2
        && isValidDate y.getNat m.getNat d.getNat do
      throwError "date {ys}-{ms}-{ds} is not a valid ISO date (YYYY-MM-DD)"
    return y.getNat * 10000 + m.getNat * 100 + d.getNat
  | _ => throwUnsupportedSyntax

/-- `text! "..."` is `Text.mk len val` with both numbers computed here. It
never builds a `List` or a `String` term. -/
elab "text! " s:str : term => do
  let t := encodeText s.getString
  return mkApp2 (mkConst ``Text.mk) (mkRawNatLit t.len) (mkRawNatLit t.val)

/-- Shows `Text.mk 23 9712...` as `text!"..."` in messages. -/
@[app_unexpander Text.mk] def unexpandText : PrettyPrinter.Unexpander
  | `($_ $l:num $v:num) => `(text! $(Syntax.mkStrLit (decodeText ⟨l.getNat, v.getNat⟩)))
  | _ => throw ()

/-- `date! 2026-01-01` is the number `20260101`. -/
elab "date! " d:phdate : term => do
  let n ← parseDate d
  elabTerm (← `(($(quote n) : Date))) (some (mkConst ``Nat))

/-- `a ⊨[2026-01-01] "quote"`: the quote occurs in `a` as in force on that date. -/
syntax:50 term:51 " ⊨[" phdate "] " str : term

macro_rules
  | `($a ⊨[$d] $s) => `(ContainsAt $a (date! $d) (text! $s))

/-! ### Reading an article or provision in the elaborator -/

private structure Subject where
  /-- Article id or provision id, for messages. -/
  id : String
  /-- `some` for an `Article`, `none` for a `Provision`. -/
  history : Option (List Version)
  text : Option Text

private def elabSubject (a : Term) : TermElabM (Expr × Bool) := do
  let e ← elabTerm a none
  synthesizeSyntheticMVarsNoPostponing
  let e ← instantiateMVars e
  let ty ← whnf (← inferType e)
  if ty.isConstOf ``Article then return (e, true)
  if ty.isConstOf ``Provision then return (e, false)
  throwError "cite: expected an Article or a Provision, got a term of type{indentExpr ty}"

private unsafe def evalSubject (e : Expr) (isArticle : Bool) (d? : Option Date) :
    TermElabM Subject := do
  let textTy := mkApp (mkConst ``Option [0]) (mkConst ``Text)
  if isArticle then
    let id ← evalExpr String (mkConst ``String) (mkApp (mkConst ``Article.id) e)
    let hTy := mkApp (mkConst ``List [0]) (mkConst ``Version)
    let h ← evalExpr (List Version) hTy (mkApp (mkConst ``Article.history) e)
    let t ← match d? with
      | some d => evalExpr (Option Text) textTy (mkApp2 (mkConst ``Article.at) e (mkNatLit d))
      | none => pure none
    return ⟨id, some h, t⟩
  else
    if d?.isSome then
      throwError "cite: a provision has one version, so it takes no `at <date>`"
    let id ← evalExpr String (mkConst ``String) (mkApp (mkConst ``Provision.id) e)
    let t ← evalExpr Text (mkConst ``Text) (mkApp (mkConst ``Provision.text) e)
    return ⟨id, none, some t⟩

private def subjectName (s : Subject) : String :=
  if s.history.isSome then s!"Art. {s.id}" else s!"{s.id}"

private def onDate (d? : Option Date) : String :=
  match d? with
  | some d => s!" on {formatDate d}"
  | none => ""

/-- The byte offset of `q` in `t`, searched with `Nat` arithmetic at run time. -/
private def findOffset (q t : Text) : Option Nat := Id.run do
  if q.len > t.len then return none
  let mask := 1 <<< (8 * q.len)
  let mut u := t.val
  for i in [0:t.len - q.len + 1] do
    if u % mask == q.val then return some i
    u := u >>> 8
  return none

private def readSubject (a : Term) (d? : Option (TSyntax `phdate)) (needDate : Bool := true) :
    CommandElabM (Bool × Option Date × Subject) := do
  let date? ← d?.mapM fun d => liftCoreM (parseDate d)
  liftTermElabM do
    let (e, isArticle) ← elabSubject a
    let s ← unsafe evalSubject e isArticle date?
    if isArticle && needDate && date?.isNone then
      throwError "{subjectName s} has history, so it needs `at <date>`"
    return (isArticle, date?, s)

syntax (name := citeSays) "cite " ident " : " term (" at " phdate)? " says " str : command
syntax (name := citeRepealed) "cite " ident " : " term " at " phdate &" is " &"repealed" : command

@[command_elab citeSays] def elabCiteSays : CommandElab
  | `(cite $n:ident : $a:term $[at $d?]? says $s:str) => do
    let q := encodeText s.getString
    if q.len == 0 then throwError "cite: empty quote"
    let (isArticle, date?, subj) ← readSubject a d?
    let who := subjectName subj ++ onDate date?
    let some t := subj.text
      | throwError "cite: {who} has no text"
    let some i := findOffset q t
      | throwError "cite: {who} does not contain {repr s.getString}"
    -- The kernel checks only the offset found above.
    let iLit := Syntax.mkNumLit (toString i)
    if isArticle then
      let dn := date?.get!
      elabCommand (← `(theorem $n : ContainsAt $a $(quote dn) (text! $s) :=
        Exists.intro $iLit (by decide +kernel)))
    else
      elabCommand (← `(theorem $n : ContainsIn $a (text! $s) :=
        Exists.intro $iLit (by decide +kernel)))
  | _ => throwUnsupportedSyntax

@[command_elab citeRepealed] def elabCiteRepealed : CommandElab
  | `(cite $n:ident : $a:term at $d:phdate is repealed) => do
    let (isArticle, date?, subj) ← readSubject a (some d)
    unless isArticle do
      throwError "cite: a provision has one version and cannot be repealed"
    if subj.text.isSome then
      throwError "cite: {subjectName subj}{onDate date?} has text, so it is not repealed"
    elabCommand (← `(theorem $n : Article.at $a $(quote date?.get!) = none := by decide +kernel))
  | _ => throwUnsupportedSyntax

syntax (name := quoteCmd) "#quote " term (" at " phdate)? : command

@[command_elab quoteCmd] def elabQuote : CommandElab
  | `(#quote $a:term $[at $d?]?) => do
    let (_, date?, subj) ← readSubject a d?
    match subj.text with
    | some t => logInfo (decodeText t)
    | none => throwError "#quote: {subjectName subj}{onDate date?} has no text"
  | _ => throwUnsupportedSyntax

syntax (name := historyCmd) "#history " term : command

@[command_elab historyCmd] def elabHistory : CommandElab
  | `(#history $a:term) => do
    let (_, _, subj) ← readSubject a none (needDate := false)
    let some h := subj.history
      | throwError "#history: a provision has one version and no history"
    let mut lines := #[s!"{subjectName subj} has {h.length} versions:"]
    for v in h do
      match v.text with
      | some t => lines := lines.push s!"  {formatDate v.date}  {v.law}  text, {t.len} bytes"
      | none => lines := lines.push s!"  {formatDate v.date}  {v.law}  repealed"
    logInfo (String.intercalate "\n" lines.toList)
  | _ => throwUnsupportedSyntax

/-! ### Instruments -/

namespace Internal

/-- One registered article or provision of an instrument. -/
structure InstrumentEntry where
  instrument : String
  name : Name
  isArticle : Bool
  deriving Inhabited

initialize instrumentExt :
    SimplePersistentEnvExtension InstrumentEntry (Array InstrumentEntry) ←
  registerSimplePersistentEnvExtension {
    addEntryFn := Array.push
    addImportedFn := fun entries => entries.foldl (· ++ ·) #[] }

/-- Registered entries of `instrument`, in registration order. -/
def instrumentEntries (env : Environment) (instrument : String) : Array InstrumentEntry :=
  (instrumentExt.getState env).filter (·.instrument == instrument)

/-- Names of all registered instruments, sorted. -/
def instrumentNames (env : Environment) : Array String :=
  let all := (instrumentExt.getState env).foldl
    (fun acc e => if acc.contains e.instrument then acc else acc.push e.instrument) #[]
  all.qsort (· < ·)

end Internal

/-- The id and history of the article `name`, read in the elaborator. -/
private unsafe def evalHistory (name : Name) : TermElabM (String × List Version) := do
  let id ← evalExpr String (mkConst ``String) (mkApp (mkConst ``Article.id) (mkConst name))
  let hTy := mkApp (mkConst ``List [0]) (mkConst ``Version)
  let h ← evalExpr (List Version) hTy (mkApp (mkConst ``Article.history) (mkConst name))
  return (id, h)

/-- `Article.at` takes the last version dated on or before the day, so the
dates must strictly increase. -/
private def checkOrdered (id : String) : List Version → Option String
  | v :: w :: rest =>
    if v.date < w.date then checkOrdered id (w :: rest)
    else some s!"Art. {id} has dates {formatDate v.date} then {formatDate w.date}, so its history is not in strictly increasing order"
  | _ => none

syntax (name := registerInstrument)
  "register_instrument " str " [" ident,*,? "]" : command

@[command_elab registerInstrument] def elabRegisterInstrument : CommandElab
  | `(register_instrument $inst:str [$ids,*]) => do
    for id in ids.getElems do
      let name ← liftCoreM (realizeGlobalConstNoOverloadWithInfo id)
      let info ← getConstInfo name
      let isArticle ←
        if info.type.isConstOf ``Article then pure true
        else if info.type.isConstOf ``Provision then pure false
        else throwErrorAt id "register_instrument: {name} is not an Article or a Provision"
      if isArticle then
        let (aid, h) ← liftTermElabM (unsafe evalHistory name)
        if let some msg := checkOrdered aid h then
          throwErrorAt id "register_instrument: {msg}"
      modifyEnv fun env =>
        instrumentExt.addEntry env ⟨inst.getString, name, isArticle⟩
  | _ => throwUnsupportedSyntax

end PhLaw
