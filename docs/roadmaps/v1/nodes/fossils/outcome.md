# Outcome: fossils

## Built

- `PhLaw/Findings/Fossils.lean`: dated `cite`s for every quote, the helpers `lawAt`, `editedBy` and `hasAt`, and 20 theorems by `decide +kernel`. Namespace `PhLaw.Findings.Fossils`. Imports `PhLaw.Rpc`, `PhLaw.Const` and the three statute modules. Builds in about 13 s.
- `data/findings/fossils.json`: 14 findings. The quotes come from the `cite` lines of the Lean file.

## Acceptance

- Death penalty today: `fossil-death-penalty-in-force`. A theorem counts 23 listed articles (`death_in_force_count`, `death_in_force_distinct`). `ra9346_edits_no_article` shows RA 9346 made no version.
- Death penalty 1987-02-02 to 1993-12-31: `fossil-death-text-survives-constitution` and `fossil-ra7659-restores-death`. Art. 114 on the same dates is `history-death-text-through-constitution`, not repeated.
- Constitution against RPC: Sec. 19 is covered by the two death findings above. Sec. 13 and Sec. 22 have no finding (see Rejected).
- Age: `contradiction-art12-age-vs-ra9344-sec6`, `contradiction-arts13-68-101-vs-ra9344-sec6` and `fossil-arts342-343-age-twelve-after-ra11648`.
- Places and offices: `fossil-philippine-islands`, `fossil-insular-art222`, `fossil-national-assembly-art145`, `fossil-united-states-arts116-139-307`, `fossil-court-of-first-instance-art360`, `fossil-director-of-prisons-arts84-85`.
- "Act No. 4180": `fossil-ra9346-act-4180`.
- Peso amounts: `fossil-peso-amounts-before-ra10951`.
- JSON lists each claim, its kind and its theorem name: yes.

## Origin of each old phrase

- 1932 original text: "Philippine Islands" (Arts. 2, 116, 118, 127, 161, 196, 203), "Insular" (Art. 222), "United States" (Arts. 116, 139, 307), "Court of First Instance" (Art. 360, province wording), "Director of Prisons" (Arts. 84, 85), age twelve (Arts. 342, 343), and the peso amounts of Arts. 59, 196, 198, 199, 272, 273, 321, 322 and 323.
- CA 264 (1938-04-22): "National Assembly" in Art. 145. CA 235 (1937-09-16): the amounts of Art. 195. RA 4363: the wording "Court of First Instance of the City of Manila" in Art. 360. RA 8177: "Director of the Bureau of Corrections" in Art. 81. RA 7659 (1993-12-31): the Art. 47 age exception and the Art. 248 wording.

## Readings named in the findings

- RA 9346 Sec. 1 overrides the wording of the 23 articles. The repo's history records no RA 9346 version, so the "amended accordingly" effect is not in the text.
- RA 9344 Sec. 6 overrides Art. 12(3), Art. 13(2) and Art. 68 for ages nine to eighteen. Art. 68 depends on Art. 80, which is repealed. Art. 101 is the civil liability rule and Sec. 6 keeps civil liability, so Art. 101 is a leftover age band and not a clash.
- The National Assembly in Art. 145: the repo shows only that the phrase first appears on 1938-04-22 (CA 264). Any description of the body is a reading from outside the repo.
- The death list leaves out four borderline articles: Art. 9 (a definition), Arts. 82 and 84 (how a death sentence is carried out) and Art. 153 ("has been legally executed"). Each has a `cite`.
- The Constitution took effect on 1987-02-02. The date comes from outside the repo.
- RA 7659 is the law by which Congress "hereafter provides" for death under Sec. 19. No claim that it satisfies the Constitution.
- The old names (Philippine Islands, Insular, National Assembly, United States, Court of First Instance, Director of Prisons) are obsolete. Lean proves the old name is in the text and unchanged. The replacement name rests on the Constitution cites and on law outside the repo.
- The number 4180 in RA 9346 Sec. 3 is a mistake for 4103.

## Rejected candidates (14)

- Constitution Art. III Sec. 13 (bail and reclusion perpetua): no RPC article mentions bail except Art. 284, a bond against threats. No conflicting wording.
- Sec. 22 (ex post facto) against Arts. 21 and 22: Art. 21 forbids a penalty not prescribed before the act and Art. 22 gives retroactive effect only when it favors the accused. They agree. Art. 22 excludes a habitual criminal from that favor. This is no conflict: Sec. 22 reads "No ex post facto law or bill of attainder shall be enacted", and the exclusion only leaves the penalty in force at the time of the act. It adds no penalty after the act. Reading: that meaning of "ex post facto" is from outside the repo.
- Sec. 19 "cruel, degrading or inhuman" against Arts. 235 and 248: those words describe offences, not penalties.
- Lethal injection, Art. 81 and RA 8177: already in `history-art81-lethal-injection-after-ra9346`.
- Art. 80 repealed but cited: already in `art80-repealed-still-cited` (reading-book1).
- Art. 365 "Automobile Law": no law in the repo repeals or replaces it, so no cite can show it is gone.
- Art. 347 "legitimate child": no outside law in the repo changes the term.
- "Chief Executive" (Arts. 5, 14, 19, 134, 158, 159, 161): a description of the President, not a dead office.
- "Administrative Code" (Arts. 86, 213): refers to the code "in force", so it follows any replacement.
- "Governor-General", "Philippine Constabulary", "justice of the peace": not in the current text.
- "municipal court of the city or capital" and "provincial or city fiscal" (Art. 360): the repo holds no law that replaces these bodies, so no cite shows them gone.
- "penitentiary of Bilibid" (Art. 84): the name of a place. No law in the repo closes or renames it.
- Age seventy (Arts. 13, 47, 83, 160): no outside law in the repo.
- Art. 236 "public officer or employment": a style point, not a fossil.

## Gotchas

- A scan of all 379 articles for death phrases inside the kernel did not finish in 10 minutes (one date, 8 phrases). The 23 articles are listed by hand from a Python search. Lean proves each listed article and that the list has 23 distinct entries. It does not prove that no other article names death.
- The 23 articles are listed in the statement of the first finding and in `deathArticles`. Edit both together.
- The cites and the JSON quotes came from one scratch script, not committed. Edit the Lean file and the JSON together.

## Stubs left

- None.

## Verification

- `lake build PhLaw.Findings.Fossils`: pass.
- `python3 tools/gen_root.py` and `python3 tools/audit_axioms.py`: pass (203 names).
- `bash tools/audit.sh`: pass.
- `uv run pytest -q tests/test_findings.py`: 5 passed.
- Tamper test: changing a quoted word fails the build. Restored.

## Size

- Review fixes: nine items applied (see `log.md`).
- Estimated M, actual M. Risk estimated low, measured low.
