# Outcome: spl-penalties

The penalty clauses of the six special penal laws are Lean data (`PhLaw.Spl.clauses`, 76 clauses), each with a `cite` of the words that fix it, and 12 findings in `data/findings/spl-penalties.json` (proofs in `PhLaw/Findings/SplPenalties.lean`) set them against the Code's penalty scale, Act No. 4103 and RA 9346. Tests: `PhLawTest/SplPenalties.lean`.

## Modules

- `PhLaw/Spl/Model.lean`: `Term`, `Fine`, `Joins`, `Clause`, `clause`, `higherDegree`, `IslRule`, `islRange`, `islExcluded`, `barredByRa9346`, and the contract's theorems `higherDegree_lower` and `islRange_special_within`.
- `PhLaw/Spl/Ra9165.lean`, `Ra10175.lean`, `Bp22.lean`, `Ra3019.lean`, `Pd1612.lean`, `Ra9262.lean`: the clauses of each law, with cites `cNN_secS` (the NNth clause, in Sec. S) dated 2026-01-01.
- `PhLaw/Spl/Clauses.lean` joins them as `PhLaw.Spl.clauses`; `PhLaw/Spl.lean` imports both.

## Clauses modeled, per law

| law | clauses | sections |
|---|---|---|
| ra9165 | 38 | 4 (3), 5 (3), 6 (4), 7, 8 (3), 9, 10 (2), 11 (4), 12, 15, 16 (2), 17, 18, 19, 27, 29, 32, 37, 72, 91 (3), 92, 98 |
| ra10175 | 14 | 4 (3, the degree provisos), 6, 8 (7), 9 (2), 20 |
| bp22 | 2 | 1 (both paragraphs) |
| ra3019 | 2 | 9(a), 9(b) |
| pd1612 | 7 | 3(a) twice (up to 22,000 pesos, and above), 3(b) to 3(f), each with its value bracket |
| ra9262 | 13 | 6 (9: three injuries, attempt, 5(c) to 5(i)), 12, 21, 30, 44 |

Left out, with the reasons in `PhLaw/Spl/Clauses.lean`: the "maximum penalty shall be imposed" sentences of RA 9165 (they pick an end of a modeled clause); referrals to another clause or law (RA 9262 Sec. 6(a) first sentence, RA 3019 Sec. 3 last paragraph, PD 1612 Sec. 6, RA 9165 Sec. 26); six months of rehabilitation for a first use (RA 9165 Sec. 15); accessory penalties, disqualification and confiscation.

## Deviations from the contract

Written in `contracts/spl-penalty-model.change-request.md`; the contract is not edited.

- `Term` gains `lifeToDeath`, `yearsToLife lo` and `shift n`; `Fine` gains `atLeast lo` and `multipleCap lo hi cap`. The text prescribes these and the contract's constructors cannot hold them.
- BP 22's fine is `multipleCap 0 2 200000` (the text has no figure after "not less than"), not `multiple 1 2`.
- `Clause.section` is written `«section»` (`section` is a keyword).
- `higherDegree` picks whole penalties of the two scales first, because `lowerDegree` is not injective.

## Findings added (`spl-penalties-` prefix)

- `ra9165-death` (fossil): eleven RA 9165 clauses include death (eight "life imprisonment to death", Sec. 6 proximate cause, Sec. 29, and Sec. 98's "reclusion perpetua to death" for a minor), barred by RA 9346.
- `bp22-one-year` (model): BP 22's maximum of one year is Sec. 2's limit; the Act does not apply. Compared with the other laws.
- `isl-two-rules` (model): the two rules of Sec. 1 give different minimum ranges for all 21 clauses written in the Code's names (RA 10175, PD 1612, RA 9262; RA 9165 Sec. 98 gets no range under either rule), and different maximum ranges for 17. Both given, none chosen.
- `ra9165-reclusion-temporal-years` (model): 16 RA 9165 clauses write the span of reclusion temporal in years.
- `pd1612-brackets` (fossil): PD 1612's brackets are Art. 309's before RA 10951; the Code's are 100 times larger since 2017-09-16. Penalties differ in 3(a), 3(e), 3(f); 50,000 pesos is in the top bracket of PD 1612 and the third of the Code.
- `ra9262-attempt-floor` (model): "two degrees lower ... not lower than arresto mayor" gives arresto mayor for all three injuries; the floor decides two of them. "Prison mayor" is read as prision mayor.
- `ra10175-sec6-degrees` (model): Sec. 8's critical-infrastructure penalty is Sec. 6's one degree above prision mayor; no degree exists for RA 9165, BP 22 and RA 3019, which write years.
- `ra10175-ra9775-repealed` (fossil): the two child pornography clauses prescribe only "one degree higher" than RA 9775, which RA 11930 Sec. 44 repealed.
- `ra10175-sec9-names-sec7` (reference): Sec. 9 doubles "the fines imposable in Section 7"; Sec. 7 has none, the fines are in Sec. 8.
- `ra3019-sec9a-range` (model): "six years and one month" starts 29 days after prision mayor; only the other-law rule gives ranges.
- `bp22-fine-blank` (model): no figure after "not less than" in both saved copies.
- `model-theorems` (model): `higherDegree_lower`, `islRange_special_within` and the contract's examples.

## Checks and memory

Peak RSS from `/usr/bin/time -l lake build <module>`: `Spl.Model` 655 MB, the six law modules 667 to 675 MB, `Spl.Clauses` 304 MB, `Findings.SplPenalties` 894 MB, `PhLawTest.SplPenalties` 685 MB. Nothing was split. All the theorems use `decide +kernel` on lists of at most 76 clauses.

## Gotchas

- `section` is a keyword; the field needs guillemets everywhere (`c.«section»`).
- `lowerDegree` is not injective (reclusion perpetua and the pair "reclusion perpetua to death" both lower to reclusion temporal; a single period lowers to three periods), so "the inverse" needs a rule for the choice. A search that began with blocks gave nonsense (arresto mayor lifted to a block that starts in reclusion temporal); whole penalties first fixes it. The inverse is partial: it gives none for a part of one period.
- Under the Code's rule `islRange` takes `maxRange p 0 0`, so a single divisible penalty gets its medium period as the maximum range.
- `Fine.pesos 0 hi` means "not more than hi". `value (lo, some hi)` means more than `lo`, not more than `hi`.
- A scratch script of another node was run by mistake from the shared scratchpad; it overwrote `data/ra10175/amendments.json`. It was restored from git before any commit and the diff is empty.
- `tools/audit_axioms.py` needed no change: every theorem and cite of the findings file is named by a finding, and the model's two theorems are named by `model-theorems`.
