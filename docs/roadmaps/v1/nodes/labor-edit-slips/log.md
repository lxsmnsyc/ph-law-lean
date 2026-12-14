# labor-edit-slips log

- Read the saved pages with `python3 -I` (tag strip, whitespace fold) for each slip. No new page fetched.
- Law pages of PD 643, BP 227, PD 850 and RA 6715 do not hold the Art. 212, 218 and 241 sentences. The edit texts copy them from the base text, so the base correction and the edit texts change together.
- `test_replaced_text_is_printed_in_the_law` passes on the corrected texts: the paragraph is in the corrected text before the law. Each edit file also lists the fix in its `corrections`.
- Art. 218 "of die Secretary": only the legaldex copy prints "the". Kept.
- EO 47 Art. 215 and RA 9347 Art. 214: one copy each. Kept.
- `PhLaw/Findings/LaborRefs.lean` and `data/findings/labor-refs.json` quote Art. 265 "Department of Labor and Management". The build failed on that cite, so its quote moved to "Employment". The finding's claim (BP 130 repeals an Art. 266) does not depend on the word. These two files are outside the brief's paths.
