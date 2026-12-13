# const-sunsets log

- Read GOAL, brief, finding-format, Amendment model. Provision text is `Text` (len, base-256 Nat).
- Word count in Lean: byte loop `wordsAux`, kernel handles the 28 kB Ordinance Sec. 1 without stack trouble. Python reference: 25059 words in all.
- Searched text.json for years, first, until, within, ratification, incumbent, existing, hereafter. Candidates outside Art. XVIII: Art. VI Sec. 5(2), Art. X Sec. 19, Art. XVII Sec. 2, Ordinance Sec. 4, plus live ones (first-appointed terms, until-otherwise rules).
- Ratification date is not in the text. Model assumption: no later than 1987 (Art. XVIII Sec. 1 and Sec. 27).
- Classification: 43 entries, 10 spent, 6 partly-spent, 27 live. Python word counts: spent 475, partly 641, live 5825, total 25059.
- First Lean build with `eraseDups` over string ids ran for minutes; switched coverage checks to text values (Nat compare).
