# Log: bills

- 2026-12-12: started on `feat/bills`, reset to main 25b6140. Brief verify (`tests/test_bill.py`) did not exist, so the work was not done.
- `tools/bill.py` imports `tools/replay.py` (`apply_edits`, `load`, `folder`) and `tools/gen_lean.py` (`render_edit`) unchanged. No refactor was needed. The bill is applied one edit at a time with `apply_edits`, so the first failing edit is known.
- Latest version is the last file of `data/rpc/versions/` (2022-08-23).
- Decision: a mention counts as a broken reference only when it was not already broken before the bill. Today's text cites repealed Art. 80 from Arts. 12, 13, 24 and 68, so the contract's own test "replace with own text exits 0" cannot hold if pre-existing breaks count. The pair (citing article, cited article) is compared before and after. See `contracts/bill-format.change-request.md`.
- Decision: Lean state is today's articles plus one empty slot per inserted id, at the end. An inserted article has no position in the latest version. Lean ignores `after` and `heading`, as `PhLaw/Kernel/Replay.lean` does.
- Decision: `--lean` writes nothing and exits 1 when the bill does not apply (the theorem would not build).
- Decision: Changed penalties covers `replace` edits only, as the contract says. A `repeal` or `insert` is not listed. Penalties are compared as sets, so a penalty that moves between paragraphs is not a change.
- Decision: a range ("Articles 50 to 57") gives its two ends, not the articles between.

## Reference regex

`\b(?:Articles?|Arts?\.)\s+<id>` then any run of `, | and | or | to` and more ids, case-insensitive. `<id>` is `\d+(-[A-Za-z]+)?`. It finds 85 references in the 2022-08-23 text. Misses on that version:

- `articles fifty to fifty-seven` and `article seventy-one` (both Art. 61): written in words.
- Relative mentions, about 40 of them: `this article`, `the next preceding article`, `the two preceding articles`, `the article mentioned in the next preceding paragraph` (Art. 294), `the articles above-mentioned` (Art. 326-B).
- `Art 12` without a period would be missed. It does not occur in the text.
- A range gives its ends only.
- A mention of an article of another law would be a false hit. None occurs today: every match cites this Code.

## Penalty matcher

Names: arresto menor and mayor, prision correccional and mayor, reclusion temporal and perpetua, destierro, censure, the four disqualifications, death (only after `penalty of`, `punished by`, `to`, or as `death penalty`), `suspension from <words>`. Accents are ignored. A name takes the `in its <periods> period(s)` that follows it. A fine needs a qualifier and an amount: `not exceeding`, `not to exceed`, `which shall not exceed`, `of not more than`, `of not less than`, `ranging from`, `from`, with the amount as `words (₱n)`, `₱n` or `n pesos`.

It names a penalty in 231 articles. 74 articles use a penalty word (penalt, punish, imprison, suffer, fine) and name none. Misses:

- Penalties by reference or degree, which the contract leaves out: `the penalty next lower in degree` (Arts. 168, 225, 252, 303), `the penalties provided in Article 124` (Art. 126), `the maximum period of the penalty` (Arts. 160, 295, 296, 300), `the penalties respectively prescribed in this chapter`. These are most of the 74.
- Source typo: Art. 177 reads `prision correctional`. Not matched.
- `fine ranging from 10 to 50 per centum of the value` (Art. 185) and `fine of not less than three times the value of the gift`: the amount is not in pesos. The prision part of Art. 185 is found, the fine is not.
- A fine named without a qualifier or amount in the same phrase (`and a fine` in a list).
- `suspension` in a list not followed by `from` (Art. 212: `except those of disqualification and suspension`).
- `death` in other forms, for example `sentenced to death` is found but `capital punishment` is not.
- Accessory penalties, as the contract says.
