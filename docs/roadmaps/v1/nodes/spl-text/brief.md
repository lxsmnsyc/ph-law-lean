---
id: spl-text
title: The six special penal laws as instruments with history
status: done
spent: 421297
priority: should
type: feature
milestone: special-penal
size: L
risk: medium
added: 2026-12-15
verify: uv run pytest -q tests/test_spl_text.py && uv run python tools/gen_lean.py ra9165 --check && uv run python tools/gen_lean.py ra10175 --check && uv run python tools/gen_lean.py bp22 --check && uv run python tools/gen_lean.py ra3019 --check && uv run python tools/gen_lean.py pd1612 --check && uv run python tools/gen_lean.py ra9262 --check
owns:
  - data/ra9165/instrument.json
  - data/ra10175/instrument.json
  - data/bp22/instrument.json
  - data/ra3019/instrument.json
  - data/pd1612/instrument.json
  - data/ra9262/instrument.json
  - data/ra9165/versions/**
  - data/ra10175/versions/**
  - data/bp22/versions/**
  - data/ra3019/versions/**
  - data/pd1612/versions/**
  - data/ra9262/versions/**
  - data/ra9165/edits/**
  - data/ra10175/edits/**
  - data/bp22/edits/**
  - data/ra3019/edits/**
  - data/pd1612/edits/**
  - data/ra9262/edits/**
  - data/ra9165/corrections.json
  - data/ra10175/corrections.json
  - data/bp22/corrections.json
  - data/ra3019/corrections.json
  - data/pd1612/corrections.json
  - data/ra9262/corrections.json
  - PhLaw/Ra9165.lean
  - PhLaw/Ra10175.lean
  - PhLaw/Bp22.lean
  - PhLaw/Ra3019.lean
  - PhLaw/Pd1612.lean
  - PhLaw/Ra9262.lean
  - PhLaw/Ra9165/**
  - PhLaw/Ra10175/**
  - PhLaw/Bp22/**
  - PhLaw/Ra3019/**
  - PhLaw/Pd1612/**
  - PhLaw/Ra9262/**
  - tools/parse_spl.py
  - tests/test_spl_text.py
  - PhLawTest/SplText.lean
shared:
  - data/ra9165/sources/**
  - data/ra10175/sources/**
  - data/bp22/sources/**
  - data/ra3019/sources/**
  - data/pd1612/sources/**
  - data/ra9262/sources/**
  - data/ra9165/amendments.json
  - data/ra10175/amendments.json
  - data/bp22/amendments.json
  - data/ra3019/amendments.json
  - data/pd1612/amendments.json
  - data/ra9262/amendments.json
  - data/dates-check.json
  - PhLaw.lean
  - Audit.lean
  - README.md
  - tools/readme.py
  - tools/audit_axioms.py
  - tests/test_instrument.py
depends_on:
  - on: spl-survey
    kind: hard
    why: the amendment lists and saved pages
---

# The six special penal laws as instruments with history

## Goal

Add the six special penal laws as instruments with history: `ra9165` (Comprehensive Dangerous Drugs Act of 2002), `ra10175` (Cybercrime Prevention Act of 2012), `bp22` (Bouncing Checks Law, 1979), `ra3019` (Anti-Graft and Corrupt Practices Act, 1960), `pd1612` (Anti-Fencing Law of 1979) and `ra9262` (Anti-Violence Against Women and Their Children Act of 2004). Each gets `data/<id>/instrument.json` (unit `Section`), its base text as enacted in `data/<id>/versions/<effective>.json`, the edits of every law in its `amendments.json`, the replayed versions, and generated Lean (`PhLaw.<id>.sec<n>`, the three theorems `replay_ok`, `history_ok` and `listed_ok`).

## Context

- Layout: `contracts/instrument-layout.md` (v3) and `contracts/edit-format.md`. Follow `act4103` and `labor` as built: `tools/survey.py`, `tools/replay.py <id>`, `tools/gen_lean.py <id>`, `tools/gen_root.py`. Do not change `PhLaw/Kernel/` or those tools; if a tool cannot take a law, write a change request.
- One parser for all six, `tools/parse_spl.py`, reading the saved pages. Keep each law's text as printed. A word is corrected in `data/<id>/corrections.json` only when two other copies of the same sentence print it; otherwise it stays and `spl-refs` can make it a finding.
- Section ids follow each law's own numbering, with letter suffixes as printed (`"5-A"`). RA 9165 has Articles grouping Sections: the unit is still `Section`; Articles become module groups when that keeps modules near 1 GB peak RSS.
- Keep each Lean module near 1 GB peak RSS (measure with `/usr/bin/time -l lake env lean <file>`). Split groups if a module goes over.
- Read `spl-survey`'s outcome (`docs/roadmaps/v1/nodes/spl-survey/outcome.md`, or archived: `git log --all --oneline -- docs/roadmaps/v1/nodes/spl-survey/outcome.md`).
- Orchestrator decisions after the survey review:
  - RA 11930 Sec. 44 repeals only paragraph (c)(1) of RA 10175 Sec. 4. `amendments.json` lists it as `"4" repeal`; write its edit as an `amend` of Sec. 4 whose new text is Sec. 4 without paragraph (c)(1), keeping the rest as printed, and change the `amendments.json` action to `amend` with that reason in `evidence` (a shared path for this node). Sec. 8 still cites 4(c)(1): leave it, `spl-refs` makes it a finding.
  - Add the three base-date entries the survey deferred to `data/dates-check.json` once each `instrument.json` exists: RA 9165 2002-07-04 (lexifina 2002-06-19, the publication day), RA 10175 2012-10-03 (lexifina 2012-11-13, counted from the Gazette; the clause allows two newspapers, printed 2012-09-18: kind reading), PD 1612 1979-03-02 (lexifina 1979-06-15, the implementing rules' date: theirs-wrong).
- Check the dates in `data/<id>/amendments.json` against the versions written; `tests/test_dates_check.py` must still pass.

## Acceptance

- [ ] `tools/gen_lean.py <id> --check` passes for all six, and `lake build` proves `replay_ok`, `history_ok` and `listed_ok` for each.
- [ ] `tests/test_spl_text.py` checks section counts, headings, that every edit's replaced text is printed in the amending law, and some known sentences of each law.
- [ ] `PhLawTest/SplText.lean` cites at least one section of each law at its base date and, where amended, at today's date.
- [ ] Full check passes: `lake build && uv run pytest -q && bash tools/audit.sh`, and `uv run python tools/readme.py --check`.

## Notes for the worker

- 8 GB of RAM: run one `lake build` at a time, in the foreground. Full pytest takes about 4 minutes; run it in the foreground with a long timeout.
- Never bypass the commit hooks.
