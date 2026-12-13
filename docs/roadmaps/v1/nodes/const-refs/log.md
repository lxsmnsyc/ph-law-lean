# const-refs log

- Brief's `verify` target did not exist yet: nothing to skip.
- Scope of patterns: explicit "Section N" forms, relative "preceding section/paragraph", self references ("this section", "this subsection") and "this Article". "this Constitution", "this Ordinance", "Articles of Impeachment" are not provision references.
- No reference to another law found in the text. The tool still drops a match followed by "of Republic" etc.
- Paragraph labels ("paragraph (3)") are checked by a test: the label "(3)" must occur in the target text.
- Tool writes both references.json and Refs.lean. Theorem uses `decide +kernel` on string equality of ids (plain `decide` hit the recursion limit).
