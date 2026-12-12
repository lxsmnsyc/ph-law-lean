import PhLaw.Nirc

/-!
# Findings on the National Internal Revenue Code's amendment history

Timeline facts over the 339 sections of `PhLaw.nirc` and their 33 dated versions
(1998-01-01 to 2026-04-09). A dated version is a date on which a law touched
the section, counting the base text of 1998-01-01 (RA 8424) and the first text
of a section a later law inserted.
-/
namespace PhLaw.Findings.NircHistory
open PhLaw

/-! ## Helpers -/

/-- The number of versions, over every section, made by `law`. -/
def lawCount (law : String) : Nat :=
  nirc.articles.foldl (fun n a => n + (a.history.filter (fun v => decide (v.law = law))).length) 0

/-- The number of versions, over every section, dated `d`. -/
def dateCount (d : Date) : Nat :=
  nirc.articles.foldl (fun n a => n + (a.history.filter (fun v => decide (v.date = d))).length) 0

/-- The date of the first version of a section. -/
def firstDate (a : Article) : Date :=
  match a.history with
  | [] => 0
  | v :: _ => v.date

/-- The law of the first version of a section. -/
def firstLaw (a : Article) : String :=
  match a.history with
  | [] => ""
  | v :: _ => v.law

/-- The last version of a section is a repeal. -/
def endsRepealed (a : Article) : Bool :=
  match a.history.getLast? with
  | some v => v.text.isNone
  | none => false

/-- The law of the last version of a section. -/
def lastLaw (a : Article) : String :=
  match a.history.getLast? with
  | some v => v.law
  | none => ""

/-- Dates strictly increase along a history. -/
def datesIncrease : List Version → Bool
  | a :: b :: rest => decide (a.date < b.date) && datesIncrease (b :: rest)
  | _ => true

/-- No version has the text of any earlier version in the same history. -/
def noChangeBack : List Version → Bool
  | a :: rest => rest.all (fun b => decide (b.text ≠ a.text)) && noChangeBack rest
  | [] => true

/-- The law of the version of `a` dated `d`, if there is one. -/
def lawOn (a : Article) (d : Date) : Option String :=
  (a.history.find? (fun v => decide (v.date = d))).map (fun v => v.law)

/-- Only the last version of a history may be a repeal. -/
def repealOnlyLast : List Version → Bool
  | a :: b :: rest => !a.text.isNone && repealOnlyLast (b :: rest)
  | _ => true

/-! ## The code has 339 sections and 292 of them were in the base text -/

/-- `nirc.articles` has 339 sections. 292 have a first stored version dated 1998-01-01 made by
RA 8424, and 47 have a first stored version dated after 1998-01-01. -/
theorem section_counts :
    nirc.articles.length = 339 ∧
    (nirc.articles.filter (fun a => decide (firstDate a = 19980101 ∧ firstLaw a = "ra8424"))).length = 292 ∧
    (nirc.articles.filter (fun a => decide (firstDate a > 19980101))).length = 47 := by
  decide +kernel

/-! ## Sections changed most often -/

/-- Sec. 109 has 11 dated versions, Sec. 27 has 10 and Sec. 34 has 9. No section
has more than 11. -/
theorem sec109_most_versions :
    nirc.sec109.history.length = 11 ∧ nirc.sec27.history.length = 10 ∧
    nirc.sec34.history.length = 9 ∧
    nirc.articles.all (fun a => decide (a.history.length ≤ 11)) = true := by
  decide +kernel

/-- Exactly one section (Sec. 109) has 11 dated versions, and exactly one more
(Sec. 27) has 10. -/
theorem sec109_only_section_with_eleven :
    (nirc.articles.filter (fun a => decide (a.history.length = 11))).length = 1 ∧
    (nirc.articles.filter (fun a => decide (a.history.length = 10))).length = 1 := by
  decide +kernel

/-! ## Laws that touched the most sections -/

/-- The 34 laws that made a version: the base text and the 33 amending laws. -/
def lawIds : List String := [
  "ra8424", "ra9224", "ra9238", "ra9243", "ra9294", "ra9334", "ra9337", "ra9361", "ra9504",
  "ra9648", "ra10001", "ra10021", "ra10026", "ra10351", "ra10378", "ra10653", "ra10864",
  "ra10963", "ra11213", "ra11256", "ra11346", "ra11467", "ra11534", "ra11590", "ra11635",
  "ra11976", "ra12001", "ra12023", "ra12066", "ra12214", "ra12235", "ra12079", "ra12253", "ra12316"]

/-- Every version of every section was made by one of the 34 laws in `lawIds`. -/
theorem lawIds_complete :
    nirc.articles.all (fun a => a.history.all (fun v => lawIds.contains v.law)) = true := by
  decide +kernel

/-- RA 10963 (TRAIN) has 80 versions: 72 amendments or repeals of sections in force and
8 new sections. RA 11976 has 40 and RA 12066 has 29. Apart from the base text (RA 8424),
no law has more than 80 versions (by `lawIds_complete`, `lawIds` lists every law). -/
theorem train_touched_most_sections :
    lawCount "ra10963" = 80 ∧ lawCount "ra11976" = 40 ∧ lawCount "ra12066" = 29 ∧
    lawIds.all (fun l => decide (l = "ra8424" ∨ lawCount l ≤ 80)) = true := by
  decide +kernel

/-- Apart from the base text (RA 8424), RA 10963 is the only law with more than 40 versions. -/
theorem train_only_law_above_forty :
    lawIds.all (fun l => decide (l = "ra8424" ∨ l = "ra10963" ∨ lawCount l ≤ 40)) = true := by
  decide +kernel

/-! ## Sections not amended since 1998 -/

/-- 159 sections have one version only, the base text of 1998-01-01 (RA 8424). Another
35 have one version only, made after 1998 when a law inserted them. -/
theorem untouched_since_base :
    (nirc.articles.filter (fun a => decide (a.history.length = 1 ∧ firstDate a = 19980101))).length = 159 ∧
    (nirc.articles.filter (fun a => decide (a.history.length = 1 ∧ firstDate a > 19980101))).length = 35 := by
  decide +kernel

/-! ## Sections repealed -/

/-- Exactly four sections end repealed: Secs. 35, 62 and 89 by RA 10963 (2018-01-01) and
Sec. 29 by RA 11534 (2021-04-11). Their ids and repealing laws are listed. -/
theorem four_sections_repealed :
    (nirc.articles.filter endsRepealed).map (fun a => (a.id, lastLaw a)) =
      [("29", "ra11534"), ("35", "ra10963"), ("62", "ra10963"), ("89", "ra10963")] ∧
    (nirc.articles.filter endsRepealed).all (fun a =>
      (a.history.getLast?.map (fun v => v.date)) ==
        some (if a.id = "29" then 20210411 else 20180101)) = true := by
  decide +kernel

/-! ## Sections inserted -/

/-- RA 11534 (CREATE) inserted 21 sections on 2021-04-11, RA 10963 inserted 8 on
2018-01-01 and RA 12253 inserted 5 on 2025-09-20. -/
theorem sections_inserted :
    (nirc.articles.filter (fun a => decide (firstDate a = 20210411 ∧ firstLaw a = "ra11534"))).length = 21 ∧
    (nirc.articles.filter (fun a => decide (firstDate a = 20180101 ∧ firstLaw a = "ra10963"))).length = 8 ∧
    (nirc.articles.filter (fun a => decide (firstDate a = 20250920 ∧ firstLaw a = "ra12253"))).length = 5 := by
  decide +kernel

/-! ## Nothing restored, nothing changed back -/

/-- In the stored history, no section has a repeal followed by a later version, so no
repealed section was restored. -/
theorem no_section_restored :
    nirc.articles.all (fun a => repealOnlyLast a.history) = true := by
  decide +kernel

/-- In every section's stored history, no version has the same text as any earlier version.
No stored version changed a section back to an earlier wording. -/
theorem no_section_changed_back :
    nirc.articles.all (fun a => noChangeBack a.history) = true := by
  decide +kernel

/-! ## Two laws on one date -/

/-- Dates strictly increase in every section, so a section has at most one version on a
date. -/
theorem one_version_per_date :
    nirc.articles.all (fun a => datesIncrease a.history) = true := by
  decide +kernel

/-- RA 11346 and RA 11467 are both effective 2020-01-01. That date has 20 stored versions:
8 attributed to RA 11346 and 12 to RA 11467. -/
theorem shared_date_2020 :
    dateCount 20200101 = 20 ∧ lawCount "ra11346" = 8 ∧ lawCount "ra11467" = 12 := by
  decide +kernel

/-- Secs. 144, 147, 152, 263, 263-A, 265 and 288-A are listed by both laws in
`data/nirc/amendments.json`. Each has one stored version on 2020-01-01, attributed to
RA 11467. -/
theorem overlap_attributed_to_ra11467 :
    [nirc.sec144, nirc.sec147, nirc.sec152, nirc.sec263, nirc.sec263A, nirc.sec265,
      nirc.sec288A].all (fun a => lawOn a 20200101 == some "ra11467") = true := by
  decide +kernel

end PhLaw.Findings.NircHistory
