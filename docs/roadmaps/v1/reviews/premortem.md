# Premortem

It is some weeks from now and the roadmap shipped late or failed. The five most likely reasons:

1. **The kernel cannot prove `replay_ok` over 236,000 characters and about 300 edits in reasonable time.** Change: `kernel-spike` times exactly this case before anything depends on it. If it fails, fall back to per-article replay theorems (one per article, each small) and say so in the contract. Accept the risk with that fallback.
2. **The amendment list misses laws, especially Marcos-era PDs later repealed by EO 187 (1987) and similar.** The replay then disagrees with the consolidated edition in ways that look like extraction errors. Change: `amendments-survey` uses at least two sources and is a gate. `replay` classifies every difference by cause and is a gate too.
3. **No reliable source for many amending laws' text.** Lawphil covers RAs well, but older Acts, CAs and PDs may be missing or badly OCR'd. Change: allow a browser fetch from the Official Gazette or the Supreme Court E-Library, record the source per law, and list laws with no clean text in `edits-pre1986` outcome instead of guessing.
4. **Amending laws that change words inside an article, or renumber articles, break the whole-article `replace` model.** Change: `edit-format` already says partial changes are stored as full `replace` with the change logged. Renumbering (for example rape from Art. 335 to Art. 266-A) is a `repeal` plus an `insert`. Accept the risk.
5. **Reading findings turn out thin or wrong, so the README has little to show.** Change: `fossils` and `penalty-model` give Lean-proved findings that do not depend on reading. The `readme` gate lets the user drop weak reading findings before the milestone closes.
