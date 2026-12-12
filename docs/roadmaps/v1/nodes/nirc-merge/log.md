# Log: nirc-merge

- Branch renamed to `feat/nirc-merge` and reset to `feat/nirc-history` (52abbeb).
- Moved `data/nirc/edits/{a,b,c}/*.json` to `data/nirc/printed/{a,b,c}/` with `git mv`, unchanged. The three extractors and the three era tests now read and write there.
- Moved the three second-copy sources (`elibrary-ra9334.html`, `elib-ra11256.html`, `og-ra11534.pdf`) to `data/nirc/sources/`. The two era `SHA256SUMS` files are merged into `data/nirc/sources/SHA256SUMS` (36 lines, sorted by name).
- Wrote `tools/merge_nirc.py`. First pass with the plain rule flagged 139 of 168 partial edits. After matching refinements (order-preserving line matcher, joins, label-skip extents, overlay mode for edits with no mark) 24 were left. The drop rule then flagged more (labelled lines that no mark keeps), up to 37.
- Wrote decisions into `data/nirc/printed/merge.json` in date order, one law at a time, because a wrong state of one section moves the line numbers of every later law. Each entry has `prev_lines` (the running line count it was written against) and a `why`. The tool stops in strict mode when `prev_lines` is wrong.
- Added decision keys while working: `only_pinned`, `keep_before` with ranges, `continue` (true or a count), `after` (running words a printed start stands for), `join: "alone"` (a bare label or heading whose mark the law left out), and note repeals with `remove` and `relabel`. A pinned match now beats leaving a line unmatched.
- The first decisions of the run were written against states that later decisions changed (RA 10963 Sec. 6, RA 11976 Sec. 106, RA 11590 Sec. 288, RA 12023 Secs. 109 and 288, RA 12214 Sec. 34, RA 12253 Sec. 34). `prev_lines` caught them; each was re-read and fixed.
- Judgement calls that no mark or printed repeal settles are in the outcome under "Sections where the fill was not mechanical".
- RA 9337 Secs. 111 and 117: checked on the saved page. See the outcome.
- All 32 files written to `data/nirc/edits/`. `--check` reports `ok: 32 files`.

## Review fixes

- Rule R-a: a label match with another subject now stops the tool (`?printed line ... by label alone, with another subject`), even in a section that has a merge.json entry; only a `match` pin settles it. The matcher also learned same-label-same-subject (three equal opening words, or most of the shorter line's words), so 10 of the 18 stopped sections needed nothing; 8 got pins.
- A replaced text line now takes its labelled deeper sub-items with it unless a mark follows or the printed text prints sub-items of its own.
- Rule R-b: the default for an unprinted tail is that it stays. `keep_tail: false` is left in three entries (RA 10963 Sec. 86, RA 11534 Sec. 28, RA 11976 Sec. 109) with the wording quoted. RA 12066 Secs. 296 and 106 restored. Every entry that drops running text now starts its `why` with the amending clause.
- Rule R-c: new decision key `insert`. RA 12214 Sec. 34 keeps both paragraphs labelled (M).
- Found while redoing RA 11256 Sec. 32: the old output had lost the running (B)(7)(a) to (h) (the mark before the new (i) kept nothing). Fixed with a `keep` pin; RA 12066 Sec. 32 and RA 12214 Sec. 32 followed.
- Proof that the two new tests catch the old RA 12066 Sec. 108 output: run on the old `edits/ra12066.json` (copy of the committed file) they gave `orphaned_sub_items`: "(i) Registered enterprises within a separate customs territory ... follows 'The DOF shall establish a VAT refund center ...'; its parent '(8) Services rendered to:' is not above it", and `unexplained_drops` (no decision): "running line 21 '(8) Services rendered to:'". On the new output both return nothing for the orphan check; the drop check is covered by the decision. The unit tests `test_orphan_check_fails_on_the_old_ra12066_sec108_output` and `test_drop_check_fails_on_the_old_ra12066_sec108_output` keep a cut-down copy of that output in the test file.
- tests/test_nirc_survey.py now accepts a SHA256SUMS name when its stem is a `source` named in data/nirc/printed.

## Second review fixes

- Collision rule replaces R-c (see outcome.md). Both `why`s (RA 12214 Secs. 25 and 34) state it and say that the sections share one amending clause.
- RA 12066 Sec. 108: the proviso on (B)(1) and (B)(5) and its two conditions are restored with `keep_before: {"10": [[24, 26]]}`. The `why` now opens with the quoted clause and logs a lead.
- RA 11534 Sec. 28: the OBU paragraphs and the 15% option proviso stay; only the two table lines go, with the changed wording ('rates prescribed below' to 'the rate of fifteen percent') quoted. RA 11590, RA 12066 and RA 12214 Sec. 28 shifted: `prev_lines` and `keep` ranges updated, and RA 12214 got `continue` so the proviso stays after the reprinted rate paragraph.
- `test_every_dropped_line_is_replaced_or_decided` now needs, for a decided section, a key that names each unexplained drop and 'Wording: the law says' in the `why`. New key `drops` for entries that only document drops the rule makes. 14 whys got a quoted clause.
- Fail proof: on the RA 12066 Sec. 108 entry of commit 613145b (keep_before false for the proviso, `why` opening 'Rule R-a. The clause is ...') the check reports 'running line 21 (8) Services rendered to: ... the why quotes no wording of the law' and the same for lines 22 to 26 (seen on the real data before the why was fixed). The unit test `test_drop_check_fails_on_the_613145b_ra12066_sec108_output` keeps a cut-down copy: it fails on the quote, passes once the quote is added, and fails again when the keys are removed.
