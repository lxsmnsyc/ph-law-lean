# Log: nirc-timeline

- Worktree was on a stale base; renamed branch to feat/nirc-timeline and reset to main.
- Counted the history first with a throwaway script over `PhLaw/Nirc/*.lean` and `data/nirc/versions/`. 339 sections, 292 in the base text, 4 repealed, no restore, no change back.
- Wrote `PhLaw/Findings/NircHistory.lean` with `decide +kernel` theorems. First build is slow because it builds the whole NIRC.
