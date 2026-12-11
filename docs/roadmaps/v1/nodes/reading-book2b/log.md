# Log: reading-book2b

- Read Arts. 246 to 367 from `data/rpc/versions/2022-08-23.json` (latest version, same as 2026-01-01).
- Cross-references in the range were extracted by script and checked against the latest version. Only Art. 336 points at an article with no text (Art. 335).
- Quotes are generated into the Lean file and the JSON from one scratch script, so both carry the same bytes. A quote not in the text fails the Lean build.
- Builds import Book 2 Titles 08 to 15 and Book 1 Title 01 (for Art. 9), not `PhLaw.Rpc`, to skip the 22 s replay theorems.
- Review fixes: checked each origin claim by scanning all rpc versions for the first date a phrase appears; added cites and one theorem; regenerated `Audit.lean`.
