"""Merged NIRC edits (node nirc-merge): data/nirc/edits/*.json.

`tools/merge_nirc.py` fills every partial edit of data/nirc/printed/ from the
running text and writes full text to data/nirc/edits/. These tests check that
the files hold full text only, that they follow the printed text, that they
keep nothing the previous text did not hold, that the tool regenerates them
exactly, and that they apply in order with `tools/replay.py`.
"""

import hashlib
import json
import re
import shutil
import subprocess
import sys

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import merge_nirc  # noqa: E402
import replay  # noqa: E402

NIRC = DATA / "nirc"
EDITS = NIRC / "edits"
PRINTED = NIRC / "printed"
TOOL = ROOT / "tools" / "merge_nirc.py"
MARK = re.compile(r"(?:^|\s)x x x(?=$|[\s.,;:)])")
LEADING_LABEL = re.compile(r"^\s*(?:\([A-Za-z0-9.]+\)|\d+\.)\s*")
DECISION_KEYS = {
    "law", "section", "prev_lines", "why", "match", "only_pinned", "keep", "keep_before", "keep_tail", "join",
    "continue", "after", "block", "place", "remove", "relabel", "insert", "drops",
}


def laws() -> list[dict]:
    return replay.law_order(replay.amendments("nirc"))


def merged_file(law: str) -> dict:
    return load_json(EDITS / f"{law}.json")


def printed_file(law: str) -> dict:
    found = sorted(PRINTED.rglob(f"{law}.json"))
    assert len(found) == 1, f"{law}: {len(found)} printed files"
    return load_json(found[0])


def tokens(line: str) -> list[str]:
    """Lower-case words of a line without its leading label."""
    return re.findall(r"[a-z0-9]+", LEADING_LABEL.sub("", line, count=1).lower())


def contains(whole: list[str], part: list[str]) -> bool:
    if not part:
        return True
    size = len(part)
    return any(whole[i : i + size] == part for i in range(len(whole) - size + 1))


def printed_pieces(text: str) -> list[tuple[str, str]]:
    """(kind, text) for each printed line that must show in the merged text.

    kind "line": the whole line. kind "start": the words printed before a mark,
    which the merged line must begin with. Bare marks and label-only marks give nothing."""
    out = []
    rows = text.split("\n")
    for at, line in enumerate(rows):
        found = MARK.search(line)
        if found is None:
            # A text line (a label and heading) before a mark may be joined to the running text after it.
            nxt = MARK.search(rows[at + 1]) if at + 1 < len(rows) else None
            joined = nxt is not None and not tokens(rows[at + 1][: nxt.start()])
            out.append(("start" if joined else "line", line.strip()))
            continue
        before = line[: found.start()].strip()
        if tokens(before):
            out.append(("start", before))
    return out


def squeeze(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def partial_pairs():
    """(law id, article, printed edit, merged edit) for every partial printed edit."""
    pairs = []
    for law in laws():
        merged = {(e["op"], e["article"]): e for e in merged_file(law["id"])["edits"]}
        for edit in printed_file(law["id"])["edits"]:
            if edit.get("partial"):
                pairs.append((law["id"], edit["article"], edit, merged[(edit["op"], edit["article"])]))
    return pairs


PAIRS = partial_pairs()
DECISIONS = {(entry["law"], entry["section"]): entry for entry in load_json(PRINTED / "merge.json")["decisions"]}
DECIDED = set(DECISIONS)
ALONE = {
    (entry["law"], entry["section"])
    for entry in load_json(PRINTED / "merge.json")["decisions"]
    if "alone" in entry.get("join", {}).values()
}
IDS = [f"{law}-{article}" for law, article, _, _ in PAIRS]


def test_one_merged_file_per_law():
    assert sorted(p.name for p in EDITS.iterdir()) == sorted(f"{law['id']}.json" for law in laws())


def test_no_partial_and_no_marks():
    for path in sorted(EDITS.glob("*.json")):
        data = load_json(path)
        assert set(data) <= {"law", "edits", "corrections", "source"}, f"{path.name}: unexpected keys {sorted(data)}"
        for edit in data["edits"]:
            where = f"{path.name} {edit['op']} {edit['article']}"
            assert "partial" not in edit, f"{where}: partial"
            for line in edit.get("text", "").split("\n"):
                assert MARK.search(line) is None, f"{where}: elision mark in {line[:80]!r}"


def test_merged_edits_match_printed_edits():
    """Same laws, same edits in the same order, and the full edits pass through unchanged."""
    for law in laws():
        printed = printed_file(law["id"])
        merged = merged_file(law["id"])
        assert [(e["op"], e["article"]) for e in printed["edits"]] == [(e["op"], e["article"]) for e in merged["edits"]]
        for before, after in zip(printed["edits"], merged["edits"]):
            if not before.get("partial"):
                assert before == after, f"{law['id']} {before['article']}: a full edit changed"
            else:
                assert {k: v for k, v in before.items() if k != "partial" and k != "text"} == {k: v for k, v in after.items() if k != "text"}


@pytest.mark.parametrize("pair", PAIRS, ids=IDS)
def test_printed_lines_show_in_order(pair):
    law, article, printed, merged = pair
    if printed["text"].strip() == "x x x":
        pytest.skip("the edit prints only a mark and a note")
    lines = [squeeze(line) for line in merged["text"].split("\n")]
    at = 0
    for kind, text in printed_pieces(printed["text"]):
        text = squeeze(text)
        for found in range(at, len(lines)):
            # A decision `join: "alone"` keeps the running text after a bare label or heading the law printed without a mark.
            alone = (law, article) in ALONE and lines[found].startswith(text)
            if (kind == "line" and lines[found] == text) or (kind == "start" and lines[found].startswith(text)) or alone:
                at = found + 1
                break
        else:
            pytest.fail(f"{law} Sec. {article}: printed {kind} {text[:80]!r} is not in the merged text after line {at}")


def apply_all():
    """Yield (law, running articles before the law, merged edits) while applying the merged edits in order."""
    state = load_json(replay.base_path("nirc"))["articles"]
    for law in laws():
        edits = merged_file(law["id"])["edits"]
        yield law["id"], state, edits
        state = replay.apply_edits(state, law["id"], edits)
    yield None, state, []


def running_texts() -> dict[tuple[str, str], list[str]]:
    """The text of each partially edited section just before its law, from the merged edits of the earlier laws."""
    wanted = {(law, article) for law, article, _, _ in PAIRS}
    out = {}
    for law, state, _ in apply_all():
        for article in [a for (name, a) in wanted if name == law]:
            out[(law, article)] = next(a["text"] for a in state if a["id"] == article).split("\n")
    return out


RUNNING = running_texts()


def test_merged_edits_apply_in_order():
    ids_seen = None
    for law, state, edits in apply_all():
        ids = [a["id"] for a in state]
        assert len(ids) == len(set(ids)), f"doubled section before {law}"
        if law is not None:
            keys = [(e["op"], e["article"]) for e in edits]
            assert len(keys) == len(set(keys)), f"{law}: the same edit twice"
        ids_seen = ids
    assert ids_seen


@pytest.mark.parametrize("pair", PAIRS, ids=IDS)
def test_nothing_kept_that_the_previous_text_did_not_hold(pair):
    law, article, printed, merged = pair
    running = RUNNING[(law, article)]
    printed_lines = [line for line in printed["text"].split("\n")]
    printed_tokens = [tokens(line) for line in printed_lines]
    starts = [squeeze(text) for kind, text in printed_pieces(printed["text"]) if kind == "start"]
    whole = [squeeze(text) for kind, text in printed_pieces(printed["text"]) if kind == "line"]
    running_tokens = [tokens(line) for line in running]
    last = -1
    for line in merged["text"].split("\n"):
        text = squeeze(line)
        if text in whole or any(text.startswith(start) for start in starts):
            # Printed text, or printed start plus the rest of a running line.
            rest = [t for start in starts if text.startswith(start) for t in [tokens(text[len(start) :])]]
            if rest and rest[0] and not any(contains(r, rest[0]) or contains(r, rest[0][:-1]) for r in running_tokens + printed_tokens):
                pytest.fail(f"{law} Sec. {article}: {text[:80]!r} continues with words in no running or printed line")
            continue
        words = tokens(text)
        if not words:
            continue
        # Otherwise it is a kept running line (its label and closing punctuation may differ).
        # A mark's closing punctuation can add or drop a word at the end ("; and", "; or").
        found = None
        for index in range(last + 1, len(running_tokens)):
            other = running_tokens[index]
            short, long = sorted((words, other), key=len)
            if short and long[: len(short)] == short and len(long) - len(short) <= 2:
                found = index
                break
        if found is None:
            pytest.fail(f"{law} Sec. {article}: {text[:80]!r} is neither printed text nor a running line in running order (after line {last})")
        last = found


def orphaned_sub_items(running: list[str], merged: list[str], printed: list[str] | None = None) -> list[str]:
    """Kept running sub-items that do not follow their running parent or sibling in the merged text.

    A kept sub-item is a running line (a labelled line below the top level) that the merge leaves as it was. It must come
    directly after the line before it in the previous text, or after a labelled line (its parent or a sibling, or the
    law's relettering of one). When printed text stands between it and the line before, the running parent must still
    be above it in the merged text as the same paragraph (same label, same subject): a printed paragraph that took the
    running parent's place cannot keep the running parent's sub-items."""
    run_levels = merge_nirc.levels(running)
    printed_lines = {squeeze(line) for line in printed or []}
    by_text: dict[str, list[int]] = {}
    for k, line in enumerate(running):
        by_text.setdefault(squeeze(line), []).append(k)
    problems = []
    last = -1
    for j, line in enumerate(merged):
        if squeeze(line) in printed_lines:
            continue  # printed text that the law repeats word for word is not a kept line
        found = [k for k in by_text.get(squeeze(line), []) if k > last]
        if not found:
            continue
        k = found[0]
        last = k
        depth = run_levels[k]
        if depth is None or depth == 0:
            continue
        before = squeeze(merged[j - 1]) if j else ""
        if before == squeeze(running[k - 1]):
            continue
        if j and merge_nirc.label_of(merged[j - 1]) is not None:
            continue
        parent = next((x for x in range(k - 1, -1, -1) if run_levels[x] is not None and run_levels[x] < depth), None)
        if parent is None or any(same_subject(running[parent], above) for above in merged[:j]):
            continue
        problems.append(f"{squeeze(line)[:60]!r} follows {before[:60]!r}; its parent {squeeze(running[parent])[:50]!r} is not above it")
    return problems


def same_subject(a: str, b: str) -> bool:
    """Two lines with the same label and the same subject: three equal opening words, or most of the shorter one's words."""
    first, second = merge_nirc.words(a), merge_nirc.words(b)
    if not first or not second:
        return not first and not second and merge_nirc.label_of(a) == merge_nirc.label_of(b)
    small = min(len(set(first)), len(set(second)))
    overlap = len(set(first) & set(second)) / small
    if merge_nirc.label_of(a) is None and merge_nirc.label_of(b) is None:
        # An unlabelled paragraph the law rewrote: three equal opening words, or half of the shorter one's words.
        return (len(first) >= 3 and first[:3] == second[:3]) or (small >= 3 and overlap >= 0.5)
    if merge_nirc.label_of(a) != merge_nirc.label_of(b):
        return first[:6] == second[:6]  # the law relettered it: six equal opening words
    return first[:3] == second[:3] or (small >= 2 and overlap >= 0.6)


def covered_by_key(entry: dict, running: list[str], k: int) -> bool:
    """Whether the entry names the drop of running line k with an explicit key.

    The keys that shape what is dropped are `match`, `keep`, `keep_before`, `keep_tail: false`, `remove`, `after`, `join`
    and `relabel`: the lines between the pins they set are the ones the entry drops. `drops` lists the running lines
    that the fill rule drops by itself and that the entry sets down on purpose (a reletter with no pin to set)."""
    for first, last in entry.get("drops", []):
        if first <= k <= last:
            return True
    for first, last in entry.get("remove", []):
        if first <= k <= last:
            return True
    if entry.get("keep_tail") is False:
        return True
    return any(entry.get(key) for key in ("match", "keep", "keep_before", "after", "join", "relabel"))


def unexplained_drops(running: list[str], printed: list[str], merged: list[str], entry: dict | None) -> list[str]:
    """Running lines that are not in the merged text, and are not replaced by a printed paragraph with the same label
    and subject (the line itself or the paragraph it belongs to).

    With a merge.json entry, each such line must be covered by an explicit key of the entry (see covered_by_key), and the
    entry's `why` must quote the law ('Wording: the law says ...')."""
    run_levels = merge_nirc.levels(running)
    merged_tokens = [tokens(line) for line in merged]
    out = []
    for k, line in enumerate(running):
        want = tokens(line)
        # A short line (a heading) must be a whole merged line; a longer one may sit inside a joined or reworded line.
        if want and any((have == want) if len(want) <= 6 else contains(have, want[:-2]) for have in merged_tokens):
            continue
        # The line itself, and the paragraph it belongs to: a continuation line goes with the labelled line above it,
        # a sub-item with its parent. A printed paragraph with the same label and subject as either replaces it.
        chain = [line]
        depth = run_levels[k]
        for x in range(k - 1, -1, -1):
            if run_levels[x] is not None and (depth is None or run_levels[x] < depth):
                # The paragraph counts only when it is gone itself (replaced): a paragraph that stays does not
                # explain the loss of one of its sub-items.
                above = tokens(running[x])
                if depth is None or not any(have == above if len(above) <= 6 else contains(have, above[:-2]) for have in merged_tokens):
                    chain.append(running[x])
                break
        if any(same_subject(head, p) for head in chain for p in printed if not merge_nirc.is_mark(p)):
            continue
        if entry is None:
            out.append(f"running line {k} {squeeze(line)[:60]!r}")
        elif not covered_by_key(entry, running, k):
            out.append(f"running line {k} {squeeze(line)[:60]!r} is dropped, and no key of the entry names it")
        elif "Wording: the law says" not in entry["why"]:
            out.append(f"running line {k} {squeeze(line)[:60]!r} is dropped, and the why quotes no wording of the law")
    return out


# Sections where the printed text reprints a parent paragraph in new words and a mark right after it keeps the running
# sub-items. The check cannot see the mark in the merged text, so each is listed here with its reason.
PARENT_REPLACED_ON_PURPOSE = {
    ("ra11976", "109"): "the printed chapeau loses its label (1); the mark after it keeps (A) to (BB)",
    ("ra11976", "236"): "the printed (H) heading repeats the running (I) paragraph in new words; its sub-items are repeated word for word",
    ("ra12066", "106"): "the printed (2) and (a) reprint the running ones with new numbers; marks keep (b) and (c)",
    ("ra12066", "295"): "the printed (B) reprints the running (B) in new words; the printed list of conditions keeps the running (1) to (5) by marks",
}

# The old RA 12066 Sec. 108 output, cut down to the lines that show the two faults. The tool matched the printed (8)
# 'Sales subject to zero percent...' to the running (8) 'Services rendered to:' by label alone, and left the running
# sub-items (i) and (ii) after the paragraph the law prints next, with the running (9) and its provisos after them.
OLD_RUNNING = [
    "(7) Sale of power or fuel generated through renewable sources of energy;",
    "(8) Services rendered to:",
    "(i) Registered enterprises within a separate customs territory as provided under special law; and",
    "(ii) Registered enterprises within tourism enterprise zones as declared by the TIEZA.",
    "Provided, That the Department of Finance shall establish a VAT refund center in the BIR and in the BOC.",
    "(9) Services rendered to offshore gaming licensees subject to gaming tax.",
]
OLD_PRINTED = [
    "(7) x x x; and",
    "(8) Sales subject to zero percent (0%) VAT under special laws.",
    "The DOF shall establish a VAT refund center in the BIR and in the BOC that will handle the refund.",
    "x x x.",
]
OLD_MERGED = [
    "(7) Sale of power or fuel generated through renewable sources of energy;",
    "(8) Sales subject to zero percent (0%) VAT under special laws.",
    "The DOF shall establish a VAT refund center in the BIR and in the BOC that will handle the refund.",
    "(i) Registered enterprises within a separate customs territory as provided under special law; and",
    "(ii) Registered enterprises within tourism enterprise zones as declared by the TIEZA.",
    "Provided, That the Department of Finance shall establish a VAT refund center in the BIR and in the BOC.",
    "(9) Services rendered to offshore gaming licensees subject to gaming tax.",
]
NEW_MERGED = [
    "(7) Sale of power or fuel generated through renewable sources of energy;",
    "(8) Sales subject to zero percent (0%) VAT under special laws.",
    "The DOF shall establish a VAT refund center in the BIR and in the BOC that will handle the refund.",
    "(9) Services rendered to offshore gaming licensees subject to gaming tax.",
]


def test_orphan_check_fails_on_the_old_ra12066_sec108_output():
    assert orphaned_sub_items(OLD_RUNNING, OLD_MERGED), "the old output leaves (i) and (ii) after the refund-center paragraph"
    assert orphaned_sub_items(OLD_RUNNING, NEW_MERGED) == []


def test_drop_check_fails_on_the_old_ra12066_sec108_output():
    old = unexplained_drops(OLD_RUNNING, OLD_PRINTED, OLD_MERGED, None)
    assert any("Services rendered to:" in line for line in old), old


# The RA 12066 Sec. 108 output of commit 613145b: the proviso on (B)(1) and (B)(5) and its two conditions (running
# lines 4 to 6 here) were dropped, and the entry's `why` quoted only the clause 'Rule R-a. The clause is ...', not wording
# that repeals them. The entry names the drop with keep_before false, so the key is there and the quote is missing.
COMMIT_613145B_RUNNING = [
    "(8) Services rendered to:",
    "(i) Registered enterprises within a separate customs territory as provided under special law; and",
    "(ii) Registered enterprises within tourism enterprise zones as declared by the TIEZA.",
    "Provided, That subparagraphs (B)(1) and (B)(5) hereof shall be subject to the twelve percent (12%) value-added tax.",
    "(1) The successful establishment and implementation of an enhanced VAT refund system.",
    "(2) All pending VAT refund claims as of December 31, 2017 shall be fully paid in cash by December 31, 2019.",
    "Provided, That the Department of Finance shall establish a VAT refund center in the BIR and in the BOC.",
]
COMMIT_613145B_PRINTED = [
    "(8) Sales subject to zero percent (0%) VAT under special laws.",
    "The DOF shall establish a VAT refund center in the BIR and in the BOC that will handle the refund.",
]
COMMIT_613145B_MERGED = list(COMMIT_613145B_PRINTED)
COMMIT_613145B_ENTRY = {
    "match": {"0": 0, "1": 6},
    "keep_before": {"1": False},
    "why": "Rule R-a. The clause is 'Section 108 ... is hereby further amended to read as follows'. The running proviso goes.",
}


def test_drop_check_fails_on_the_613145b_ra12066_sec108_output():
    found = unexplained_drops(COMMIT_613145B_RUNNING, COMMIT_613145B_PRINTED, COMMIT_613145B_MERGED, COMMIT_613145B_ENTRY)
    assert any("Provided, That subparagraphs" in line and "quotes no wording" in line for line in found), found
    # With the quote in the why, keep_before false names the drop and the check passes.
    quoted = {**COMMIT_613145B_ENTRY, "why": "Wording: the law says 'x'. " + COMMIT_613145B_ENTRY["why"]}
    assert unexplained_drops(COMMIT_613145B_RUNNING, COMMIT_613145B_PRINTED, COMMIT_613145B_MERGED, quoted) == []
    # Without a key that names the drop the check fails whatever the why says.
    unkeyed = {key: value for key, value in quoted.items() if key not in ("keep_before", "match")}
    assert unexplained_drops(COMMIT_613145B_RUNNING, COMMIT_613145B_PRINTED, COMMIT_613145B_MERGED, unkeyed)


@pytest.mark.parametrize("pair", PAIRS, ids=IDS)
def test_no_sub_item_is_orphaned(pair):
    law, article, printed, merged = pair
    if (law, article) in PARENT_REPLACED_ON_PURPOSE:
        pytest.skip(PARENT_REPLACED_ON_PURPOSE[(law, article)])
    found = orphaned_sub_items(RUNNING[(law, article)], merged["text"].split("\n"), printed["text"].split("\n"))
    assert found == [], f"{law} Sec. {article}: {found}"


@pytest.mark.parametrize("pair", PAIRS, ids=IDS)
def test_every_dropped_line_is_replaced_or_decided(pair):
    law, article, printed, merged = pair
    entry = DECISIONS.get((law, article))
    found = unexplained_drops(RUNNING[(law, article)], printed["text"].split("\n"), merged["text"].split("\n"), entry)
    assert found == [], f"{law} Sec. {article}: {found}"


def test_check_regenerates_every_file():
    done = subprocess.run([sys.executable, str(TOOL), "--check"], cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "ok: 32 files" in done.stdout


def test_check_fails_on_a_hand_edit(tmp_path):
    folder = tmp_path / "edits"
    shutil.copytree(EDITS, folder)
    path = folder / "ra10963.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    partial = next(e for e in printed_file("ra10963")["edits"] if e.get("partial"))
    target = next(e for e in data["edits"] if e["article"] == partial["article"])
    target["text"] += "\nA hand-made paragraph."
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    done = subprocess.run([sys.executable, str(TOOL), "--check", f"--dir={folder}"], cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 1
    assert "ra10963" in done.stdout


def test_check_fails_on_an_extra_file(tmp_path):
    folder = tmp_path / "edits"
    shutil.copytree(EDITS, folder)
    (folder / "ra99999.json").write_text("{}\n", encoding="utf-8")
    done = subprocess.run([sys.executable, str(TOOL), "--check", f"--dir={folder}"], cwd=ROOT, capture_output=True, text=True)
    assert done.returncode == 1
    assert "ra99999" in done.stdout


def test_decisions_are_well_formed():
    table = load_json(PRINTED / "merge.json")["decisions"]
    seen = set()
    partial = {(law, article) for law, article, _, _ in PAIRS}
    for entry in table:
        key = (entry["law"], entry["section"])
        assert key not in seen, f"{key}: two decisions"
        seen.add(key)
        assert key in partial, f"{key}: no partial edit"
        assert set(entry) <= DECISION_KEYS, f"{key}: unknown keys {sorted(set(entry) - DECISION_KEYS)}"
        assert isinstance(entry.get("why"), str) and len(entry["why"]) >= 40, f"{key}: no reason"
        assert isinstance(entry.get("prev_lines"), int), f"{key}: no prev_lines"


def test_second_copy_sources_moved():
    sums = {}
    for row in (NIRC / "sources" / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, _, name = row.partition("  ")
        sums[name] = digest
    for name in ("elibrary-ra9334.html", "elib-ra11256.html", "og-ra11534.pdf"):
        saved = NIRC / "sources" / name
        assert saved.is_file(), f"{name} is not in data/nirc/sources/"
        assert hashlib.sha256(saved.read_bytes()).hexdigest() == sums[name]
    for era in "abc":
        assert not (PRINTED / era / "sources").exists(), f"printed/{era}/sources is still there"
        assert not (EDITS / era).exists()
