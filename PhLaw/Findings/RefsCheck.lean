import PhLaw.Rpc
import PhLaw.Statutes.Ra9344
import PhLaw.Refs.Rpc
import PhLaw.Refs.Cross

/-!
# References that name a unit with no text

`tools/gen_refs.py` reads every "Article N" and "Section N" of today's text and proves in
`PhLaw/Refs/` that each one resolves. These are the references that do not. The Civil Code,
Family Code and Art. 13 and 68 of the code are covered by findings that came before
(`civil-refs-dead-references`, `family-art249-repealed-ref`,
`contradiction-arts13-68-101-vs-ra9344-sec6`). The two findings here are the rest.

The code's latest version is dated 2022-08-23.
-/

namespace PhLaw.Findings.RefsCheck
open PhLaw

/-! ## 1. Arts. 12 and 24 name Art. 80, which has no text -/

cite art12_art80 : rpc.art12 at 2022-08-23 says "such minor shall be proceeded against in accordance with the provisions of article 80 of this Code"
cite art12_said_art80 : rpc.art12 at 2022-08-23 says "he shall be committed to the care of some institution or person mentioned in said article 80"
cite art24_art80 : rpc.art24 at 2022-08-23 says "The commitment of a minor to any of the institutions mentioned in article 80 and for the purposes specified therein"
cite art80_repealed : rpc.art80 at 2022-08-23 is repealed

/-- Arts. 12, 24 and 80 are the 1932 text, repealed in Art. 80's case. Art. 12 and Art. 24 have one
version each, so no later law touched them. Art. 80 has five versions, the last with no text. -/
theorem history_shape :
    rpc.art12.history.length = 1 ∧ rpc.art24.history.length = 1 ∧
    (rpc.art80.history.map (·.text.isSome)) = [true, true, true, true, false] := by
  decide +kernel

/-- Art. 80 has a text on 1977-08-14 and none on 1977-08-15, and none today. -/
theorem art80_gone :
    (rpc.art80.at (date! 1977-08-14)).isSome = true ∧ (rpc.art80.at (date! 1977-08-15)).isSome = false ∧
    (rpc.art80.at (date! 2022-08-23)).isSome = false := by
  decide +kernel

/-! ## 2. RA 9344 Sec. 58 names "Section 202" of the code, which has no text -/

cite sec58_names_202 : ra9344.sec58 says "vagrancy and prostitution under Section 202 of the Revised Penal Code"
cite art202_repealed : rpc.art202 at 2022-08-23 is repealed

/-- Art. 202 had a text on 2022-07-14 (as amended by RA 10158) and has none on 2022-07-15. -/
theorem art202_gone :
    (rpc.art202.at (date! 2022-07-14)).isSome = true ∧ (rpc.art202.at (date! 2022-07-15)).isSome = false := by
  decide +kernel

end PhLaw.Findings.RefsCheck
