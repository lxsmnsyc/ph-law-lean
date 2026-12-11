import PhLawTest.Stub

open PhLaw PhLawTest.stub

cite age_nine : art12 at 1990-01-01 says "under nine years of age"
cite age_fifteen : art12 at 2026-01-01 says "fifteen years of age or under"
cite newline_kept : art12 at 2026-01-01 says "liability:\n1. An imbecile"
cite rape_quoted : art266A at 2026-01-01 says "\"Rape\" is committed"
cite no_fines : sec19 says "cruel, degrading or inhuman"
cite rape_not_yet : art266A at 1997-01-01 is repealed
cite rape_repealed : art335 at 1960-01-01 is repealed
cite not_yet_12 : art12 at 1900-01-01 is repealed

theorem full_search : art12 ⊨[2026-01-01] "insane person" := by decide +kernel
theorem both : art12 ⊨[1990-01-01] "nine" ∧ art12 ⊨[2026-01-01] "fifteen" := by
  constructor <;> decide +kernel

/-- error: cite: Art. 12 on 2026-01-01 does not contain "under nine years of age" -/
#guard_msgs in
cite old_quote_new_date : art12 at 2026-01-01 says "under nine years of age"

/-- error: cite: Art. 12 on 1990-01-01 does not contain "under nine years of agf" -/
#guard_msgs in
cite mutated : art12 at 1990-01-01 says "under nine years of agf"

/-- error: cite: Art. 12 on 1931-12-31 has no text -/
#guard_msgs in
cite before_effect : art12 at 1931-12-31 says "imbecile"

/-- error: cite: Art. 335 on 1960-01-01 has no text -/
#guard_msgs in
cite repealed_text : art335 at 1960-01-01 says "rape"

/-- error: cite: Art. 12 on 2026-01-01 has text, so it is not repealed -/
#guard_msgs in
cite live_repealed : art12 at 2026-01-01 is repealed

/-- error: cite: art3.sec19 does not contain "death" -/
#guard_msgs in
cite provision_wrong : sec19 says "death"

/-- error: Art. 12 has history, so it needs `at <date>` -/
#guard_msgs in
cite no_date : art12 says "imbecile"

/-- error: cite: a provision has one version, so it takes no `at <date>` -/
#guard_msgs in
cite date_on_provision : sec19 at 2026-01-01 says "fines"

/-- error: date 2026-13-01 is not a valid ISO date (YYYY-MM-DD) -/
#guard_msgs in
cite bad_date : art12 at 2026-13-01 says "fines"

-- A wrong offset fails in the kernel, so the hint is not trusted.
/--
error: Tactic `decide` proved that the proposition
  Option.map (fun t => containsAt (text! "under nine years of age") t 60) (art12.at 19900101) = some true
is false
-/
#guard_msgs in
theorem bad_offset : ContainsAt art12 (date! 1990-01-01) (text! "under nine years of age") :=
  Exists.intro 60 (by decide +kernel)

/--
error: Tactic `decide` proved that the proposition
  ContainsAt art12 20260101 (text! "under nine years of age")
is false
-/
#guard_msgs in
theorem false_search : art12 ⊨[2026-01-01] "under nine years of age" := by decide +kernel

/--
info: The following are exempt from criminal liability:
1. An imbecile or an insane person.
2. A person fifteen years of age or under.
-/
#guard_msgs in
#quote art12 at 2026-01-01

/-- info: Excessive fines shall not be imposed, nor cruel, degrading or inhuman punishment inflicted. -/
#guard_msgs in
#quote sec19

/--
info: Art. 335 has 2 versions:
  1932-01-01  act3815  text, 31 bytes
  1950-01-01  ra1  repealed
-/
#guard_msgs in
#history art335

/-- error: date 2026-02-31 is not a valid ISO date (YYYY-MM-DD) -/
#guard_msgs in
cite feb_31 : art12 at 2026-02-31 says "fines"

/-- error: date 2026-1-1 is not a valid ISO date (YYYY-MM-DD) -/
#guard_msgs in
cite short_date : art12 at 2026-1-1 says "fines"

-- Leap day exists in 2024 and not in 2023.
cite leap_day : art12 at 2024-02-29 says "fifteen"

/-- error: date 2023-02-29 is not a valid ISO date (YYYY-MM-DD) -/
#guard_msgs in
cite no_leap_day : art12 at 2023-02-29 says "fifteen"

/-- error: cite: empty quote -/
#guard_msgs in
cite empty : art12 at 2026-01-01 says ""

-- The exact version date and the day before.
cite on_new_date : art12 at 2006-05-20 says "fifteen years of age or under"
cite day_before_new : art12 at 2006-05-19 says "under nine years of age"
cite on_first_date : art12 at 1932-01-01 says "under nine years of age"

/-- error: cite: Art. 12 on 2006-05-19 does not contain "fifteen" -/
#guard_msgs in
cite day_before_wrong : art12 at 2006-05-19 says "fifteen"

/-- error: cite: Art. 12 on 2006-05-20 does not contain "under nine years of age" -/
#guard_msgs in
cite on_date_wrong : art12 at 2006-05-20 says "under nine years of age"

-- Non-ASCII at both ends of a quote.
def rhea : Article := article "U" [
  version (date! 2000-01-01) "act1" "Birds." (some (text! "ñandú, the “rhea” —"))]

cite uni_start : rhea at 2026-01-01 says "ñandú"
cite uni_end : rhea at 2026-01-01 says "“rhea” —"
cite uni_whole : rhea at 2026-01-01 says "ñandú, the “rhea” —"
theorem uni_full : rhea ⊨[2026-01-01] "ú, the “" := by decide +kernel

/-- error: cite: Art. U on 2026-01-01 does not contain "ñandu" -/
#guard_msgs in
cite uni_mutated : rhea at 2026-01-01 says "ñandu"

example : text! "ñ" = ⟨2, 0xB1 * 256 + 0xC3⟩ := rfl

#guard decodeText (encodeText "añb “q” —\n") == "añb “q” —\n"
#guard decodeText (encodeText "") == ""
#guard (encodeText "ñ").len == 2

-- History order is checked when the article is registered.
def unsorted : Article := article "X" [
  version (date! 2010-01-01) "ra2" "New." (some (text! "new")),
  version (date! 2000-01-01) "act1" "Old." (some (text! "old"))]

def duplicated : Article := article "Y" [
  version (date! 2000-01-01) "act1" "A." (some (text! "a")),
  version (date! 2000-01-01) "ra2" "B." (some (text! "b"))]

/--
error: register_instrument: Art. X has dates 2010-01-01 then 2000-01-01, so its history is not in strictly increasing order
-/
#guard_msgs in
register_instrument "bad" [unsorted]

/--
error: register_instrument: Art. Y has dates 2000-01-01 then 2000-01-01, so its history is not in strictly increasing order
-/
#guard_msgs in
register_instrument "bad" [duplicated]
