# Log: spl-text

## Source choice

- The Supreme Court E-Library page of each law is the base text, as for the Labor Code: one uniform shape and UTF-8. Lawphil's page is the second copy. Lawphil is not the better page: it drops words (RA 3019 Sec. 7 "first", Sec. 9 "fair"; BP 22 Sec. 2 "five"), and its RA 9165 headings are irregular.
- Both copies of RA 3019 are the Act as enacted (Sec. 7 says "every other year"), not a consolidated text.
- E-Library prints no label for items in an HTML list. The parser gives the label the list type implies: `(a)` for type a, `(A)` for type A, `(1)` for a plain list. Checked against the Lawphil label sequence for every section of every law: only RA 3019 Sec. 3 differs (plain list that puts two items in one `<li>` twice). Its items get (a) to (k) by the words they start with (`LETTERED` in the parser); the section itself cites (b), (c), (d), (k).
- RA 9262 Sec. 8: E-Library puts the support relief inside the custody `<li>`, so the derived labels ran one short (the last was (j)). The items get (a) to (k) by their first words (`RELETTERED`), as Lawphil prints them. Found in review.
- Three lines of the E-Library pages break a sentence in the middle (RA 10175 Sec. 4(b)(2) and Sec. 26, RA 9262 Sec. 16). A line that starts in lower case continues the line before.

## Corrections

- A word is corrected only where two other saved copies print it. RA 9165, RA 10175, BP 22, PD 1612 and RA 9262 have one other copy (Lawphil) and no third that is on line: chanrobles redirected to its home page for four of them, officialgazette.gov.ph returns 403. Their `corrections.json` is empty, and obvious slips stay as printed ("rap," in RA 9262 Sec. 3(a)(B), "Provider, further" in RA 9165 Sec. 21(4), "?" for a closing quotation mark in RA 10175, "Title.?" in PD 1612 Sec. 1).
- RA 3019: a third copy (chanrobles) was fetched and confirmed "having" and "pendency" in Sec. 3 with Lawphil, but `tests/test_spl_survey.py` (spl-survey) lists the saved pages of each instrument and allows no page beyond the laws, the base page and `sc-elibrary-*`, so the page was deleted and the two corrections dropped. Sec. 3 keeps "haying" and "tendency" as printed.
- BP 195 (E-Library) Sec. 13: "snail" and "bur" are corrected to "shall" and "but". Copies: Lawphil `bp195` and the same sentence in RA 3019 Sec. 13 (`ra3019`).

## Edits

- RA 10640 prints `x x x` for Sec. 21(2) and (4) to (8). The edit holds those paragraphs from the base (matched by their labels), so the edit is full text. Only paragraphs (1) and (3) are the law's words.
- RA 11930: `amendments.json` says `amend` (orchestrator decision). The edit is Sec. 4 with the one line `(1) Cybersex. — ...` removed, so (c) is followed by (2). Sec. 8 still cites Sec. 4(c)(1): left as printed.
- An edit carries a `heading` only when the printed heading differs from the one before it (BP 195 Secs. 8 and 10, PD 1288 Sec. 7, RA 10910 Sec. 11: wording or capital letters).
- PD 677 and PD 1288 are saved only as Lawphil pages, so those two edits come from Lawphil. The other five laws come from E-Library.

## Left out of the base

- RA 9165 Annex (Tables I and II of the 1988 UN Convention), after Sec. 102.
- PD 1612 implementing rules, after Sec. 8.
- Signatures and the passing clause of every law.

## Lean

- Modules: RA 9165 by Article (`Art01` to `Art13`; Secs. 1 and 2 sit with Article I), RA 10175 by Chapter (`Ch01` to `Ch08`), the other four one `Main` module.
- Peak RSS with `/usr/bin/time -l lake env lean <file>`: every module 612 to 627 MB; the root files 626 to 638 MB (the load of PhLaw.Kernel is about 610 MB); PhLawTest/SplText.lean 657 MB. No module needs splitting.
