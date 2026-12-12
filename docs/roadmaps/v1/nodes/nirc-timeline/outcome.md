# Outcome: nirc-timeline

## Built

- `PhLaw/Findings/NircHistory.lean`: 12 theorems in `PhLaw.Findings.NircHistory`, all `decide +kernel`, over `nirc.articles` and each section's `history`.
- `data/findings/nirc-history.json`: 8 findings, category `history`, proof `lean`.
- Findings:
  - Section counts: 339 sections, 292 in the base text of 1998-01-01, 47 inserted later.
  - Most amended: Sec. 109 has 11 dated versions and is the only one; Sec. 27 has 10 and is the only one; Sec. 34 has 9.
  - Laws: RA 10963 (TRAIN) has 80 versions, RA 11976 40, RA 12066 29. Apart from the base text, no law has more than 80 and only TRAIN has more than 40.
  - Never amended: 159 sections have only the 1998-01-01 text. 35 more have one version, made by the law that inserted them.
  - Repealed: exactly Secs. 35, 62, 89 (RA 10963) and Sec. 29 (RA 11534).
  - Inserted: RA 11534 21 sections, RA 10963 8, RA 12253 5.
  - No repeal was restored and no section changed back to the wording of two versions earlier.
  - RA 11346 and RA 11467 share 2020-01-01: 20 versions there, 8 and 12, never on one section.

## Deviations

- The worktree started on a stale base without the node. Reset to `main` as instructed.
- The statements count versions in `history`. A section amended by a law in the amendment list but with identical text would not show a version; the replay theorem in `PhLaw.Nirc` covers that.

## Stubs left

- None.

## Gotchas

- `ra8424` has a version for every base section, so the "law with most versions" theorems exclude it.
- A version that is a section's first is an insertion or the base text, so a law's version count is amendments plus insertions (TRAIN: 72 + 8).
- The "restored" finding is a negative: the data holds no repeal followed by a version. RA 9238 "restored" Sec. 121 and is stored as an amendment of a section never repealed.

## Proposed learnings

- None.

## Verification

- `lake build`: pass. The module builds in about 25 s.
- `uv run pytest -q`: 1660 passed, 6 skipped (slow on a loaded machine, 24 min).
- `bash tools/audit.sh`: ok, 456 names, no sorry, native_decide or custom axiom.
- Reran `tools/gen_root.py`, `tools/audit_axioms.py`, `tools/readme.py`.

## Size

- Estimated M, actual M.
- Risk estimated low, measured low. Kernel runs of the module are about a minute on an idle machine.
