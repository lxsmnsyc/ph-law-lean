# Outcome: nirc-merge

## Built

- `data/nirc/printed/{a,b,c}/<law>.json`: the 32 as-printed edit files, moved with `git mv` from `data/nirc/edits/{a,b,c}/`, unchanged.
- `data/nirc/edits/<law>.json`: 32 files, 341 edits, full text only (no `partial`, no `x x x`). Written by `uv run python tools/merge_nirc.py`; `--check` exits 1 on any difference, any missing file or any extra file (`--dir=PATH` points it at another folder, for the tests).
- `tools/merge_nirc.py`: walks the laws in `replay.law_order`, keeps the running text of every section (applying each merged law with `replay.apply_edits`), and fills each partial edit from the text in force just before its law. It stops with the law and section when the rule does not settle one. `--report`, `--survey` and `--show=law:sec` are for work on merge.json.
- `data/nirc/printed/merge.json`: 74 decisions, one per law and section, each with `prev_lines` (the running line count it was written against; the tool stops when it differs, so a decision cannot be applied to a different text) and a `why`. Every decision that drops running text quotes the law's amending clause in its `why` ("Wording: the law says ...").
- `tests/test_nirc_merge.py` (683 tests, 6 skipped): see Verification.
- `data/nirc/sources/`: now holds the three second-copy sources (`elibrary-ra9334.html`, `elib-ra11256.html`, `og-ra11534.pdf`) and their `SHA256SUMS` lines (36 lines, sorted). The era tests and the extractors read them there.

### Counts

- Laws: 32. Edits: 341 (168 partial, 173 full: replace, insert or repeal; full edits pass through unchanged).
- Partial edits filled: 168. 7 of them print no `x x x` mark (RA 9294 Sec. 27, RA 9337 Sec. 34, RA 9361 Sec. 110, RA 10351 Secs. 8 and 288, RA 11635 Sec. 27, RA 12023 Sec. 288); the rest hold marks. Two print only `x x x` and a note (RA 11346 Sec. 288, RA 11976 Sec. 34).
- merge.json decisions: 74 (63 before the review, 11 added). The other 94 partial edits were filled by the rule alone.

### The fill rule

The result is the printed lines in order, each mark replaced by the running lines it stands for.

- A printed text line replaces the running line it matches. An order-preserving matcher scores label plus subject (three equal opening words, or most of the shorter line's words), six equal opening words alone (for relettered text) and similar text. A label that matches with another subject is not a match (rule R-a): the tool stops with the law and section until a `match` pin in merge.json says the printed paragraph replaces that running one. A replaced paragraph takes its labelled sub-items with it, unless a mark keeps them or the printed text prints sub-items of its own.
- A mark with a label or heading keeps the running paragraph with that label or heading, with its continuation lines and sub-paragraphs. The block is cut at the next printed line that falls inside it.
- A text line that is only the start of a running line, followed by a bare mark, is a join: the printed start, then the rest of the running line.
- A bare mark keeps the running lines between the paragraphs on either side. If printed labels skip a rank ((A) then (D)), the mark also stands for the gap.
- Punctuation printed after a mark (`x x x;`, `x x x; and`) replaces the ending of the last kept line.
- A running line between two printed paragraphs that nothing keeps is dropped. A partial edit with no mark: each printed paragraph replaces its match and the rest of the running text stays.
- The tail rule (R-b): with no closing mark, the running paragraphs after the last printed one stay. They go only where the law's wording shows it (`keep_tail: false`, with the wording quoted in `why`). There are three such cases: RA 10963 Sec. 86 and RA 11534 Sec. 28 (only the two table lines under (B)(5)(c), where the printed (c) changes "rates prescribed below" to "the rate of fifteen percent (15%)") and RA 11976 Sec. 109 (the changed chapeau). Every decision that drops running text starts its `why` with "Wording: the law says '...'" and names the drop with a key (`match`, `keep`, `keep_before`, `keep_tail: false`, `remove`, `after`, `join`, `relabel`, or `drops` for lines the rule drops by itself). `test_every_dropped_line_is_replaced_or_decided` enforces both.
- A label collision (replaces R-c): the clause "is hereby further amended to read as follows" covers the whole section, so it does not decide one paragraph. When a printed paragraph has the same label as a running one with another subject: if the enclosing paragraph is printed in full, with no elision line inside it, the printed paragraph is the new content and replaces the running one (RA 12214 Sec. 25(A)(3), `match`); if it stands next to an elision line, both stay and the printed one goes in as printed (RA 12214 Sec. 34(M), `insert`), with a lead for nirc-findings. The two sections carry the same amending clause and the rule is what tells them apart. Both `why`s say so.
- The tool stops when a labelled line would be dropped without a label of the printed text taking its place, when the labels come out of order, when a mark matches nothing, or when a label matches with another subject. merge.json settles these.

Decision keys: `match`, `only_pinned`, `keep`, `join` (true, false or "alone"), `after`, `keep_before`, `keep_tail` (false only), `continue`, `block`, `place`, `insert`, `remove`, `relabel`, `drops`. They are listed in the tool's docstring.

### Changes after review

- Label-only matches with another subject now stop the tool (finding 4). Of the 18 sections it stopped, 8 needed a pin (RA 10963 106 and 151, RA 11467 144, RA 11534 40, RA 12066 108 and 295, RA 12214 25 and 32); the other 10 now match on subject. Each pin has its reason.
- RA 12066 Sec. 108: printed (8) "Sales subject to zero percent (0%) VAT under special laws." replaces the running (8) "Services rendered to:" and its sub-items (i) and (ii). The refund-center paragraph the law prints next replaces the running refund-center proviso, and the proviso on (B)(1) and (B)(5) with its two conditions (running lines 24 to 26) stays in its running place, between the new (8) and the refund-center paragraph (second review: no closing mark and no wording that repeals it). The result reads oddly, since that proviso now follows a new (8) about special laws and (B)(5) is reworded: lead for nirc-findings. The paragraphs after (5% allocation, quarterly report), (9) offshore gaming and (C) stay under the closing mark.
- Second review. RA 11534 Sec. 28: the running 15% option proviso of (A)(1) (kept with `continue`) and the running (4) Offshore Banking Units paragraphs now stay (no wording repeals them); the section holds two paragraphs labelled (4) (Offshore Banking Units and the printed Branch Profits Remittances): lead for nirc-findings. The two table lines under (B)(5)(c) go, with the changed wording quoted. This shifted RA 11590, RA 12066 and RA 12214 Sec. 28 (their `prev_lines` and `keep` ranges moved). The proviso also stays in RA 12066 and RA 12214 Sec. 28 by the same rule. The drop test now needs each drop named by a key and a quoted clause; the informational entries got a `drops` key and a quoted clause.
- RA 12214 Sec. 34: the printed (M) goes in before the running (M) Premium Payments, which stays. The section holds two paragraphs labelled (M).
- RA 12066 Secs. 296 and 106: the three-year review paragraph (296) and the "gross sales" paragraph (106) are restored.
- RA 11256 Sec. 32 and every later copy (RA 12066 Sec. 32, RA 12214 Sec. 32): the running (B)(7)(a) to (h) had been lost after the new (i). The mark now keeps them before the new (i).
- RA 11976 Sec. 58: the bare "(D) Annual Information Return. -" keeps the running body (join: alone).

## Sections where the fill was not mechanical

All 74 are in merge.json with a reason. Four groups:

1. The law prints a mark and leaves out paragraphs after it (no closing mark): the unprinted end stays (the tail rule; most of these entries still say `keep_tail: true`, which is now the default). RA 9648 199, RA 10021 6, RA 10653 32, RA 10963 6, 32, 56, 58, 109, 114, 145, RA 11467 109, 263, RA 11534 25, 109, RA 11590 28, RA 11976 204, 245, RA 12066 28, RA 12214 34, RA 12316 148 (partly), and others in merge.json. Settled from the printed text: a law that reprints one paragraph does not repeal its neighbours.
2. The law reprints a block and relabels it, so the tool cannot pair lines by label: pins by `match` or `keep`. RA 10963 86 (estate tax, (A) and (B) relettered), RA 11467 141 to 144 and 288-A, RA 11590 25, 106, 288, RA 11976 236 (the annual registration fee is removed, so (B) onward move up), RA 12066 28, 32, 106, 293 (definitions renamed and relettered), 295, 300, RA 12214 24, 27, 28, 127, RA 12253 34.
3. Repeals by note: RA 11346 Sec. 288 (`remove` lines 6 to 15, Subsections (B) and (C)); RA 11976 Sec. 34 (`remove` (K), `relabel` the next paragraph (L) to (K)). The note says "the succeeding paragraph", one paragraph, so (M) keeps its letter and the lettering skips (L).
4. Judgement calls the printed text does not settle. Each has the reasoning in its `why`. They are the sections to read first:
   - RA 11534 Sec. 27: (D)(5) (capital gains on land and buildings) has no mark after printed (4). Kept.
   - RA 11534 Secs. 28 and RA 11976 Sec. 128: the printed text starts at `(1)` with no `(A)` heading line. The running `(A)` heading stays.
   - RA 11534 Sec. 34: skeleton law with one new paragraph; (A)(1)(b), (A)(1)(c), (A)(2), (B)(3), (M) and the closing paragraph stay.
   - RA 11976 Sec. 106: printed labels jump from (A) to (D); (A)(2), (B) and (C) stay because the labels show they exist.
   - RA 11976 Sec. 108: the printed "gross sales" paragraph takes the place of the "gross receipts" paragraph.
   - RA 11976 Sec. 109: new chapeau drops "(1)" and the cross-reference to Subsection (2); Subsection (2) (VAT election) is dropped.
   - RA 11467 Sec. 144: (C)'s penalty paragraphs kept without a mark (running lines 38 to 40); (B)'s packing, export and import paragraphs dropped.
   - RA 11467 Sec. 265: the law prints bare `(a)`; the running text of (a) stays (`join: "alone"`). RA 12214 Sec. 27 `(5)` heading is the same case; the running body of (5) stays.
   - RA 12023 Sec. 109: last mark is printed `(C) x x x.`; it is pinned to (CC) and keeps the running label (CC).
   - RA 12066 Secs. 106 and 296: the "gross sales" paragraph (106) and the three-year review paragraph (296) are neither printed nor marked, but no wording drops them, so they stay (tail rule).
   - RA 12214 Sec. 34: the printed `(M) An additional deduction ...` goes in as printed and the running `(M) Premium Payments ...` stays (label collision next to an elision line).
   - RA 12066 Sec. 108: see Changes after review.
   - RA 11976 Sec. 58: bare `(D) Annual Information Return. -`; the running body stays.
   - Relettering drops with no pin, each settled by an informational decision that quotes the clause and the lettering: RA 10963 Secs. 79 (running (D) Personal Exemptions and (F) Husband and Wife), 101 (running (A)(1) dowries), 128 (running (3) Exceptions), RA 11976 Sec. 248 (running (2) filing with another officer).
   - RA 12316 Sec. 148: the running paragraph on raw materials stays after (m); the two old suspension paragraphs go.

## RA 9337 Secs. 111 and 117

Both stay full replaces. The page prints "Section 111 ... is hereby further amended to read as follows" and "Section 117 ... is hereby further amended to read as follows", and neither section holds an `x x x` line, so the printed text is the whole section.

- Sec. 111: the printed text has (A) and (B) with one unnumbered paragraph and the definition of "processing". The running (B)(1) and (B)(2) labels and the running (B)(2) public works contractors paragraph are not printed, so they go.
- Sec. 117: the table ends at "Taxis ... 2. Provincial | 2,400". The two running lines "Car for hire (with chauffer)" and "(without chauffer)" are not printed, so they go.

The two edits pass through unchanged. If someone reads the omission as a printing slip, it is a finding for nirc-findings, not a merge change.

## Deviations

- The three extractors (`tools/extract_nirc_a.py`, `_b.py`, `_c.py`) are outside the owned paths. Each had one path changed (`OUT`) so that `--check` and a rerun write to `data/nirc/printed/<era>/`.
- `tests/test_nirc_survey.py` is outside the owned paths. Its `test_sums_file_matches_pages` requires every `SHA256SUMS` name to be a listed law page, so merging the second-copy lines (as the brief asks) broke it. It now also accepts any name whose stem is the `source` of a printed edit file or of one of its corrections (`correction_sources()`), as the orchestrator asked after review.
- `tools/replay.py` is not changed.
- RA 12253 Sec. 151-A(A) has no paragraph (2) in Lawphil or E-Library. Nothing is invented: the merged text has no (2).
- Printed labels the law misprints are kept as printed in text lines (`(1) General`, `(C) x x x.` for (CC)). The one exception is a pinned mark: it keeps the running label.

## Stubs left

- None.

## Gotchas

- A decision is tied to the running text by `prev_lines`. If an earlier law's decision changes, every later decision for the same section needs a fresh look; the tool stops at the first mismatch.
- `edits/` must hold only the flat `<law>.json` files: `replay` finds an edit file with `rglob`.
- `--survey` goes on after a section it cannot settle and uses the printed text; do not trust its output for those sections.
- A merged line may be a printed start joined to a running remainder, or a running line with a changed ending (`; and` becomes `;`). The tests allow both.

## Proposed learnings

- Keep the printed fragments and the merged full text in separate folders, and make a tool regenerate the second from the first | a hand edit of generated text is then caught by `--check` | data/nirc | yes (`test_check_fails_on_a_hand_edit`)
- A merge decision that depends on a line count carries that count | a change to an earlier decision cannot silently shift a later one | data/nirc/printed | yes (the tool stops)

## Leads for nirc-findings

From the era outcomes (typos kept as printed):

- RA 9504 Sec. 24 "Over P5000,000"; RA 10378 Sec. 28 "(3). International - Carrier."; RA 10351 Sec. 143 "(] 80) days"; RA 10351 Sec. 141 "(B1R)"; RA 11467 Sec. 141(D)(2) "Fifty-two pesos (P59.00)"; Sec. 141 "(A.)" and "twenty-two percent 22%)"; Sec. 263 "(P100.000.00)"; Sec. 265 "(P50,000,000,00)"; RA 10963 Sec. 181 printed as "Sec. 180"; RA 12316 Sec. 148 heading "Manufactures Oils and Other Fuels."; RA 12023 Sec. 108 "Use of Lease"; Sec. 114 "payment" lower case; RA 11976 Sec. 236 "Registration, Requirements."; Sec. 269 "violations ..." lower case; Sec. 114 "return and Payment ..." lower case; RA 12066 Sec. 106 "zero percent (5%)"; RA 11976 Sec. 21 table "P3,000.00"; RA 9504 Sec. 84 table 550,000.
- CREATE Secs. 291 and 292 re-sectioning (user decision at nirc-replay); RA 10378 Sec. 109 chapeau without "(1)"; RA 12253 Sec. 151-A(A) has no (2); RA 9238 Secs. 121 and 122 "restored with amendments"; RA 12312 repeal of RA 11590; RA 11953.

New from the merge:

- Labels the law misprints: RA 12023 Sec. 109 `(C) x x x.` for (CC); RA 12253 Sec. 34(B)(1) "(1) General" and (B)(2) "No declaration shall be allowed"; RA 12214 Sec. 28(A)(7) "Offshore Gaming Licenses"; RA 12214 Sec. 34 prints a new `(M)` beside the existing (M) (the law may have meant (N)); RA 11976 Sec. 34 lettering skips (L) after the note repeal.
- Laws that leave out marks: RA 11467 Sec. 265 bare `(a)`; RA 12214 Sec. 27 `(5)` heading with no body; RA 11534 Sec. 28 and RA 11976 Sec. 128 omit the `(A)` heading; RA 11534 Sec. 27 gives no mark for (D)(5).
- Paragraphs that stay or go on judgement (see the list above): RA 11976 Secs. 106, 108, 109; RA 12066 Secs. 106, 108 and 296; RA 11467 Sec. 144; RA 11534 Sec. 34.
- From the review: RA 12214 Sec. 34 has two paragraphs labelled (M) (the PERA deduction and Premium Payments); RA 12066 Sec. 296 may have meant to drop the three-year review paragraph; RA 12066 Sec. 108(B)(8) leaves the 5% allocation and quarterly report paragraphs after the new refund-center paragraph; RA 12214 Sec. 25(A)(3) replaces Capital Gains with the cinematographic film owner (no paragraph is said to be added); RA 12214 Sec. 32(B)(7)(g) and (h) are replaced in place and the running (i) gold sale stays after them; RA 11976 Sec. 58(D) heading with no body; RA 10963 Sec. 33 prints `(a)` for (A).
- RA 9337 Sec. 111 drops (B)(2) public works contractors and Sec. 117 drops two "car for hire" lines, both with "amended to read as follows" and no mark.

## Verification

- `uv run python tools/merge_nirc.py --check`: `ok: 32 files`.
- `uv run pytest -q tests/test_nirc_merge.py tests/test_nirc_edits_a.py tests/test_nirc_edits_b.py tests/test_nirc_edits_c.py tests/test_edit_format.py`: 747 passed, 2 skipped.
- `tests/test_nirc_merge.py` covers: one merged file per law; no `partial` and no `x x x` in `edits/`; the same laws and edits in the same order as `printed/`, full edits unchanged; every printed line (text, or the words before a mark) shows in the merged text in order (168 sections); every merged line is printed text or a running line of the previous text, in running order, or a printed start joined to a running remainder; `merge_nirc.py --check` passes, fails on a hand edit and fails on an extra file; the merged edits apply in order with `replay.apply_edits` with no missing or doubled section; merge.json entries have a reason, `prev_lines` and known keys and each names a partial edit; the second-copy sources are in `data/nirc/sources/` with matching hashes.
- Full `uv run pytest -q`: 4 failed, 1310 passed, 2 skipped. The 3 nirc failures in `tests/test_instrument.py` (`test_every_article_is_in_a_group[nirc]`, `test_gen_lean_check_passes[nirc]`, `test_committed_versions_equal_replay[nirc]`) are the allowed ones: `data/nirc/versions/` and `PhLaw/Nirc*` come with nirc-replay. The 4th, `tests/test_nirc_survey.py::test_sums_file_matches_pages`, failed because `SHA256SUMS` now lists the three moved second-copy sources; fixed (see Deviations). Rerun of that file: 138 passed.

## Size

- Estimated L, actual L. The decisions took most of the time: a wrong state in one section moved the line numbers of every later law.
- Risk estimated medium, measured medium. The 168 fills are checked against the printed text and the previous text by the tests, but the judgement calls above need a human reader.
