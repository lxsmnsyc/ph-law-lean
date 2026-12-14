# civil-typos log

- Searched for a third copy. Archive.org: none. WIPO Lex, FAOLEX: Lawphil copies. Scribd: user uploads, unstable under the tool's agent string, same text as C. Found the Supreme Court E-Library page of RA 386 by search; `curl` fetches it. Saved as `sc-elibrary-ra386.html`.
- Compared L, C and E on every lead. Results in `outcome.md`.
- Correction for Art. 1810(3) needs `tools/parse_civil.py` before `replay.py` (the base version is built by the parser).
- `lake build` of a module that depends on `PhLaw.Civil` took about 2 minutes because Title09 changed.
