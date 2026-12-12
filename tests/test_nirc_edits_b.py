"""NIRC edits of era b (RA 10963 to RA 11635): data/nirc/printed/b/*.json.

Checks the `edit-format` shape (plus the `partial` and `note` fields agreed for
the NIRC eras), that edits and the listed `changes` match one to one, that each
edit follows the law's quoted block on the saved page (after the listed
corrections) in order with nothing unprinted between lines and nothing left out,
that `partial` matches the marks on the page, and that the edits apply in order
to the base with the shared replay logic.
"""

import html
import re
import sys
import unicodedata

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import extract_nirc_b  # noqa: E402
import replay  # noqa: E402

LAWS = extract_nirc_b.LAWS
EDITS = DATA / "nirc" / "printed" / "b"
ARTICLE_ID = re.compile(r"^\d+(-([A-Z]|[a-z]+))*$")
MARK = "x x x"


def edits_of(law_id):
    return load_json(EDITS / f"{law_id}.json")


def listed(law_id):
    return next(law for law in replay.amendments("nirc") if law["id"] == law_id)


def page_words(stem):
    """The saved page as one line: tags removed, entities decoded, spaces collapsed."""
    text = extract_nirc_b.page_text(stem)
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", text, flags=re.S | re.I)
    # Lawphil puts a site watermark in <cite> inside some paragraphs.
    text = re.sub(r"<cite>.*?</cite>", "", text, flags=re.S | re.I)
    # Inline tags join their neighbours ("<i>Cigars.</i>—"); every other tag is a space.
    text = re.sub(r"</?(i|b|em|strong|u|span|font|a)\b[^>]*>", "", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text).replace("\xa0", " ")
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", text))


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def corrected_page(law_id):
    data = edits_of(law_id)
    page = page_words(data.get("source", law_id))
    for fix in data.get("corrections", []):
        src = squash(fix["from"])
        assert page.count(src) == 1, f"{law_id}: correction 'from' must occur once in the page: {fix['from']!r}"
        page = page.replace(src, squash(fix["to"]))
    return page


def test_every_law_has_a_file():
    names = sorted(p.stem for p in EDITS.glob("*.json"))
    assert names == sorted(LAWS)


@pytest.mark.parametrize("law_id", LAWS)
def test_edit_format(law_id):
    data = edits_of(law_id)
    assert set(data) <= {"law", "edits", "corrections", "source"}
    assert data["law"] == law_id
    assert data["edits"]
    for edit in data["edits"]:
        where = f"{law_id} {edit.get('op')} {edit.get('article')}"
        assert edit["op"] in {"replace", "insert", "repeal"}, where
        assert ARTICLE_ID.match(edit["article"]), where
        if edit["op"] == "repeal":
            assert set(edit) == {"op", "article"}, where
            continue
        allowed = {"op", "article", "heading", "text", "partial", "note"} | ({"after"} if edit["op"] == "insert" else set())
        assert set(edit) <= allowed, where
        text = edit["text"]
        assert isinstance(text, str) and text, where
        assert unicodedata.is_normalized("NFC", text) and "\r" not in text, where
        assert "" not in text.split("\n"), f"{where}: empty paragraph"
        assert edit.get("partial", True) is True, f"{where}: partial is true or absent"
        if any(MARK in line for line in text.split("\n")):
            assert edit.get("partial") is True, f"{where}: text with x x x must be partial"
        if "note" in edit:
            assert edit.get("partial") is True and text == MARK, where
        if edit["op"] == "insert":
            assert ARTICLE_ID.match(edit["after"]) and edit.get("heading"), where
            assert not edit.get("partial"), f"{where}: an inserted section is printed whole"
    for fix in data.get("corrections", []):
        assert {"article", "from", "to"} <= set(fix) <= {"article", "from", "to", "field", "source"}
        assert fix["from"] != fix["to"]


@pytest.mark.parametrize("law_id", LAWS)
def test_edits_match_changes(law_id):
    """Every listed change has one edit, and every edit is a listed change."""
    op = {"amend": "replace", "insert": "insert", "repeal": "repeal"}
    want = sorted((c["article"], op[c["action"]]) for c in listed(law_id)["changes"])
    have = sorted((e["article"], e["op"]) for e in edits_of(law_id)["edits"])
    assert have == want


# ---------------------------------------------------------------- page blocks
#
# The checks below read the saved page with their own paragraph splitter (not the
# extractor's), find the law's quoted block for each section, and compare it with
# the edit.

BLOCK_TAGS = re.compile(r"</?(p|dir|blockquote|hr|center|div|table|tr|h\d|li|ul|ol|br)\b[^>]*>", re.I)
HEAD = re.compile(r"^[\"“]?\s*(?:Sec\.|SEC\.?|Section|SECTION)\s*(\d+(?:-[A-Z])?)\s*[.:]")
ACT_HEAD = re.compile(r"^(?:Sec\.|SEC\.?|Section|SECTION)\s*(\d+)\s*\.")
STRUCT = re.compile(r"^[\"“]?\s*(?:TITLE|CHAPTER)\b")
ELIDE = re.compile(r"\bx\s?x\s?(?:x\b|-)")
MERGED = re.compile(r"^(?:\s*x x x[;:,.]?)+\s*$")
IGNORABLE = re.compile(r"^[\s\"“”\-–—.:|]*$")
SEC_PREFIX = re.compile(r"^[\s\"“”]*(?:sec\.?|section)\s*\d+(?:-[a-z])?[\s\"“”\-–—.:]*$", re.I)

# Sections the page prints under a wrong number, by (law, article): the printed number.
MISPRINTED = {("ra10963", "181"): "180"}
# The law quotes only the subsection, with no "Sec. N." line: (law, article) -> act section.
ACT_BLOCK = {("ra11635", "27"): "1"}
# Edits that are partial as printed although the page block has no mark (reason in each).
PARTIAL_WITHOUT_MARK = {
    ("ra11635", "27"): "the law prints only Subsection (B) of Sec. 27, with no marks",
}
# Edits whose text is not a copy of a page block.
NO_BLOCK = {
    ("ra11346", "288"): "note edit: the law repeals Subsections (B) and (C) with no quoted text",
    ("ra11534", "312"): "old Sec. 291 re-sectioned (nirc-replay): text from the 1997 base, not on the page",
    ("ra11534", "313"): "old Sec. 292 re-sectioned (nirc-replay): text from the 1997 base, not on the page",
}


def page_paragraphs(law_id):
    """The corrected page as paragraphs. Table rows are one paragraph, cells joined by ' | '."""
    data = edits_of(law_id)
    page = extract_nirc_b.page_text(data.get("source", law_id))
    page = re.sub(r"<(script|style)\b.*?</\1>|<cite>.*?</cite>", " ", page, flags=re.S | re.I)
    page = re.sub(r"<br\s*/?>", " ", page, flags=re.I)
    # The Lawphil layout table wraps the body: start at the enacting clause.
    page = page[page.find("enacted by the Senate") :]
    # A table row is one paragraph, cells joined by " | ".
    def row(m):
        cells = re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", m.group(0), re.S | re.I)
        return "\n" + " | ".join(BLOCK_TAGS.sub(" ", c) for c in cells) + "\n"

    page = re.sub(r"<tr\b.*?(?=<tr\b|</table)", row, page, flags=re.S | re.I)
    page = BLOCK_TAGS.sub("\n", page)
    page = re.sub(r"<[^>]+>", "", page)
    page = html.unescape(page).replace("\xa0", " ")
    page = unicodedata.normalize("NFC", page)
    paras = [re.sub(r"\s+", " ", line).strip(" |") for line in page.split("\n")]
    paras = [p for p in paras if p]
    text = "\n".join(paras)
    for fix in data.get("corrections", []):
        pattern = r"\s+".join(re.escape(w) for w in fix["from"].split())
        hits = re.findall(pattern, text)
        assert len(hits) == 1, f"{law_id}: correction 'from' must occur once in the page: {fix['from']!r}"
        text = re.sub(pattern, lambda _m, to=fix["to"]: to, text, count=1)
    return text.split("\n")


def is_structure(para):
    bare = para.strip("\"“” ")
    return bool(STRUCT.match(para)) or (bool(re.search(r"[A-Z]{2}", bare)) and not re.search(r"[a-z]", bare) and len(bare) < 150)


def block_of(law_id, edit):
    """The paragraphs of the law's quoted block for this section."""
    key = (law_id, edit["article"])
    paras = page_paragraphs(law_id)
    if key in ACT_BLOCK:
        start = next(i for i, p in enumerate(paras) if (m := ACT_HEAD.match(p)) and m.group(1) == ACT_BLOCK[key])
        end = next((i for i in range(start + 1, len(paras)) if ACT_HEAD.match(paras[i])), len(paras))
        return paras[start + 1 : end]
    number = MISPRINTED.get(key, edit["article"])
    heading = edit.get("heading", "").rstrip(".")
    starts = [i for i, p in enumerate(paras) if p[:1] in "\"“" and (m := HEAD.match(p)) and m.group(1) == number]
    assert starts, f"{law_id} Sec. {edit['article']}: no quoted block on the page"
    if heading and len(starts) > 1:
        starts = [i for i in starts if heading[:25].lower() in paras[i].lower()] or starts
    start = starts[0]
    end = len(paras)
    for i in range(start + 1, len(paras)):
        if HEAD.match(paras[i]) or is_structure(paras[i]):
            end = i
            break
    return paras[start:end]


def norm(text):
    """Quotes and dot leaders out, elision marks in one form, spaces collapsed."""
    text = re.sub(r"(?:\s*\.){3,}", " ", text)
    text = ELIDE.sub(MARK, text)
    # Marks run together in one quoted paragraph are one mark ("xxx xxx xxx").
    text = re.sub(r"(?:x x x\s+)+x x x", MARK, text)
    text = re.sub("[\"“”]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def edit_pieces(edit):
    """The printed pieces of an edit in order: the heading, then each line and table cell."""
    pieces = []
    if edit.get("heading"):
        pieces.append(edit["heading"].rstrip("."))
    for line in edit["text"].split("\n"):
        pieces.extend(c for c in re.split(r"\s*\|\s*", line) if norm(c))
    return [norm(p) for p in pieces]


def checked_edits(law_id):
    for edit in edits_of(law_id)["edits"]:
        if edit["op"] != "repeal" and (law_id, edit["article"]) not in NO_BLOCK:
            yield edit


def edit_pieces_prev(edit, n):
    return edit_pieces(edit)[n - 1] if n else ""


def gap_problem(law_id, edit, block):
    """None, or the first piece of the edit that is not in order in the block with no unprinted text between."""
    joined = " ".join(norm(p) for p in block)
    cursor = 0
    for n, piece in enumerate(edit_pieces(edit)):
        at = joined.find(piece, cursor)
        if at < 0:
            return f"not found after position {cursor}: {piece[:80]!r}"
        gap = joined[cursor:at]
        if n == 0 and SEC_PREFIX.match(gap):
            gap = ""
        if MERGED.match(gap) and edit_pieces_prev(edit, n).endswith(MARK):
            gap = ""  # a mark the law prints twice in a row is one line in the edit
        if not IGNORABLE.match(gap):
            return f"unprinted text before {piece[:60]!r}: {gap[:120]!r}"
        cursor = at + len(piece)
    tail = joined[cursor:]
    if MERGED.match(tail) and edit_pieces_prev(edit, len(edit_pieces(edit))).endswith(MARK):
        tail = ""
    if not IGNORABLE.match(tail):
        return f"printed text after the edit ends: {joined[cursor:][:120]!r}"
    return None


def squash_chars(text):
    """Only letters and digits and brackets left; a run of marks the law prints back to back is one mark."""
    return re.sub(r"(?:xxx)+", "xxx", re.sub(r"[\s\"“”\-–—.:|]", "", text))


def uncovered(law_id, edit, block):
    """Paragraphs of the block that the edit does not hold."""
    have = squash_chars(" ".join(edit_pieces(edit)))
    miss = []
    for para in block:
        text = norm(para)
        text = re.sub(r"^\s*(?:sec\.?|section)\s*\d+(?:-[A-Z])?\s*[.:]", "", text, flags=re.I)
        for cell in text.split(" | "):
            if squash_chars(cell) and squash_chars(cell) not in have:
                miss.append(cell[:80])
    return miss


@pytest.mark.parametrize("law_id", LAWS)
def test_edit_follows_page_block_in_order(law_id):
    """Each edit's lines come in order from the law's quoted block, with no unprinted text between them."""
    bad = []
    for edit in checked_edits(law_id):
        problem = gap_problem(law_id, edit, block_of(law_id, edit))
        if problem:
            bad.append(f"{edit['article']}: {problem}")
    assert not bad, "\n".join(bad)


@pytest.mark.parametrize("law_id", LAWS)
def test_edit_holds_every_block_paragraph(law_id):
    """Reverse coverage: every paragraph of the quoted block is in the edit."""
    bad = []
    for edit in checked_edits(law_id):
        miss = uncovered(law_id, edit, block_of(law_id, edit))
        if miss:
            bad.append(f"{edit['article']}: {miss[:3]}")
    assert not bad, "\n".join(bad)


@pytest.mark.parametrize("law_id", LAWS)
def test_partial_iff_block_has_marks(law_id):
    """`partial` is true when the block prints `x x x`, and only then (agreed exceptions in PARTIAL_WITHOUT_MARK)."""
    bad = []
    for edit in checked_edits(law_id):
        key = (law_id, edit["article"])
        marks = any(ELIDE.search(p) for p in block_of(law_id, edit))
        want = marks or key in PARTIAL_WITHOUT_MARK
        if bool(edit.get("partial")) != want:
            bad.append(f"{edit['article']}: partial={edit.get('partial')} but block marks={marks}")
    assert not bad, "\n".join(bad)


def test_partial_exceptions_are_still_needed():
    """An exception must stay true: the block has no mark."""
    for law_id, art in PARTIAL_WITHOUT_MARK:
        edit = next(e for e in edits_of(law_id)["edits"] if e["article"] == art)
        assert not any(ELIDE.search(p) for p in block_of(law_id, edit)), (law_id, art)


@pytest.mark.parametrize("law_id", LAWS)
def test_no_line_ends_with_unmatched_quote(law_id):
    bad = []
    for edit in (e for e in edits_of(law_id)["edits"] if "text" in e):
        for line in edit["text"].split("\n"):
            quotes = len(re.findall("[\"“”]", line))
            if line.rstrip().endswith(("\"", "”", "“")) and quotes % 2 == 1:
                bad.append(f"{edit['article']}: {line[-60:]!r}")
    assert not bad, "\n".join(bad)


@pytest.mark.parametrize("law_id", LAWS)
def test_elision_lines_hold_label_and_marks_only(law_id):
    """edit-format v2.2: an elision line is `x x x` with its label and punctuation; no line is only punctuation."""
    line_ok = re.compile(r"^(?:\(\w{1,4}\)\s)?x x x[;:,.]?(?: (?:and|or))?$")
    bad = []
    for edit in (e for e in edits_of(law_id)["edits"] if "text" in e):
        for line in edit["text"].split("\n"):
            if "x x x" in line and not line_ok.match(line):
                bad.append(f"{edit['article']}: {line[:80]!r}")
            if not re.search(r"\w", line) and "x x x" not in line:
                bad.append(f"{edit['article']}: line is only punctuation: {line!r}")
    assert not bad, "\n".join(bad)


@pytest.mark.parametrize("law_id", LAWS)
def test_corrections_with_a_source_have_a_saved_copy(law_id):
    """A correction that points at another copy names a saved file listed in SHA256SUMS with its hash."""
    import hashlib

    folder = DATA / "nirc" / "sources"
    sums = {}
    if (folder / "SHA256SUMS").is_file():
        for row in (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
            digest, name = row.split(None, 1)
            sums[name.strip()] = digest
    data = edits_of(law_id)
    stems = {fix["source"] for fix in data.get("corrections", []) if "source" in fix}
    if "source" in data and not (DATA / "nirc" / "sources" / f"{data['source']}.html").is_file():
        stems.add(data["source"])
    for stem in stems:
        files = [p for p in folder.glob(f"{stem}.*")]
        assert files, f"{law_id}: no saved copy for source {stem}"
        assert sums.get(files[0].name) == hashlib.sha256(files[0].read_bytes()).hexdigest(), files[0].name


def test_apply_in_order():
    """This era's edits apply in order to the base with replay's apply logic; laws of other eras are skipped.

    Sections that a skipped law changes before one of these laws are listed by
    `touched_by_other_eras` (they are named in the outcome).
    """
    base = replay.load(replay.base_path("nirc"))
    articles = base["articles"]
    for law in replay.law_order(replay.amendments("nirc")):
        if law["id"] not in LAWS:
            continue
        articles = replay.apply_edits(articles, law["id"], edits_of(law["id"])["edits"])
    ids = [a["id"] for a in articles]
    assert len(ids) == len(set(ids))
    assert "311" in ids


def touched_by_other_eras():
    """{section: [earlier laws of other eras]} for every section this era changes."""
    laws = replay.law_order(replay.amendments("nirc"))
    mine = {c["article"] for law in laws if law["id"] in LAWS for c in law["changes"]}
    first = min(law["effective"] for law in laws if law["id"] in LAWS)
    out = {}
    for law in laws:
        if law["id"] not in LAWS and law["effective"] < first:
            for c in law["changes"]:
                if c["article"] in mine:
                    out.setdefault(c["article"], []).append(law["id"])
    return out


if __name__ == "__main__":
    for art, laws in sorted(touched_by_other_eras().items(), key=lambda kv: extract_nirc_b.id_key(kv[0])):
        print(art, ", ".join(laws))
