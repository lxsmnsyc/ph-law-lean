# Blindspot checklist

- **Data and migrations**: `data/` formats are frozen in `amendment-list` and `edit-format` before extraction starts. Regeneration is deterministic (acceptance in `corpus-base`, `replay`, `gen-lean`). No stored user data.
- **Compatibility**: N/A. New repo, no existing users or formats.
- **Public designs**: `lean-text-api` is public and approved 2026-12-11. `bills` needs its own public contract before it is refined. The README is the other public output and is a gate.
- **Auth and permissions**: N/A. Local library, no service.
- **Failure modes**: fetches fail on 403 (Official Gazette). Covered by the browser fallback note in `amendments-survey`, `corpus-base`, `constitution-text`. Fetched pages are saved with SHA-256 so later runs do not need the network.
- **Concurrency**: parallel worktrees each run `lake build`. `.lake/` is per worktree, so builds do not share state. Generated files have one owner each.
- **Limits**: about 236,000 characters of RPC text and about 300 edits in the kernel. Covered by `kernel-spike`, which also times the replay proof.
- **Security**: fetched HTML is untrusted input. Parsers read it as data only. No fetched code runs.
- **Observability**: N/A. `lake build` time is recorded in `gen-lean` outcome.
- **Performance**: `kernel-spike` sets the per-`cite` time limit, written into `lean-text-api`. `gen-lean` records build time.
- **Testing**: pytest for data contracts and round trips, `#guard_msgs` tests for `cite`, the audit for axioms. Mutation tests are a should node.
- **Local files**: none needed. No `.env`.
- **Developer experience**: `cite` error messages name the article, date and quote (`kernel` acceptance). `#quote` and `#history` exist for readers.
- **Rollout**: N/A. Local repo, no release.
- **Cleanup**: `PhLawTest/Stub.lean` stays as a test fixture in the test library, never imported by `PhLaw`. `kernel` deletes `spike/`.
- **Coverage**: N/A. Not imported from existing documents.
- **Dependencies**: no Lean dependencies. Python dependencies limited to what the parsers need, chosen in `scaffold`. Licenses noted in `NOTICE`.
