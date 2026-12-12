"""Fill the partial NIRC amendments into full section text.

Reads, for the instrument `nirc`:

- data/nirc/versions/<base>.json: the base text.
- data/nirc/amendments.json: the amending laws, applied in `replay.law_order`.
- data/nirc/printed/<era>/<law>.json: each law's sections as printed, with
  `partial` edits that hold `x x x` lines (contracts `edit-format` v2.2,
  `instrument-layout` v3).
- data/nirc/printed/merge.json: one decision per law and section that the
  automatic rule does not settle.

Writes data/nirc/edits/<law>.json, full text only, in `edit-format`. It keeps
the running text of every section, so each partial edit is filled from the
text in force just before its law.

The fill rule, for a partial edit with marks. A line holds a mark when it holds
`x x x`. The result is the printed lines in order, each mark line replaced by
the running lines it stands for:

- A printed line without a mark (a text line) replaces the running line it
  matches. It matches by label and subject (opening words, or most of the
  words), or by six opening words alone when the law relettered. A label that
  matches with another subject is not a match: the tool stops and a `match`
  entry in merge.json must say whether the printed paragraph replaces the
  running one. A replaced paragraph takes its sub-items with it, unless a mark
  keeps them. A text line with no match is new text.
- A mark line that holds a label (`(A) x x x.`, `(1) In General. - x x x`)
  keeps the running paragraph with that label (or heading): its first line,
  its continuation lines and its sub-paragraphs.
- A text line that holds only the start of a running line (`(1) Employer. -`)
  and is followed by a bare `x x x` is that running line: the printed start
  stays and the rest of the running paragraph follows it.
- Any other bare `x x x` keeps the running lines between the paragraphs on
  either side. Running lines between two printed paragraphs that no mark and no
  text line keeps are dropped: the law prints the section without them.
- The tail rule: with no closing mark, the running paragraphs after the last
  printed one stay. They go only where the law's wording shows it, and the
  decision then says `keep_tail: false` and quotes that wording in `why`.
- The punctuation printed after a mark (`x x x;`, `x x x; and`) replaces the
  ending of the last line the mark keeps.

A partial edit without any mark: the printed lines replace their matches and
the rest of the running text stays.

Where this does not settle a section, the tool stops with the law and section.
The answer goes into merge.json (see DECISION KEYS).

DECISION KEYS, per entry {"law", "section", "why", "prev_lines": N, ...}:

- "match": {"<printed line>": <running line or null>} fixes which running line
  a printed line matches (indexes from 0).
- "keep": {"<printed line>": [[first, last], ...]} fixes the running lines a
  mark keeps (inclusive).
- "join": {"<printed line>": true or false or "alone"}: whether a text line is
  the start of the running line that the next mark keeps. "alone" is for a
  bare label or heading that the law printed with no mark: the running text
  after it stays.
- "after": {"<printed line>": "<running words>"}: the printed start stands for the
  running line up to and including these words (the law rewrote the start).
- "only_pinned": true: a printed line matches only what "match" names.
- "keep_before": {"<printed line>": false | true | [[first, last], ...]} says what
  happens to running lines that lie before a printed line with no mark to keep
  them: drop them (false), keep them all (true), or keep the listed ones.
- "keep_tail": false: the law prints no closing mark and its wording drops the
  unprinted end of the running text. The default is that it stays.
- "drops": [[first, last], ...]: running lines that the fill rule drops by itself
  (a reletter with no pin to set). The tool checks nothing; the tests require
  every unexplained drop to be named by a key and quoted in `why`.
- "insert": {"<printed line>": <running line>}: the law adds the printed paragraph.
  It goes in as printed before that running line, which stays (a duplicate label
  stays as printed).
- "continue": {"<printed line>": true or N}: keep the running continuation lines
  after a text line (all of them, or N), in place of replacing them.
- "block": {"<printed line>": false}: a heading line before a lone paragraph is
  a path to it, not a new block (partial edit without marks).
- "place": {"<printed line>": <running line>}: where new text goes (no marks).
- "remove": [[first, last], ...] and "relabel": {"<running line>": "(K)"} apply to
  an edit that prints only `x x x` and a note that repeals paragraphs.
- "prev_lines" is the number of running lines. The tool stops when it differs.

Run:
    uv run python tools/merge_nirc.py            write data/nirc/edits/
    uv run python tools/merge_nirc.py --check    fail on any difference
    uv run python tools/merge_nirc.py --report   list how each partial edit was filled
    uv run python tools/merge_nirc.py --survey   as --report, but go on after a section the rule does not settle
    uv run python tools/merge_nirc.py --show=ra10963:86   print one section's printed, running and merged lines
    uv run python tools/merge_nirc.py --check --dir=PATH  check another folder of merged files
"""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import replay  # noqa: E402

NIRC = ROOT / "data" / "nirc"
PRINTED = NIRC / "printed"
EDITS = NIRC / "edits"
DECISIONS = PRINTED / "merge.json"

MARK = re.compile(r"x\s?x\s?x")
LABEL = re.compile(r"^\(([A-Za-z]{1,3}|\d{1,3})\)\s*")
TAIL = re.compile(r"(?:\s*[;:,.])?(?:\s+(?:and/or|and|or))?\s*$")
DASHES = "-–—"


SHOW: set[tuple[str, str]] = set()
DEBUG: list[bool] = []  # not empty while a section named by --show is filled


class MergeError(ValueError):
    pass


# ---------------------------------------------------------------- lines


def norm(word: str) -> str:
    """A word for comparing: lower case, letters and digits only, a plural s dropped."""
    out = re.sub(r"[^0-9a-z]", "", word.lower())
    return out[:-1] if len(out) > 3 and out.endswith("s") and not out.endswith("ss") else out


def label_of(line: str) -> str | None:
    found = LABEL.match(line)
    return found.group(0).strip() if found else None


def words(line: str) -> list[str]:
    """The line without its label, as normalized words; pure punctuation is dropped."""
    body = LABEL.sub("", line, count=1)
    return [w for w in (norm(t) for t in body.split()) if w]


def kind_of(label: str, previous: str | None) -> str:
    """The numbering style of a label: A upper letters, n digits, a lower letters, r roman."""
    inner = label.strip("()")
    if inner.isdigit():
        return "n"
    if inner.isupper():
        return "A"
    romans = {"i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii"}
    if inner in romans:
        if previous is not None and len(inner) == 1 and len(previous.strip("()")) == 1:
            if ord(inner) == ord(previous.strip("()")) + 1:
                return "a"
        if inner in ("i", "v", "x") and previous is not None and previous.strip("()") in ("h", "u", "w"):
            return "a"
        return "r"
    return "a"


def levels(lines: list[str]) -> list[int | None]:
    """The depth of each labelled line (None for lines without a label)."""
    out: list[int | None] = []
    stack: list[str] = []
    last: dict[str, str] = {}
    for line in lines:
        label = label_of(line)
        if label is None:
            out.append(None)
            continue
        kind = kind_of(label, None)
        if kind in ("a", "r"):
            kind = kind_of(label, last.get("a"))
        if kind in stack:
            del stack[stack.index(kind) + 1 :]
        else:
            stack.append(kind)
        last[kind] = label
        out.append(len(stack) - 1)
    return out


def block_end(lines: list[str], lvl: list[int | None], r: int) -> int:
    """One past the last line of the paragraph that starts at line r."""
    depth = lvl[r]
    i = r + 1
    while i < len(lines):
        if lvl[i] is not None and depth is not None and lvl[i] <= depth:
            break
        if depth is None and lvl[i] is not None:
            break
        i += 1
    return i


def is_mark(line: str) -> bool:
    return MARK.search(line) is not None


def strip_mark(line: str) -> tuple[str, str]:
    """(text before the mark, text after it) for a mark line."""
    found = MARK.search(line)
    return line[: found.start()].rstrip(), line[found.end() :].strip()


def consume(prefix: str, run: str) -> str | None:
    """The rest of `run` after the words of `prefix`, or None when `run` does not start with them."""
    want = words(prefix)
    if not want:
        return None
    body = LABEL.sub("", run, count=1)
    spans = [(m.group(0), m.end()) for m in re.finditer(r"\S+", body)]
    seen = 0
    end = 0
    for token, stop in spans:
        n = norm(token)
        if not n:
            end = stop
            continue
        if seen >= len(want):
            break
        if n != want[seen]:
            return None
        seen += 1
        end = stop
    if seen < len(want):
        return None
    rest = body[end:].strip()
    if prefix.rstrip()[-1:] in DASHES + ".":
        rest = rest.lstrip(DASHES + ". ").strip() if rest[:1] in DASHES + "." else rest
    return rest


def with_tail(line: str, tail: str) -> str:
    """`line` with the closing punctuation the law prints after a mark."""
    if not tail:
        return line
    found = TAIL.search(line)
    if found is None or found.start() == len(line):
        # The kept line has no such ending: add the printed one.
        return line.rstrip() + tail
    return line[: found.start()] + tail


# ---------------------------------------------------------------- matching


def rank(label: str) -> int:
    """Position of a label in its own series: (A) 1, (B) 2, (AA) 27, (1) 1, (a) 1."""
    inner = label.strip("()")
    if inner.isdigit():
        return int(inner)
    if kind_of(label, None) == "r":
        return {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8, "ix": 9, "x": 10, "xi": 11, "xii": 12}[inner]
    base = ord(inner[0].lower()) - 96
    return base + 26 * (len(inner) - 1) if len(set(inner.lower())) == 1 else base


def score(head: str, running: str, text_line: bool) -> int:
    """How well a printed line (its part before any mark) matches a running line; 0 is no match."""
    want = words(head)
    have = words(running)
    label, run_label = label_of(head), label_of(running)
    same_label = label is not None and label == run_label
    if want:
        first = want[:4]
        if have[: len(first)] == first:
            if same_label:
                return 20 + len(first)
            # Another label: only a longer run of equal words says the law relettered.
            longer = want[:6]
            if len(want) >= 2 and have[: len(longer)] == longer:
                return 14 + len(longer)
        if same_label:
            # The same label and the same subject: three equal opening words, or most of the shorter line's words.
            common = len(set(want) & set(have))
            small = min(len(set(want)), len(set(have)))
            if len(want) >= 3 and have[:3] == want[:3]:
                return 18
            if small >= 2 and common / small >= 0.6:
                return 12
        if text_line and len(want) >= 5:
            common = len(set(want) & set(have))
            ratio = common / max(len(set(want)), len(set(have)), 1)
            if ratio >= 0.6:
                return int(10 * ratio) + (2 if same_label else 0)
        return 2 if same_label else 0
    return 4 if same_label else 0


def match_lines(printed: list[str], running: list[str], pin: dict[int, int | None], marks: bool = True, only_pinned: bool = False) -> tuple[dict[int, int | None], dict[int, str]]:
    """Running line matched by each printed line that is not a bare mark: the order-keeping match of best score."""
    lvl = levels(running)
    n, size = len(printed), len(running)
    heads = {}
    for i, line in enumerate(printed):
        head = strip_mark(line)[0] if is_mark(line) else line
        if is_mark(line) and not label_of(head) and not words(head):
            continue
        heads[i] = head
    order = sorted(heads)
    cache: dict[tuple[int, int], int] = {}

    def best(k: int, pos: int) -> tuple[int, tuple]:
        """Best score for the printed lines order[k:] when running lines before `pos` are used."""
        key = (k, pos)
        if key in cache:
            return cache[key]
        if k == len(order):
            return 0, ()
        i = order[k]
        skip_score, skip_path = best(k + 1, pos)
        top = (skip_score, ((i, None),) + skip_path)
        if i in pin:
            options = [pin[i]] if pin[i] is not None else []
        else:
            options = [] if only_pinned else range(pos, size)
        for r in options:
            if r is None or r < pos or r >= size:
                continue
            s = score(heads[i], running[r], not is_mark(printed[i]))
            if s <= 0 and i not in pin:
                continue
            if not marks and s <= 4 and i not in pin:
                continue  # With no mark to anchor it, a label alone is too little.
            if is_mark(printed[i]):
                s += 8  # A mark line stands for running text, so it should match.
            if marks and (i == 0 or not is_mark(printed[i - 1])):
                # No mark before this line: running lines skipped here are dropped, which a law seldom does.
                s -= 3 * min(r - pos, 4)
            nxt_score, nxt_path = best(k + 1, r + 1)
            total = s + nxt_score
            if total > top[0] or (i in pin and pin[i] is not None and top[1][0][1] is None):
                # A pinned match always beats leaving the line unmatched.
                top = (total, ((i, r),) + nxt_path)
        cache[key] = top
        return top

    sys.setrecursionlimit(10000)
    _, path = best(0, 0)
    out: dict[int, int | None] = dict(path)
    how: dict[int, str] = {}
    for i, r in out.items():
        if r is None:
            continue
        s = score(heads[i], running[r], not is_mark(printed[i]))
        how[i] = "decision" if i in pin else "label and words" if s >= 20 else "words" if s >= 14 else "similar text" if s > 4 else "label"
    return out, how


# ---------------------------------------------------------------- the fill


def fill(printed: list[str], running: list[str], decision: dict | None) -> tuple[list[str], list[str]]:
    """The full text lines, and notes. A note that starts with "!" means the rule did not settle the section."""
    decision = decision or {}
    lvl = levels(running)
    notes: list[str] = []
    pin = {int(k): v for k, v in decision.get("match", {}).items()}
    keep_pin = {int(k): v for k, v in decision.get("keep", {}).items()}
    join_pin = {int(k): v for k, v in decision.get("join", {}).items()}
    continue_pin = {int(k): v for k, v in decision.get("continue", {}).items()}
    after_pin = {int(k): v for k, v in decision.get("after", {}).items()}
    if not any(is_mark(line) for line in printed):
        return overlay(printed, running, pin, decision, notes), notes
    if all(is_mark(line) and not strip_mark(line)[0] and not label_of(line) for line in printed) and (decision.get("remove") or decision.get("relabel")):
        # The edit prints only a mark and a note that repeals or relabels paragraphs: apply what the decision names.
        gone: set[int] = set()
        for a, b in decision.get("remove", []):
            gone.update(range(a, b + 1))
        relabel = {int(k): v for k, v in decision.get("relabel", {}).items()}
        kept_lines = []
        for k, text in enumerate(running):
            if k in gone:
                continue
            if k in relabel:
                text = relabel[k] + " " + LABEL.sub("", text, count=1)
            kept_lines.append(text)
        notes.append(f"repeal by note: removes running lines {sorted(gone)[:1]}-{sorted(gone)[-1:]}; relabels {sorted(relabel)} (decision)")
        return kept_lines, notes
    # `insert`: the law adds a paragraph. The printed line goes in as printed, before the named running line, which stays
    # (a duplicate label stays as printed). It is an anchor for the mark before it but takes no running line.
    insert_pin = {int(k): v for k, v in decision.get("insert", {}).items()}
    match, how = match_lines(printed, running, {**pin, **{i: None for i in insert_pin}}, only_pinned=bool(decision.get("only_pinned")))
    for i, r in insert_pin.items():
        match[i] = r
    if DEBUG:
        print("match", {i: match[i] for i in sorted(match)})
    for i, kind in how.items():
        if kind == "label" and not is_mark(printed[i]) and words(printed[i]):
            # A label alone does not say the law means the same paragraph: the subject must match too.
            # Only a `match` pin in merge.json settles it (a pin shows as "decision", not "label").
            notes.append(f"?printed line {i} matches running line {match[i]} by label alone, with another subject")
    out: list[str] = []
    pos = 0
    n = len(printed)

    def next_anchor(i: int) -> int:
        """First running line of the next matched printed line after i, or the end."""
        for j in range(i + 1, n):
            if match.get(j) is not None:
                return match[j]
        return len(running)

    keep_before = {int(k): v for k, v in decision.get("keep_before", {}).items()}

    def gap(i: int, r: int) -> list[str]:
        """Running lines between the position and printed line i's match, no mark keeps them: the lines to keep (usually none)."""
        if r <= pos:
            return []
        lost = list(range(pos, r))
        first, last_line = lost[0], lost[-1]
        if i in keep_before:
            if isinstance(keep_before[i], list):
                picked = [k for a, b in keep_before[i] for k in range(a, b + 1)]
                if not set(picked) <= set(lost):
                    raise MergeError(f"keep_before {i}: lines {picked} are not all among the lost lines {first}-{last_line}")
                notes.append(f"keeps running lines {picked[0]}-{picked[-1]} and drops the other lines of {first}-{last_line} before printed line {i} (decision)")
                return [running[k] for k in picked]
            if keep_before[i]:
                notes.append(f"keeps running lines {first}-{last_line} before printed line {i}, which no mark covers (decision)")
                return [running[k] for k in lost]
            notes.append(f"drops running lines {first}-{last_line} before printed line {i} (decision)")
            return []
        labelled = [k for k in lost if label_of(running[k])]
        if labelled:
            depth = min(lvl[k] for k in labelled if lvl[k] is not None)
            top = [label_of(running[k]) for k in labelled if lvl[k] == depth]
            anchors = [j for j in range(n) if match.get(j) is not None]
            near_idx = [j for j in anchors if j <= i][-2:] + [j for j in anchors if j > i][:2]
            near = {label_of(printed[j]) for j in near_idx if label_of(printed[j])}
            if not all(label in near for label in top):
                notes.append(f"!running lines {first}-{last_line} lie before printed line {i} and no mark keeps them, and no printed label replaces their labels")
                return []
        notes.append(f"drops running lines {first}-{last_line} before printed line {i}")
        return []

    def labels_skip(i: int) -> bool:
        """Whether the next labelled anchor after printed line i has a label that skips one of the printed labels before it."""
        for j in range(i + 1, n):
            if match.get(j) is not None:
                label = label_of(printed[j])
                if not label:
                    return False
                kind = kind_of(label, None)
                for k in range(j - 1, -1, -1):
                    before = label_of(printed[k])
                    if before and kind_of(before, None) == kind:
                        return rank(label) > rank(before) + 1
                return False
        return False

    def extent(r: int, i: int) -> int:
        """End of the running paragraph kept by printed line i: its block, cut where the next printed anchor falls inside it."""
        end = block_end(running, lvl, r)
        if is_mark(printed[i]) and i + 1 < n and is_mark(printed[i + 1]) and not label_of(printed[i + 1]) and not words(strip_mark(printed[i + 1])[0]):
            # A bare mark follows: it keeps the sub-paragraphs, this mark keeps the paragraph itself.
            return r + 1
        for j in range(i + 1, n):
            if match.get(j) is not None:
                if r < match[j] < end:
                    end = match[j]
                elif is_mark(printed[i]) and match[j] >= end:
                    # The law prints labels that skip ((1) x x x, then (7)): the mark stands for the paragraphs between.
                    mine, theirs = label_of(printed[i]), label_of(printed[j])
                    if mine and theirs and kind_of(mine, None) == kind_of(theirs, None) and rank(theirs) > rank(mine) + 1:
                        end = match[j]
                break
        return end

    def new_text_between(i: int, stop: int) -> bool:
        for j in range(i + 1, n):
            if match.get(j) is not None and match[j] == stop:
                return False
            if j in match and match[j] is None and not is_mark(printed[j]):
                return True
        return False

    i = 0
    while i < n:
        line = printed[i]
        if is_mark(line) and i in keep_pin:
            before, tail = strip_mark(line)
            kept: list[str] = []
            for a, b in keep_pin[i]:
                kept.extend(running[a : b + 1])
            if kept and words(before):
                kept[0] = join_line(before, kept[0], after_pin.get(i))
            elif kept and before:
                kept[0] = before + " " + LABEL.sub("", kept[0], count=1)
            kept = kept or ([before] if before else [])
            if kept:
                kept[-1] = with_tail(kept[-1], tail)
            out.extend(kept)
            if keep_pin[i]:
                pos = max(pos, keep_pin[i][-1][1] + 1)
            i += 1
            continue
        r = match.get(i)
        if i in insert_pin and not is_mark(line):
            if r < pos:
                notes.append(f"!insert {i}: running line {r} is before position {pos}")
            else:
                out.extend(gap(i, r))
            out.append(line)
            notes.append(f"inserts printed line {i} before running line {r}, which stays (decision)")
            i += 1
            continue
        if not is_mark(line):
            nxt = printed[i + 1] if i + 1 < n else None
            rest = consume(line, running[r]) if r is not None else None
            starts = (
                nxt is not None
                and is_mark(nxt)
                and not label_of(nxt)
                and not words(strip_mark(nxt)[0])
                and rest not in (None, "")
                and how.get(i) != "label"
            )
            if join_pin.get(i) == "alone" and r is not None:
                # The law prints a bare label with no mark after it; the running text of that paragraph stays.
                if r < pos:
                    notes.append(f"!printed line {i} matches running line {r}, before position {pos}")
                else:
                    out.extend(gap(i, r))
                end = extent(r, i)
                if words(line):
                    first = line + (" " + rest if rest else "")
                else:
                    first = line + " " + LABEL.sub("", running[r], count=1).strip()
                out.extend([first] + running[r + 1 : end])
                pos = max(pos, end)
                i += 1
                continue
            if i in join_pin:
                starts = bool(join_pin[i]) and r is not None and nxt is not None
            if r is not None:
                if r < pos:
                    notes.append(f"!printed line {i} matches running line {r}, before position {pos}")
                else:
                    out.extend(gap(i, r))
            if starts:
                end = extent(r, i)
                first = line + (" " + rest if rest else "")
                kept = [first] + running[r + 1 : end]
                if labels_skip(i + 1):
                    # The law prints the labels with a hole (here (a), then (L)): the mark also stands for what lies between.
                    stop = next_anchor(i + 1)
                    if stop > end:
                        kept.extend(running[end:stop])
                        end = stop
                kept[-1] = with_tail(kept[-1], strip_mark(nxt)[1])
                out.extend(kept)
                pos = max(pos, end)
                i += 2
                continue
            out.append(line)
            if r is not None:
                pos = max(pos, r + 1)
                # The running paragraph's own continuation lines go with it, unless a mark follows.
                if not (nxt is not None and is_mark(nxt)):
                    limit = next_anchor(i)
                    # `continue`: true keeps all of them, a number keeps that many; the others are replaced.
                    want = continue_pin.get(i)
                    left = len(running) if want is True else (want or 0)
                    while pos < limit < len(running) + (1 if want else 0) and label_of(running[pos]) is None:
                        if left > 0:
                            out.append(running[pos])
                            left -= 1
                        pos += 1
                    # A replaced paragraph takes its sub-items with it, unless the printed text keeps them with a mark
                    # or prints sub-items of its own (those are anchors, so `limit` stops the loop before them).
                    if want is None and lvl[r] is not None and (i + 1 >= n or not is_mark(printed[i + 1])):
                        cut = pos
                        while cut < min(limit, len(running)) and lvl[cut] is not None and lvl[cut] > lvl[r]:
                            cut += 1
                        if cut > pos:
                            notes.append(f"replaced running line {r} takes its sub-items {pos}-{cut - 1} with it")
                            pos = cut
            i += 1
            continue
        before, tail = strip_mark(line)
        if r is not None and (before or label_of(line)):
            end = extent(r, i)
            if r < pos:
                notes.append(f"!printed line {i} matches running line {r}, before position {pos}")
            else:
                out.extend(gap(i, r))
            kept = list(running[r:end])
            if words(before):
                kept[0] = join_line(before, kept[0], after_pin.get(i))
            elif before and label_of(before) != label_of(kept[0]) and i not in pin:
                # A pinned mark keeps the running label: the printed label is the law's own slip (RA 12023 Sec. 109 prints '(C) x x x.' for (CC)).
                kept[0] = before + " " + LABEL.sub("", kept[0], count=1)
            kept[-1] = with_tail(kept[-1], tail)
            out.extend(kept)
            pos = max(pos, end)
            i += 1
            continue
        if before or label_of(line):
            notes.append(f"!mark line {i} {line!r} matches no running paragraph")
            i += 1
            continue
        stop = next_anchor(i)
        if stop < pos:
            notes.append(f"!bare mark {i}: next anchor {stop} is before position {pos}")
            stop = pos
        kept = list(running[pos:stop])
        if new_text_between(i, stop) and kept:
            # New text follows the mark: it sits where its label falls among the running labels.
            new = next(j for j in range(i + 1, n) if j in match and match[j] is None and not is_mark(printed[j]))
            label = label_of(printed[new])
            cut = len(kept)
            if label:
                kind_new = kind_of(label, None)
                inner = label.strip("()")
                if inner in ("i", "v", "x") and any(label_of(k) == f"({chr(ord(inner) - 1)})" for k in kept):
                    kind_new = "a"  # (i) after (h) is a letter, not a roman numeral
                depth_new = next(
                    (lvl[x] for x in range(min(stop, len(running)) - 1, -1, -1) if label_of(running[x]) and kind_of(label_of(running[x]), None) == kind_new),
                    None,
                )
                for c, line in enumerate(kept):
                    here = label_of(line)
                    if not here:
                        continue
                    if kind_of(here, None) == kind_new and rank(here) >= rank(label):
                        cut = c
                        break
                    if depth_new is not None and lvl[pos + c] is not None and lvl[pos + c] < depth_new:
                        cut = c
                        break
            else:
                notes.append(f"!bare mark {i} keeps running lines {pos}-{stop - 1} but unlabelled new text follows it")
            kept = kept[:cut]
            stop = pos + cut
        if not kept:
            notes.append(f"bare mark {i} keeps no running line")
            if tail and out:
                # The mark repeats the end of the paragraph just kept.
                out[-1] = with_tail(out[-1], tail)
        else:
            kept[-1] = with_tail(kept[-1], tail)
        out.extend(kept)
        pos = max(pos, stop)
        i += 1
    if pos < len(running):
        # The law prints the section without a closing mark: does the unprinted end stay?
        # The tail rule: with no closing mark the running paragraphs after the last printed one stay. They go only
        # where the law's wording shows it, and the decision says so with `keep_tail: false` and a `why` that quotes it.
        if decision.get("keep_tail") is False:
            notes.append(f"drops running lines {pos}-{len(running) - 1} after the last printed line (decision)")
        else:
            out.extend(running[pos:])
            notes.append(f"keeps running lines {pos}-{len(running) - 1} after the last printed line")
    return out, notes


def join_line(before: str, run: str, after: str | None = None) -> str:
    """The printed start of a line, then the rest of the running line.

    `after` (a decision) names the running words the printed start stands for,
    when the law rewrites the start of the line and the words do not match."""
    if after is not None:
        at = run.find(after)
        if at < 0:
            raise MergeError(f"decision 'after' {after!r} is not in running line {run[:60]!r}")
        rest = run[at + len(after) :].strip()
        return before + (" " + rest if rest else "")
    rest = consume(before, run)
    if rest is None:
        raise MergeError(f"printed start {before!r} does not start running line {run[:60]!r}")
    return before + (" " + rest if rest else "")


def overlay(printed: list[str], running: list[str], pin: dict[int, int | None], decision: dict, notes: list[str]) -> list[str]:
    """A partial edit without marks: each printed paragraph replaces the running paragraph it matches, the rest stays.

    A printed paragraph is its first line and the labelled lines below it that the law prints with it. When it prints
    sub-paragraphs, the whole running paragraph (with its sub-paragraphs) goes. When it prints only one line, the
    running line and its continuation lines go.
    """
    lvl = levels(running)
    plevel = levels(printed)
    top = min([d for d in plevel if d is not None], default=0)
    groups: list[list[int]] = []
    for i, depth in enumerate(plevel):
        if depth is None and groups and plevel[groups[-1][0]] is not None:
            groups[-1].append(i)  # a continuation line of the paragraph above
        elif depth is None or depth <= top:
            groups.append([i])
        else:
            groups[-1].append(i)
    block_pin = {int(k): v for k, v in decision.get("block", {}).items()}
    split: list[list[int]] = []
    for group in groups:
        if block_pin.get(group[0]) is False:
            first_of_split = len(split)
            for i in group:
                if plevel[i] is None and len(split) > first_of_split:
                    split[-1].append(i)  # a continuation line stays with the line above it
                else:
                    split.append([i])
        else:
            split.append(group)
    groups = split
    heads = [g[0] for g in groups]
    match_h, how = match_lines([printed[h] for h in heads], running, {heads.index(k): v for k, v in pin.items() if k in heads}, marks=False)
    place = {int(k): v for k, v in decision.get("place", {}).items()}
    span: dict[int, tuple[int, int]] = {}
    after: dict[int, list[str]] = {}
    last = -1
    for gi, group in enumerate(groups):
        r = match_h.get(gi)
        if r is not None:
            end = block_end(running, lvl, r) if len(group) > 1 else r + 1
            if len(group) > 1 and group[0] not in block_pin:
                have = {label_of(running[k]) for k in range(r + 1, end) if label_of(running[k])}
                printed_labels = {label_of(printed[k]) for k in group[1:] if label_of(printed[k])}
                if not have <= printed_labels:
                    notes.append(f"!printed paragraph at line {group[0]} would replace running lines {r}-{end - 1}, which hold labels it does not print: {sorted(have - printed_labels)[:4]}")
            if len(group) == 1:
                while end < len(running) and label_of(running[end]) is None:
                    end += 1
            span[r] = (end, gi)
            last = end - 1
            if how.get(gi) in ("label", "similar text"):
                notes.append(f"printed line {group[0]} matches running line {r} by {how[gi]}")
        else:
            where = place.get(group[0], last)
            if group[0] not in place and last == -1:
                notes.append(f"!printed line {group[0]} matches no running line and has no earlier match to follow")
            after.setdefault(where, []).extend(printed[i] for i in group)
            last = where
    removed: set[int] = set()
    for a, b in decision.get("remove", []):
        removed.update(range(a, b + 1))
    relabel = {int(k): v for k, v in decision.get("relabel", {}).items()}
    out: list[str] = list(after.get(-1, []))
    r = 0
    while r < len(running):
        if r in span:
            end, gi = span[r]
            out.extend(printed[i] for i in groups[gi])
            for k in range(r, end):
                out.extend(after.get(k, []))
            r = end
            continue
        if r not in removed:
            line = running[r]
            if r in relabel:
                line = relabel[r] + " " + LABEL.sub("", line, count=1)
            out.append(line)
        out.extend(after.get(r, []))
        r += 1
    return out


# ---------------------------------------------------------------- the run


def load_json(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def decisions() -> dict[tuple[str, str], dict]:
    if not DECISIONS.is_file():
        return {}
    out = {}
    for entry in load_json(DECISIONS)["decisions"]:
        key = (entry["law"], entry["section"])
        if key in out:
            raise MergeError(f"merge.json: two entries for {key}")
        if not entry.get("why"):
            raise MergeError(f"merge.json {key}: no why")
        out[key] = entry
    return out


def printed_file(law: str) -> pathlib.Path:
    found = sorted(p for p in PRINTED.rglob(f"{law}.json"))
    if len(found) != 1:
        raise MergeError(f"{law}: {len(found)} printed files")
    return found[0]


def merge_all(report: list[str] | None = None, strict: bool = True) -> dict[str, dict]:
    """Every merged edit file, by law id, in the order the laws apply."""
    base = load_json(replay.base_path("nirc"))
    state = base["articles"]
    laws = replay.law_order(replay.amendments("nirc"))
    table = decisions()
    used: set[tuple[str, str]] = set()
    out: dict[str, dict] = {}
    for law in laws:
        data = load_json(printed_file(law["id"]))
        edits = []
        for edit in data["edits"]:
            new = {k: v for k, v in edit.items() if k not in ("partial",)}
            if edit.get("partial"):
                key = (law["id"], edit["article"])
                running_art = next((a for a in state if a["id"] == edit["article"]), None)
                if running_art is None or running_art["text"] is None:
                    raise MergeError(f"{key}: partial edit but no running text")
                running = running_art["text"].split("\n")
                decision = table.get(key)
                if decision is not None:
                    used.add(key)
                    if decision.get("prev_lines") != len(running):
                        message = f"{key}: merge.json says {decision.get('prev_lines')} running lines, the text has {len(running)}"
                        if strict:
                            raise MergeError(message)
                        print("PREV-LINES " + message, file=sys.stderr)
                if decision is None and edit.get("note") and all(line.strip() == "x x x" for line in edit["text"].split("\n")) and strict:
                    raise MergeError(f"{law['id']} Sec. {edit['article']}: the edit prints only 'x x x' and a note ({edit['note'][:60]}...); add an entry to data/nirc/printed/merge.json that removes or relabels the paragraphs")
                DEBUG[:] = [True] if key in SHOW else []
                try:
                    lines, notes = fill(edit["text"].split("\n"), running, decision)
                except MergeError as err:
                    if strict:
                        raise MergeError(f"{law['id']} Sec. {edit['article']}: {err}") from None
                    lines, notes = edit["text"].split("\n"), [f"ERROR {err}"]
                if any(note.startswith("?") for note in notes):
                    # A label-only match with another subject stops the tool even when merge.json has an entry
                    # for the section: the entry must pin the line with `match` (a pin, even to the same line).
                    if strict:
                        raise MergeError(f"{law['id']} Sec. {edit['article']}: {'; '.join(n for n in notes if n.startswith('?'))}; pin it in merge.json `match`")
                    notes.insert(0, "NEEDS DECISION")
                if decision is None and notes_need_decision(edit["text"].split("\n"), running, lines, notes):
                    if strict:
                        raise MergeError(f"{law['id']} Sec. {edit['article']}: not settled by the rule ({'; '.join(notes) or 'label order broken'}); add an entry to data/nirc/printed/merge.json")
                    notes.insert(0, "NEEDS DECISION")
                new["text"] = "\n".join(lines)
                if key in SHOW:
                    print(f"=== {key} printed")
                    for n, line in enumerate(edit["text"].split("\n")):
                        print(f"{n:3d} {line[:150]}")
                    print("=== running")
                    for n, line in enumerate(running):
                        print(f"{n:3d} {line[:150]}")
                    print("=== merged")
                    for n, line in enumerate(lines):
                        print(f"{n:3d} {line[:150]}")
                    print("=== notes", notes)
                if report is not None:
                    report.append(f"{law['id']} {edit['article']}: {len(running)} running, {len(lines)} merged" + (" [decision]" if decision else "") + ("; " + "; ".join(notes) if notes else ""))
            edits.append(new)
        state = replay.apply_edits(state, law["id"], edits)
        merged = {"law": data["law"], "edits": edits}
        for k in data:
            if k not in merged:
                merged[k] = data[k]
        out[law["id"]] = merged
    unused = set(table) - used
    if unused:
        raise MergeError(f"merge.json entries for sections that need no fill: {sorted(unused)}")
    return out


def notes_need_decision(printed: list[str], running: list[str], lines: list[str], notes: list[str]) -> bool:
    if any(note.startswith("!") or note.startswith("ERROR") for note in notes):
        return True
    if order_breaks(lines) > order_breaks(running) + order_breaks(printed):
        notes.append("!label order broken")
        return True
    return False


def order_breaks(lines: list[str]) -> int:
    """How many labels do not follow the one before at their depth: (A), (B)..., (1), (2)..., (a), (b)..."""
    lvl = levels(lines)
    last: dict[int, str] = {}
    count = 0
    for line, depth in zip(lines, lvl):
        if depth is None:
            continue
        label = label_of(line)
        for deeper in [d for d in last if d > depth]:
            del last[deeper]
        prev = last.get(depth)
        if prev is not None and not follows(prev, label):
            count += 1
        last[depth] = label
    return count


def follows(prev: str, label: str) -> bool:
    a, b = prev.strip("()"), label.strip("()")
    if a.isdigit() and b.isdigit():
        return int(b) == int(a) + 1
    if a.isdigit() != b.isdigit():
        return False
    # letters: A..Z, AA..ZZ (doubled), a..z, roman
    if len(a) == len(b) and a[0] == a[-1] and b[0] == b[-1]:
        return ord(b[0]) == ord(a[0]) + 1 or (a == "z" and b == "aa")
    if len(a) == 1 and len(b) == 1:
        return ord(b) == ord(a) + 1
    return a.lower() in ("i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi") and b.lower() in ("ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii")


def dumps(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main(argv: list[str]) -> int:
    for arg in argv:
        if arg.startswith("--show="):
            law, _, sec = arg[7:].partition(":")
            SHOW.add((law, sec))
    global EDITS
    for arg in argv:
        if arg.startswith("--dir="):
            EDITS = pathlib.Path(arg[6:])  # for the tests: check another folder of merged files
    argv = [a for a in argv if not a.startswith(("--show=", "--dir="))]
    flags = set(argv)
    if flags - {"--check", "--report", "--survey"}:
        sys.exit(__doc__)
    if SHOW:
        flags.add("--survey")
    report: list[str] = []
    merged = merge_all(report, strict="--survey" not in flags)
    if "--report" in flags or "--survey" in flags:
        if not SHOW:
            print("\n".join(report))
        return 0
    wrong = []
    for law, data in merged.items():
        path = EDITS / f"{law}.json"
        text = dumps(data)
        if "--check" in flags:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                wrong.append(law)
        else:
            EDITS.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    if "--check" in flags:
        extra = sorted(p.stem for p in EDITS.glob("*.json") if p.stem not in merged) if EDITS.is_dir() else []
        if wrong or extra:
            print(f"differ: {wrong}; not generated: {extra}")
            return 1
        print(f"ok: {len(merged)} files")
        return 0
    print(f"wrote {len(merged)} files, {sum(len(d['edits']) for d in merged.values())} edits")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except MergeError as err:
        sys.exit(f"merge_nirc: {err}")
