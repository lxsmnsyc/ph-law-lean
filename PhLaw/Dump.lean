import Lean
import PhLaw.Kernel

/-
`lake exe dump <instrument> [--at <date>]`: prints a registered instrument as
JSON, in the edit-format version shape. Keys are sorted, the file is indented
2 spaces, non-ASCII stays UTF-8 and the output ends with a newline.
-/
open Lean PhLaw PhLaw.Internal

/-- A JSON string the way Python's `json.dumps(ensure_ascii=False)` writes it. -/
def jsonString (s : String) : String := Id.run do
  let mut out := "\""
  for c in s.toList do
    if c == '"' then out := out ++ "\\\""
    else if c == '\\' then out := out ++ "\\\\"
    else if c == '\n' then out := out ++ "\\n"
    else if c == '\r' then out := out ++ "\\r"
    else if c == '\t' then out := out ++ "\\t"
    else if c.toNat == 8 then out := out ++ "\\b"
    else if c.toNat == 12 then out := out ++ "\\f"
    else if c.toNat < 32 then
      let h := String.ofList (Nat.toDigits 16 c.toNat)
      out := out ++ "\\u" ++ "".pushn '0' (4 - h.length) ++ h
    else out := out.push c
  return out ++ "\""

/-- One entry, `{heading, id, text}`. `text` is `null` for a repealed article. -/
def renderEntry (id heading : String) (text : Option Text) : String :=
  let t := match text with
    | some t => jsonString (decodeText t)
    | none => "null"
  s!"    \{\n      \"heading\": {jsonString heading},\n      \"id\": {jsonString id},\n      \"text\": {t}\n    }"

def renderDoc (date? : Option Date) (entries : Array String) : String :=
  let body := if entries.isEmpty then "[]"
    else "[\n" ++ ",\n".intercalate entries.toList ++ "\n  ]"
  match date? with
  | some d => s!"\{\n  \"articles\": {body},\n  \"date\": \"{formatDate d}\"\n}\n"
  | none => s!"\{\n  \"articles\": {body}\n}\n"

/-- `2026-01-01` as `20260101`. Same rule as `date!`. -/
def parseIsoDate (s : String) : Option Date :=
  match s.splitOn "-" with
  | [ys, ms, ds] =>
    match ys.toNat?, ms.toNat?, ds.toNat? with
    | some y, some m, some d =>
      if ys.length == 4 && ms.length == 2 && ds.length == 2 && isValidDate y m d
      then some (y * 10000 + m * 100 + d) else none
    | _, _, _ => none
  | _ => none

/-- The heading of the version in force on `d`. -/
def heading (a : Article) (d : Date) : String :=
  a.history.foldl (fun acc (v : Version) => if v.date ≤ d then v.heading else acc) ""

unsafe def dump (instrument : String) (when? : Option Date) : IO UInt32 := do
  initSearchPath (← findSysroot)
  enableInitializersExecution
  -- The hand-written stub in PhLawTest is dumpable too. It is not part of PhLaw.
  let env ← try importModules #[{ module := `PhLaw }, { module := `PhLawTest.Stub }] {} 0 (loadExts := true)
    catch e => do IO.eprintln s!"dump: {e}"; importModules #[{ module := `PhLaw }] {} 0 (loadExts := true)
  -- Imported entries arrive in module load order, which changes when any module
  -- imports a single title. Order by module name, then by position in the module.
  let modules := env.header.moduleNames
  let mut keyed : Array (String × Nat × InstrumentEntry) := #[]
  for e in instrumentEntries env instrument do
    let m := match env.getModuleIdxFor? e.name with
      | some i => (modules[i.toNat]!).toString
      | none => ""
    keyed := keyed.push (m, keyed.size, e)
  let sorted := keyed.qsort fun (m₁, i₁, _) (m₂, i₂, _) => m₁ < m₂ || (m₁ == m₂ && i₁ < i₂)
  let mut entries : Array InstrumentEntry := #[]
  for (_, _, e) in sorted do
    entries := entries.push e
  if entries.isEmpty then
    IO.eprintln s!"dump: no instrument named {instrument}. Registered: {instrumentNames env}"
    return 1
  let hasHistory := entries.any (·.isArticle)
  if hasHistory && when?.isNone then
    IO.eprintln s!"dump: {instrument} has history, so --at <date> is required"
    return 1
  if !hasHistory && when?.isSome then
    IO.eprintln s!"dump: {instrument} has one version, so --at is not allowed"
    return 1
  let mut out : Array String := #[]
  for e in entries do
    if e.isArticle then
      let a ← IO.ofExcept (env.evalConst Article {} e.name)
      let d := when?.get!
      -- Before its first version the article does not exist yet.
      if a.history.any (fun (v : Version) => v.date ≤ d) then
        out := out.push (renderEntry a.id (heading a d) (a.at d))
    else
      let p ← IO.ofExcept (env.evalConst Provision {} e.name)
      out := out.push (renderEntry p.id p.heading (some p.text))
  IO.print (renderDoc when? out)
  return 0

unsafe def main (args : List String) : IO UInt32 := do
  match args with
  | [i] => dump i none
  | [i, "--at", d] =>
    match parseIsoDate d with
    | some d => dump i (some d)
    | none =>
      IO.eprintln s!"dump: {d} is not an ISO date (YYYY-MM-DD)"
      return 1
  | _ =>
    IO.eprintln "usage: lake exe dump <instrument> [--at YYYY-MM-DD]"
    return 1
