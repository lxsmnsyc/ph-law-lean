import PhLaw.Family

/-!
# Typos in the Family Code

Three public copies of EO 209 were read: the Supreme Court E-Library, Lawphil and the
lexifina/philippines-law corpus. The lexifina text is the E-Library text (its README names the
E-Library as the source): in the 255 articles it holds, it differs from our base only in
punctuation, the source notes it keeps, and Arts. 39, 172 and 225 (see `nodes/og-copy/outcome.md`).
It therefore adds no second vote. A word is fixed in `data/family/corrections.json` only when two
other copies print it. Where no two copies print the true word, the typo is a finding about
the printed text.

A `cite` proves the quote is in the article on a date. Art. 8 is never edited, so its text is the
same on 1988-08-03 and on 2013-06-15.

The findings describe wording only. None uses case law.
-/

namespace PhLaw.Findings.FamilyTypos
open PhLaw

/-! ## Art. 8: "in the office the consul-general" -/

cite art8_1988 : family.art8 at 1988-08-03 says "or in the office the consul-general, consul or vice-consul"
cite art8_now : family.art8 at 2013-06-15 says "or in the office the consul-general, consul or vice-consul"

end PhLaw.Findings.FamilyTypos
