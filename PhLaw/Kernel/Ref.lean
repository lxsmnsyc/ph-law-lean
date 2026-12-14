import PhLaw.Kernel.Numbering

/-
References between units, and the check that each one resolves on today's text.

A reference is the key of the unit that holds it and the key of the unit it
names (keys are in `PhLaw.Kernel.Numbering`: one code per numbered segment). It
resolves when some unit with text today has the target as the start of its key.
For an Article of the Constitution the target is the Article's key alone, and
any Section of that Article has it as a start. Every other target is a whole
key, and only the unit itself has it as a start.

The units with text are listed as keys, from the keys the numbering proofs tie
to the real ids (`keys_ok`, `*_keys`): `liveAt` keeps the key of an article that
has a text on the date, `liveProv` keeps the key of a provision with a non-empty
text. Every theorem then runs on `Nat` arithmetic, with no string work.

The reader that finds the references is `tools/gen_refs.py`. It is not part of
the proof: the theorems say that each listed reference resolves (or fails), not
that the list holds every reference in the text.
-/
namespace PhLaw.refs

open PhLaw PhLaw.numbering

/-- A reference: the unit that holds it, the unit it names. -/
structure Ref where
  source : Key
  target : Key

/-- The article has a text on `d`: it exists and is not repealed. -/
def hasText (d : Date) (a : Article) : Bool :=
  match a.at d with
  | some t => decide (0 < t.len)
  | none => false

/-- The keys of the articles that have a text on `d`. `ks` has one key per article. -/
def liveAt (d : Date) : List Article → List Key → List Key
  | a :: as, k :: ks => if hasText d a then k :: liveAt d as ks else liveAt d as ks
  | _, _ => []

/-- The keys of the provisions with a non-empty text. `ks` has one key per provision. -/
def liveProv : List Provision → List Key → List Key
  | p :: ps, k :: ks => if 0 < p.text.len then k :: liveProv ps ks else liveProv ps ks
  | _, _ => []

/-- `p` is the start of `k`. Written with `Nat.beq` and plain recursion: the generic
`List.isPrefixOf` goes through the `BEq` instance at every step, which the kernel
unfolds again and again (about 5 times slower on the Civil Code). -/
def startsWith : Key → Key → Bool
  | [], _ => true
  | _, [] => false
  | a :: p, b :: k => Nat.beq a b && startsWith p k

/-- Some key of the list has `p` as its start. -/
def anyStarts (p : Key) : List Key → Bool
  | [] => false
  | k :: ks => startsWith p k || anyStarts p ks

/-- The reference resolves: some live unit has the target as the start of its key. -/
def Ref.ok (live : List Key) (r : Ref) : Bool :=
  anyStarts r.target live

/-- Every reference of the list resolves. -/
def okAll (live : List Key) (rs : List Ref) : Bool :=
  rs.all (Ref.ok live)

theorem okAll_append (live : List Key) (xs ys : List Ref)
    (h1 : okAll live xs = true) (h2 : okAll live ys = true) :
    okAll live (xs ++ ys) = true := by
  simp only [okAll, List.all_append, Bool.and_eq_true] at *
  exact ⟨h1, h2⟩

/-- Every reference of the list fails to resolve. -/
def failAll (live : List Key) (rs : List Ref) : Bool :=
  rs.all fun r => !(Ref.ok live r)

/-- A reference that resolves names a unit with text: some live key starts with the target. -/
theorem anyStarts_iff (p : Key) (live : List Key) :
    anyStarts p live = true ↔ ∃ k, k ∈ live ∧ startsWith p k = true := by
  induction live with
  | nil => simp [anyStarts]
  | cons k ks ih =>
    simp only [anyStarts, Bool.or_eq_true, ih, List.mem_cons]
    constructor
    · intro h
      cases h with
      | inl h => exact ⟨k, Or.inl rfl, h⟩
      | inr h =>
        obtain ⟨k', hk, hs⟩ := h
        exact ⟨k', Or.inr hk, hs⟩
    · intro ⟨k', hk, hs⟩
      cases hk with
      | inl h => subst h; exact Or.inl hs
      | inr h => exact Or.inr ⟨k', h, hs⟩

theorem Ref.ok_iff (live : List Key) (r : Ref) :
    r.ok live = true ↔ ∃ k, k ∈ live ∧ startsWith r.target k = true :=
  anyStarts_iff r.target live

/-! ## Resolving in one pass

Scanning every live key for every reference costs 1 GB and 20 s on the Civil
Code (2270 articles). The generator also writes the references that resolve
sorted by target, as the live keys are sorted. `merge` walks the two lists once:
it keeps the live key while the reference's target starts it, and drops the
live key when it does not. A reference that no live key starts reaches the end
of the live list and the check fails, so a true result means every reference
resolves (`okAll_of_merge`). The scan (`Ref.ok`) stays for the references that
fail, where no pass can say more than "no key starts it". -/

/-- One pass over the live keys and the references sorted by target. `n` is the
fuel: the number of live keys plus the number of references. -/
def merge : Nat → List Key → List Ref → Bool
  | _, _, [] => true
  | 0, _, _ :: _ => false
  | _ + 1, [], _ :: _ => false
  | n + 1, k :: ks, r :: rs =>
    if startsWith r.target k then merge n (k :: ks) rs else merge n ks (r :: rs)

/-- Every reference of the list resolves, when the list is sorted by target. -/
def okMerge (live : List Key) (rs : List Ref) : Bool :=
  merge (live.length + rs.length) live rs

theorem anyStarts_cons (p k : Key) (ks : List Key) (h : anyStarts p ks = true) :
    anyStarts p (k :: ks) = true := by
  simp [anyStarts, h]

theorem okAll_cons (k : Key) (ks : List Key) (rs : List Ref) (h : okAll ks rs = true) :
    okAll (k :: ks) rs = true := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    simp only [okAll, List.all_cons, Bool.and_eq_true] at h ih ⊢
    exact ⟨anyStarts_cons _ _ _ h.1, ih h.2⟩

theorem okAll_of_merge :
    ∀ (n : Nat) (live : List Key) (rs : List Ref), merge n live rs = true → okAll live rs = true := by
  intro n
  induction n with
  | zero =>
    intro live rs h
    cases rs with
    | nil => rfl
    | cons r rs => simp [merge] at h
  | succ n ih =>
    intro live rs h
    cases rs with
    | nil => rfl
    | cons r rs =>
      cases live with
      | nil => simp [merge] at h
      | cons k ks =>
        simp only [merge] at h
        by_cases hs : startsWith r.target k = true
        · have h' : merge n (k :: ks) rs = true := by simpa [hs] using h
          have h1 := ih _ _ h'
          simp only [okAll, List.all_cons, Bool.and_eq_true]
          exact ⟨by simp [Ref.ok, anyStarts, hs], h1⟩
        · have h' : merge n ks (r :: rs) = true := by simpa [hs] using h
          exact okAll_cons k ks _ (ih _ _ h')

theorem okAll_of_okMerge (live : List Key) (rs : List Ref) (h : okMerge live rs = true) :
    okAll live rs = true :=
  okAll_of_merge _ live rs h

end PhLaw.refs
