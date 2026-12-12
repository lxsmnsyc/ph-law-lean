# Log: nirc-refs

- Branch renamed to feat/nirc-refs and reset to main (d66f067). Needed `mkdir .git/logs/refs/heads/feat` first for the rename.
- nirc-history is merged (3ba0589), so `PhLaw.nirc` and the 2026-04-09 version exist.
- Python scratch scan of latest text found the leads: Secs. 24(C)/(D), 34(L), 294(I) cited but not printed; four references to other laws; no reference to Secs. 29, 35, 62, 89 or old 291/292.
- Lean scanner `scan` reads "Section(s) N[-X][(label)]" from the byte number. Case-only label mismatches (150-B to 130(c), 237-A to 21(B), 295 to 109(U)) are split out for nirc-typos.
- 58(D) lead is gone: the merged text has the body.
