import PhLaw.Lgc
import PhLaw.Refs
import PhLaw.Numbering

/-!
# References of the Local Government Code (RA 7160)

The Code is read as in force on 2024-07-05, the date of its latest version (`data/refs/lgc.json`).
`PhLaw.refs.lgc` proves that each "Section N" of the text names a Section with text
(`tools/gen_refs.py`), and `PhLaw.numbering.lgc` proves the numbering of every dated version
(`tools/gen_numbering.py`). A reference that resolves can still name the wrong subject, or name a
law that is gone, and a "Section N of <another law>" must not be read as a Section of the Code:
those are the findings here. Each quotes the text with a dated `cite`, so a changed text breaks
the build.

Laws outside this repo (BP 337, PD 231, RA 6657 and the rest) cannot be quoted. A statement names
the law and the words of the saved page it relies on.

The findings describe wording only. None uses case law or says how a court would read a provision.
-/

namespace PhLaw.Findings.LgcRefs
open PhLaw PhLaw.lgc

/-- The heading of the last version of an article. -/
def lastHeading (a : Article) : Option String := a.history.getLast?.map (·.heading)

/-! ## 1. Every reference resolves -/

/-- The reader finds 70 mentions of a Section in today's text, joined by source and target they are
68 references, and none fails: each names a Section that has text on 2024-07-05, so none names
Sec. 329, Secs. 423 to 439, Secs. 212 or 219, which later laws repealed. -/
theorem refs_resolve : PhLaw.refs.lgc.resolved.length = 68 ∧ PhLaw.refs.lgc.failing.length = 0 := by
  decide +kernel

cite sec27_names : sec27 at 2024-07-05 says "unless the consultations mentioned in Sections 2 (c) and 26 hereof are complied with"
cite sec2_para_c : sec2 at 2024-07-05 says "(c) It is likewise the policy of the State to require all national agencies and offices to conduct periodic consultations"

/-! ## 2. Sec. 532(c) names Sec. 328; the barangay's ten percent for the sangguniang kabataan is in Sec. 329 -/

cite sec532_names_328 : sec532 at 2024-07-05 says "funds shall be taken from the ten percent (10%) of the barangay funds reserved for the sangguniang kabataan, as provided for in Section 328 of this Code."
cite sec328_text : sec328 at 1992-01-01 says "Appropriations for ordinary administrative purposes not duly obligated shall terminate with the fiscal year"
cite sec329_text : sec329 at 1992-01-01 says "Ten percent (10%) of the general fund of the barangay shall be set aside for the sangguniang kabataan."
cite sec329_repealed : sec329 at 2016-02-04 is repealed

/-- Sec. 328 is Duration of Appropriation and Sec. 329 is Barangay Funds. Sec. 328 has one version and
Sec. 329 has two: the text of 1992 and the repeal of RA 10742. Sec. 532 has the same words in the
last version as in the first of this Section's text of 1994. The words "Section 328" are printed so
by all three copies. -/
theorem sec328_is_not_the_reserve :
    lastHeading sec328 = some "Duration of Appropriation." ∧
    lastHeading sec329 = some "Barangay Funds." ∧
    sec328.history.length = 1 ∧
    (sec329.history.map (·.law)) = ["ra7160", "ra10742"] ∧
    (sec329.at (date! 1992-01-01)).map (contains (text! "set aside for the sangguniang kabataan")) = some true ∧
    (sec328.at (date! 1992-01-01)).map (contains (text! "set aside for the sangguniang kabataan")) = some false := by
  decide +kernel

/-! ## 3. Secs. 532 and 534 name Batas Pambansa Blg. 337, which Sec. 534(a) repeals -/

cite sec532_bp337_103 : sec532 at 2024-07-05 says "as provided for in Section 103 of Batas Pambansa Blg. 337 is hereby reappropriated"
cite sec532_bp337_elections : sec532 at 2024-07-05 says "elections for the kabataang barangay conducted under Batas Pambansa Blg. 337 at any time between January 1, 1988 and January 1, 1992"
cite sec534_repeals_bp337 : sec534 at 2024-07-05 says "(a) Batas Pambansa Blg. 337, otherwise known as the Local Government Code, Executive Order No. 112 (1987), and Executive Order No. 319 (1988) are hereby repealed."
cite sec534_repeals_pd231 : sec534 at 2024-07-05 says "Presidential Decree No. 231 as amended;"

/-- The reader lists the Sections that name the two laws (`data/refs/lgc.json`, `law_mentions`): Sec. 532
twice for BP 337 and Sec. 534 for both. Sec. 534 is in force with its repeal done, so it is the one Section
that may name them. Sec. 532 is the transitory Section on the first elections: it keeps naming the repealed
Code as the source of the ten percent allocation (paragraph (b)) and of the earlier elections (paragraph (d)).
Neither Section has a version after RA 7808 (Sec. 532) or the base (Sec. 534). -/
theorem names_repealed_laws :
    (sec532.history.map (·.law)) = ["ra7160", "ra7808"] ∧ (sec534.history.map (·.law)) = ["ra7160"] ∧
    (sec534.at (date! 1992-01-01)).map (contains (text! "Batas Pambansa Blg. 337, otherwise known as the Local Government Code")) = some true ∧
    (sec532.at (date! 1992-01-01)).map (contains (text! "Section 103 of Batas Pambansa Blg. 337")) = some true := by
  decide +kernel

/-! ## 4. "Section N of <another law>" is not a Section of the Code -/

cite sec20_said_act : sec20 at 2024-07-05 says "shall be governed by Section 65 of said Act."
cite sec20_names_ra6657 : sec20 at 2024-07-05 says "Republic Act Numbered Sixty-six hundred fifty-seven (R.A. No. 6657)"
cite sec41_ra6637 : sec41 at 2024-07-05 says "without prejudice to the provisions of Sec. 2 of Republic Act No. 6637."
cite sec534_ra1939 : sec534 at 2024-07-05 says "The provisions of Sections 2, 3, and 4 of Republic Act No. 1939 regarding hospital fund; Section 3, a (3) and b (2) of Republic Act No. 5447"
cite sec534_pd704 : sec534 at 2024-07-05 says "Sections 2, 16 and 29 of Presidential Decree No. 704; Section 12 of Presidential Decree No. 87, as amended;"
cite sec534_pd463 : sec534 at 2024-07-05 says "Section 52, 53, 66, 67, 68, 69, 70, 71, 72, 73, and 74 of Presidential Decree No. 463, as amended"

/-- The reader takes none of these as a Section of the Code: no resolved reference has Sec. 20, 41 or
534 as its source, and Sec. 532 has one, to Sec. 328, and none to "Section 103". The keys are `32 * n`:
640 is Sec. 20, 1312 is Sec. 41, 17024 is Sec. 532, 17088 is Sec. 534, 10496 is Sec. 328. -/
theorem other_laws_not_read :
    (PhLaw.refs.lgc.resolved.filter (fun r => r.source == [640] || r.source == [1312] || r.source == [17088])).length = 0 ∧
    (PhLaw.refs.lgc.resolved.filter (fun r => r.source == [17024])).map (·.target) = [[10496]] := by
  decide +kernel

/-! ## 5. References to a Title, a Chapter or a Book name divisions that exist -/

cite div_244 : sec244 at 2024-07-05 says "avail of the remedies provided for in Chapter 3, Title Two, Book II of this Code."
cite div_252 : sec252 at 2024-07-05 says "the taxpayer may avail of the remedies as provided for in Chapter 3, Title II, Book II of this Code."
cite div_447 : sec447 at 2024-07-05 says "subject to the provisions of Chapter 5, Title I, Book II of this Code."
cite div_472 : sec472 at 2024-07-05 says "in accordance with Title Two under Book II of this Code;"
cite div_515 : sec515 at 2024-07-05 says "under Chapter 7, Title I of Book III of this Code"
cite div_520 : sec520 at 2024-07-05 says "pursuant to the provisions of Title Four in Book II hereof"
cite div_9 : sec9 at 2024-07-05 says "prescribed for its creation under Book III of this Code"

/-! ## 6. Other laws named by title, without a number -/

cite nirc_133 : sec133 at 2024-07-05 says "(h) Excise taxes on articles enumerated under the National Internal Revenue Code, as amended"
cite nirc_143 : sec143 at 2024-07-05 says "subject to the excise, value-added or percentage tax under the National Internal Revenue Code, as amended"
cite nirc_186 : sec186 at 2024-07-05 says "taxed under the provisions of the National Internal Revenue Code, as amended"
cite rpc_177 : sec177 at 2024-07-05 says "Without prejudice to criminal prosecution under the Revised Penal Code"
cite rules_119 : sec119 at 2024-07-05 says "Within the time and manner prescribed by the Rules of Court"
cite civil_479 : sec479 at 2024-07-05 says "pursuant to the Civil Registry Law, the Civil Code, and other pertinent laws"
cite const_43 : sec43 at 2024-07-05 says "ratification of the 1987 Constitution"

end PhLaw.Findings.LgcRefs
