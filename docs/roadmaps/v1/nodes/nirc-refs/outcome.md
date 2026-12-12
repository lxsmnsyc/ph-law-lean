# Outcome: nirc-refs

## Built

- `PhLaw/Findings/NircRefs.lean`: a reference scanner written in Lean (`scan`, `readRef`, `classify`, `reportOf`) and its proofs, plus dated `cite`s for each finding. Public names are under `PhLaw.Findings.NircRefs`.
- `data/findings/nirc-refs.json`: 8 findings, all on `nirc`. Rebased on main after nirc-typos, nirc-post2021 and others; rechecked against the new text.
- `PhLaw.lean`, `Audit.lean`, `README.md`, `FINDINGS.md` regenerated (`gen_root.py`, `audit_axioms.py`, `readme.py`). audited names (see `Audit.lean`).

### The computed check

`report_eq` says the scan finds 310 "Section N" references in the 339 sections on 2026-04-09 and flags 28. The scan is kernel-checked: each of 18 groups of sections (about 45 kB each) has a theorem `refsK_ok` that its references are the ones written out, `groups_cover` (by `rfl`) joins the groups, and `report_table` classifies the written list. The groups exist because one proof over all 745 kB made the kernel cache over a gigabyte of intermediate numbers. A full `lake build PhLaw.Findings.NircRefs` takes about 1 minute.

Limits, also in the file: the scan reads only the first number after "Section" or "Sections"; labels are letters only (not "(2)"); a reference followed (after up to three parenthesised groups) by " of Republic", " of Presidential", " of Executive", " of R.A", " of Act" or ", Chapter" is set aside (20 of 310) and its number is not checked against the Code; a label after one space ("Section 22 (DD)") is read; a reference to another law in other words is read as a Code reference.

### Findings (8)

| category | proof | id |
|---|---|---|
| reference | lean | nirc-refs-computed-scan |
| reference | lean | nirc-refs-dangling-labels |
| reference | lean | nirc-sec6e-repealed-cited-by-24-196 |
| reference | lean | nirc-sec24-subsections-c-d |
| reference | lean | nirc-sec34-skips-l-and-ref |
| reference | lean | nirc-sec151a-no-outside-paragraph |
| fossil | lean | nirc-ra11590-gaming-text-in-force |
| contradiction | read | nirc-sec144-two-penalties-under-eighteen |

So: reference 6 (Lean 6), fossil 1 (Lean 1), contradiction 1 (Read 1).

After the rebase: the Sec. 296-A to 294(I) lead is dropped (RA 12001-era word fixes made it 294(D), which exists). New: Secs. 24 and 196 cite Sec. 6(E), repealed by RA 12001. The Sec. 34 finding no longer states the duplicate (M); `nirc-typo-ra12214-sec34-two-m` has it.

## Rejected leads

- CREATE moved old Secs. 291 and 292 to 312 and 313: no section text names Sec. 291 or 292 (`no_reference_to_old_291_292`, from the scan). Nothing points at the wrong section. Recorded inside `nirc-refs-computed-scan`.
- Secs. 29, 35, 62, 89 repealed: no reference names them (`no_reference_to_absent_section`). Same finding.
- RA 11346 and RA 12253 renamed Titles and Chapters whose old names stay in group titles: group titles are in `data/nirc/instrument.json`, not in section text, so no `cite` can quote them.
- RA 9238 Secs. 121 and 122 ("restored with amendments"): the Code text of both is intact and prints no wording about restoration, so there is nothing to quote that shows a fossil or contradiction.
- RA 12253 Sec. 151-A(A): kept, as `nirc-sec151a-no-outside-paragraph`.
- RA 11467 Sec. 144 minors paragraph: kept, as `nirc-sec144-two-penalties-under-eighteen`.
- Sec. 296-A to 294(I): fixed upstream (now 294(D)). Dropped.
- RA 12066 Sec. 296 three-year review paragraph: the paragraph is the Sec. 296 closing paragraph on industry and location priorities; whether the law meant to drop it depends on its intent, which wording does not settle.
- RA 12214 Sec. 25(A)(3): the text sends nonresident alien film owners to Sec. 28, and Sec. 28(A)(2) has the matching paragraph. No conflict in wording.
- RA 9337 Secs. 111 and 117 dropped paragraphs: the Code text is the law's own print ("amended to read as follows"); wording alone cannot show that a paragraph was dropped by mistake.
- RA 11976 Sec. 58(D) heading with no body: the merged text now has the body (`join: alone`). Not reproduced.
- RA 11976 Sec. 34 lettering skips (L): kept, together with the Sec. 151-B cite to 34(L), as `nirc-sec34-lettering-and-ref`.
- RA 12214 Sec. 34 two paragraphs labelled (M): covered in the same finding.
- Sec. 28 two paragraphs labelled (4) and the label slips in Sec. 109(u), 21(b): misprinted labels, left to `nirc-typos`. The three references that differ from a printed label only in case (150-B to 130(c), 237-A to 21(B), 295 to 109(U)) are still open on main (no finding or fix covers them). They are listed in `dangling_labels` and stay leads for a typo pass.
- Wording against the Constitution's uniform and equitable taxation (Art. VI Sec. 28(1)): no rule in the text contradicts it in wording alone; any such claim is a legal judgment. No finding.
- `nirc-merge` leads on Sec. 25 and Sec. 108 relettering and RA 12066 Sec. 108(B)(8): no checkable wording conflict found.
- RA 11953: the law does not rewrite Code text, so no cite is possible.

## Deviations

- None outside the owned and shared paths. `PhLaw.lean`, `Audit.lean`, `README.md` and `FINDINGS.md` are regenerated.
- The `report_table` theorem sets `synthInstance.maxSize 4096` so that `decide` finds the instance for a nested tuple.
- The finding `nirc-ra11590-gaming-text-in-force` states that RA 12312 Sec. 18 repeals RA 11590. That comes from the archived `nirc-survey` outcome (the page was read there); no `cite` in this repo checks RA 12312, since it is not an instrument here.

## Stubs left

- None.

## Gotchas

- One `decide +kernel` over all NIRC text blows up the kernel cache. Cut the work into groups (see `groups_cover`) or into windows (`scanText` uses 64-byte windows, `containsWindowed` 512).
- `contains` on a whole 40 kB section is quadratic in the kernel. `containsWindowed` fixes it for quotes of up to 40 bytes.
- If a later law changes the text, `report_table` and the 18 `refsK_ok` fail. Regenerate the literals: print `group<k>.flatMap refsTagged` with `repr` in an `#eval`.
- The scan is tied to the date 2026-04-09 (`today`).

## Proposed learnings

- Split a whole-instrument kernel computation into groups, one theorem each, and join them with `rfl` | the kernel keeps every intermediate number of one proof, so a proof over all text needs over a gigabyte | PhLaw/Findings | no
- Window a text before a kernel search | `contains` shifts the whole number at each step, so cost grows with the square of the length | PhLaw/Findings | no

## Verification

- `lake build PhLaw.Findings.NircRefs`: pass, 64 s.
- `uv run python tools/gen_root.py`, `uv run python tools/audit_axioms.py` (495 names, only Classical.choice, Quot.sound, propext), `uv run python tools/readme.py`: run.
- Full check `lake build && uv run pytest -q && bash tools/audit.sh`: pass after the rebase.

## Size

- Estimated M, actual L. The kernel cache blow-up cost many build attempts; the final module builds in about 1 minute.
- Risk estimated low, measured low. The findings quote only the Code text with dated `cite`s.
