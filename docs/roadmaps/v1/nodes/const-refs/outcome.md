# const-refs outcome

## Built

- `tools/const_refs.py`: reads `data/const/text.json`, writes `data/const/references.json` and `PhLaw/Const/Refs.lean`. `uv run python tools/const_refs.py` writes, `--check` compares. The docstring lists the patterns and what is left out.
- `data/const/references.json`: `{"references": [{source, quote, target, note?}]}`. 25 references, 0 unresolved (no `target: null`). Targets are provision ids, or an Article id (`art9C`, `art12`) for "this Article".
- `PhLaw/Const/Refs.lean` (namespace `PhLaw.Const.Refs`): `cite ref1 ... ref25` check each quote in its source provision. `provisionIds` is built from the 311 provision constants. Theorem `targets_exist` says each of the 22 distinct targets is a provision id or an Article whose `.sec1` exists. `target_count` fixes the count.
- `tests/test_const_refs.py`: files match the tool; every quote is in its source with no newline; every target exists in `text.json`; every `paragraph (N)` label occurs in the target text; no `Section N`, "preceding section/paragraph", "this section/Section/subsection" or "this Article" in the text is outside a quote; no reference is followed by "of Republic" etc.
- `PhLaw.lean` regenerated.

## Reference kinds (25)

- 14 "Section N ..." with or without "hereof", "of this Article", "of Article X", paragraph prefix (art3.sec12, art4.sec2, art7.sec10 x2, art8.sec2, art10.sec11, art11.sec8, art12.sec8, art17.sec4 x2, art18.sec7, art18.sec14, art18.sec23, ordinance.sec3).
- 2 relative: art3.sec3 "this or the preceding section" (-> art3.sec2), art7.sec7 "the next preceding paragraph" (target is the source itself, note says so).
- 6 self: art3.sec12, art6.sec5, art11.sec3, art17.sec2 ("this section"/"this Section"), art14.sec4 "this subsection", art12.sec2 "this provision".
- 3 "this Article": art9C.sec6, art9D.sec2, art12.sec22.

## Unresolved

None. Not read on purpose: "this Constitution", "this Ordinance" (ordinance.sec4), "Articles of Impeachment" (art11.sec3). There is no reference to another law in the text.

## Readings

All 25 were read against their targets. Every cited paragraph label exists in its target and the target says what the citing text needs (for example art18.sec7 to art6.sec5(2) on sectoral seats, art7.sec10 to art6.sec25(4) and art6.sec26(2)). Some references point at provisions that are spent by their own terms (art6.sec5(2) three-term limit, referred to by art18.sec7); that is the sunset question of `const-sunsets`, not a broken reference.

## Findings added

None, because no reference is dangling, mis-numbered or points to a missing paragraph. No `data/findings/const-refs.json` or `PhLaw/Findings/ConstRefs.lean` exists. README and Audit.lean not touched (no finding names; `tools/audit_axioms.py` lists finding theorems only).

## Deviations

- `targets_exist` uses `decide +kernel`, not plain `decide`: plain `decide` hits the maximum recursion depth on a 311-string list. `+kernel` is the same kernel check as the one `cite` uses, with no axiom, and is not `native_decide`.
- References.json also lists self references ("this section") and "this Article", beyond the brief's examples, so the list is complete for the patterns.

## Gotchas

- A fresh worktree rebuilds `PhLaw.Const.*` (about 2 minutes) and `Refs` takes about 100 s to build, mostly the 25 `cite`s over long provisions.
- Paragraph labels are checked only by their presence as "(N)" in the target text.
