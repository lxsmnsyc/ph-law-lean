import PhLaw.Kernel.Text

/-
Articles with history, provisions without, and the propositions behind `cite`.
-/
namespace PhLaw

/-- One dated version. `law` is the amendment-list id (`act3815` for the 1930
text). `heading` is a plain string that no `cite` checks. `text` is `none` when
the article is repealed. -/
structure Version where
  date : Date
  law : String
  heading : String
  text : Option Text

/-- An article with its history, oldest version first. `id` is the edit-format
id, for example `"266-A"`. -/
structure Article where
  id : String
  history : List Version

/-- An article of an instrument that has one version and no history.
`heading` is `""` when it has none. -/
structure Provision where
  id : String
  heading : String
  text : Text

def version (date : Date) (law heading : String) (text : Option Text) : Version :=
  ⟨date, law, heading, text⟩

def article (id : String) (history : List Version) : Article :=
  ⟨id, history⟩

def provision (id heading : String) (text : Text) : Provision :=
  ⟨id, heading, text⟩

/-- The text in force on `d`: the last version dated on or before `d`. -/
def Article.at (a : Article) (d : Date) : Option Text :=
  a.history.foldl (fun acc (v : Version) => if v.date ≤ d then v.text else acc) none

/-- The bytes of `s` occur at some offset of the text in force on `d`. -/
def ContainsAt (a : Article) (d : Date) (s : Text) : Prop :=
  ∃ i, ((a.at d).map fun t => containsAt s t i) = some true

/-- The bytes of `s` occur at some offset of a provision's text. -/
def ContainsIn (p : Provision) (s : Text) : Prop :=
  ∃ i, containsAt s p.text i = true

theorem containsAt_iff (a : Article) (d : Date) (s : Text) :
    ContainsAt a d s ↔ ((a.at d).map (contains s)) = some true := by
  unfold ContainsAt
  cases a.at d with
  | none => simp
  | some t => simp [contains_iff]

/-- Full search. A hit gives an offset (`contains_iff`), so `decide +kernel`
proves `ContainsAt` from the search result and the kernel rechecks it. -/
instance (a : Article) (d : Date) (s : Text) : Decidable (ContainsAt a d s) :=
  decidable_of_iff _ (containsAt_iff a d s).symm

instance (p : Provision) (s : Text) : Decidable (ContainsIn p s) :=
  decidable_of_iff (contains s p.text = true) (by
    unfold ContainsIn
    exact contains_iff s p.text)

end PhLaw
