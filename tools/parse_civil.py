"""Parse data/civil/sources/ra386.html into data/civil/versions/<effective>.json.

Also writes the `groups` of data/civil/instrument.json from the Books, Titles and
Chapters of the page. Run `uv run python tools/parse_civil.py` (add `--raw` to skip
data/civil/corrections.json).

The page is RA 386 as approved on 1949-06-18. The Code's articles are printed as
`<b>Article N.</b> text`, but a few are run on inside the previous paragraph as
`ARTICLE N. text` or sit in a plain `<p>ARTICLE N. ...`. The parser therefore reads
the paragraphs in order and looks for the next expected article number.

Each article ends with the Code Commission's source note, such as `(1a)`, `(n)` or
`(Rule 13a)`, that tells which article of the Spanish Civil Code of 1889 it comes
from. It is not enacted text, so it is cut from the text and kept in `NOTES` form
only in the page. The Code prints no heading for an article, so `heading` is "".
"""

import html
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data/civil/sources/ra386.html"
CORRECTIONS = ROOT / "data/civil/corrections.json"
INSTRUMENT = ROOT / "data/civil/instrument.json"
VERSIONS = ROOT / "data/civil/versions"

LAST_ARTICLE = 2270
LIMIT = 70000  # a module holds at most this many characters of text (nirc's largest has 69,399)

BR = "\x01"
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}
SMALL_WORDS = {"of", "on", "in", "and", "or", "the", "to", "for", "a", "an", "by", "with", "at", "from"}
# The note at the end of an article: (n), (1a), (10a. Act 2710), (Rule 13a), (437),
# (Sec. 2a, Act No. 2710). The page sometimes prints a period after it: "(474)."
NOTE_RE = re.compile(
    r"\s*\(\s*(?:n|Rule\s*\d+a?|Sec\.\s*\d+a?(?:[.,;]\s*[^()]*)?"
    r"|\d[\dA-Za-z\-]*(?:\s*(?:and|,|;)\s*\d[\dA-Za-z\-]*)*(?:[.,;]\s*[^()]*)?)\s*\)\s*\.?\s*$",
    re.I,
)
# Titles the page misprints.
TITLE_FIXES = {"Citizenship and Domecile": "Citizenship and Domicile", "Easements of Servitudes": "Easements or Servitudes"}
# Headings the page prints in a plain (not centered) paragraph.
PLAIN_HEADING_RE = re.compile(r"^(?:SUBSECTION \d+\b|SECTION \d+\b|CHAPTER \d+\b|TITLE [IVXL]+\b|BOOK [IVX]+\b)")
PLAIN_HEADINGS = {"Provisions Common to the Three Preceding Chapters"}
OTHER_TOPS = {"Transitional Provisions": ("Transitional", "Transitional Provisions; Repealing Clause")}
STRUCT_RE = re.compile(
    r"^(PRELIMINARY TITLE|BOOK\s+[IVX]+|TITLE\s+[IVXL]+|CHAPTER\s+\d+|SECTION\s+\d+|SUBSECTION\s+\d+)\b", re.I
)


def clean(fragment: str) -> str:
    """Strip tags and entities, collapse whitespace, normalize to NFC. `<br>` becomes BR."""
    text = re.sub(r"<CITE>.*?</CITE>", "", fragment, flags=re.S | re.I)
    text = re.sub(r'<a [^>]*class="?nt"?[^>]*>.*?</a>', "", text, flags=re.S | re.I)  # footnote marks
    text = re.sub(r"<br\s*/?>", BR, text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return unicodedata.normalize("NFC", text)


def blocks(page: str):
    """Yield (kind, text) for each paragraph of the Code: "center" for a centered bold
    heading, "p" for any other paragraph."""
    body = page[page.index("<b>REPUBLIC") :]
    body = body[: body.index("Approved: June 18, 1949")]
    bare = False  # the last paragraph was a heading with no name, such as "SECTION 9"
    pattern = r"<p(?=[\s>])([^>]*)>(.*?)(?=<p(?=[\s>])|</p>|</dir>|<dir>|<hr|</blockquote|$)"
    for m in re.finditer(pattern, body, re.S | re.I):
        attrs, inner = m.group(1), m.group(2)
        text = clean(inner)
        if not text:
            continue
        centered = "center" in attrs.lower()
        plain = PLAIN_HEADING_RE.match(text) or text in PLAIN_HEADINGS
        if not centered and not text.startswith(("Article", "ARTICLE")):
            if plain or (bare and not text.endswith((".", ":", ";"))):
                centered = True
        bare = bool(centered and re.fullmatch(r"(?:SUB)?SECTION \d+", text))
        yield ("center" if centered else "p"), text


def roman(text: str) -> int:
    total = 0
    for i, ch in enumerate(text):
        value = ROMAN[ch]
        if i + 1 < len(text) and ROMAN[text[i + 1]] > value:
            total -= value
        else:
            total += value
    return total


def title_case(text: str) -> str:
    text = NOTE_RE.sub("", text)
    text = re.sub(r"\s*\((?:n|\d+a?)\)\s*", " ", text, flags=re.I).strip()
    words = text.lower().split()
    out = []
    for i, word in enumerate(words):
        out.append(word if i and word in SMALL_WORDS else word[:1].upper() + word[1:])
    return TITLE_FIXES.get(" ".join(out), " ".join(out))


def parse(raw: bytes) -> tuple[list[dict], list[dict]]:
    """Return (articles, structure). Structure items are
    {"kind": "prelim"|"book"|"title"|"chapter"|"section", "num": int, "name": str, "index": position
    of the next article}."""
    page = raw.decode("cp1252", errors="replace")
    articles: list[dict] = []
    structure: list[dict] = []
    current = None
    expected = 1
    last_title = 0

    def start(number: int, text: str) -> None:
        nonlocal current, expected
        current = {"id": str(number), "heading": "", "text": text}
        articles.append(current)
        expected = number + 1

    for kind, text in blocks(page):
        if kind == "center":
            m = STRUCT_RE.match(text.replace(BR, " "))
            if m:
                label = m.group(1).upper()
                rest = text[m.end() :].lstrip(BR + " ").split(BR)[0].strip()
                if label.startswith("PRELIMINARY"):
                    item = ("prelim", 0, "Preliminary Title")
                else:
                    word, _, num = label.partition(" ")
                    number = roman(num) if word in ("BOOK", "TITLE") else int(num)
                    item = (word.lower(), number, title_case(rest))
                if item[0] == "title" and last_title and item[1] <= last_title:
                    item = ("title", last_title + 1, item[2])  # the page prints Title XIX of Book IV as "XII"
                last_title = item[1] if item[0] == "title" else (0 if item[0] == "book" else last_title)
                structure.append({"kind": item[0], "num": item[1], "name": item[2], "index": len(articles)})
            elif structure and structure[-1]["kind"] in ("title", "book", "chapter", "section", "subsection") and not structure[-1]["name"]:
                structure[-1]["name"] = title_case(text)  # the page nests a <p> inside the heading
            else:
                structure.append({"kind": "other", "num": 0, "name": title_case(text.replace(BR, " ")), "index": len(articles)})
            continue
        # A paragraph: it may start an article, hold one run on in the middle, or continue one.
        pieces = []
        marker = re.compile(rf"(?:^|(?<=\s))ARTICLE {expected}\.\s*", re.I)
        m = marker.match(text) or re.search(rf"(?<=\s)ARTICLE {expected}\.\s*", text)
        if m:
            before, after = text[: m.start()].strip(), text[m.end() :]
            if before and current is not None:
                current["text"] += "\n" + before
            start(expected, after)
            # Another article may follow inside the same paragraph.
            while True:
                nxt = re.search(rf"(?<=\s)ARTICLE {expected}\.\s*", current["text"])
                if not nxt:
                    break
                tail = current["text"][nxt.end() :]
                current["text"] = current["text"][: nxt.start()].strip()
                start(expected, tail)
            continue
        if current is None:
            continue
        current["text"] = current["text"] + "\n" + text if current["text"] else text
    for article in articles:
        article["text"] = finish(article["text"])
    return articles, structure


def finish(text: str) -> str:
    """Cut the source note from the end of each paragraph and from the article."""
    lines = []
    for line in text.split("\n"):
        cut = NOTE_RE.sub("", line).strip()
        # "character (Sec. 1a, art. 3613)." puts the sentence's period after the note.
        if cut != line.strip() and line.rstrip().endswith(")."):
            if not cut.endswith((".", ":", ";", ",")):
                cut += "."
        line = cut
        if line:
            lines.append(line)
    return "\n".join(lines)


def span(articles: list[dict], start: int, stop: int) -> tuple[str, str, int]:
    chunk = articles[start:stop]
    return chunk[0]["id"], chunk[-1]["id"], sum(len(a["text"]) for a in chunk)


def groups(articles: list[dict], structure: list[dict]) -> list[dict]:
    """One module per Book, split by Title when the Book is over LIMIT characters, and by
    Chapter when a Title still is. The Preliminary Title is one module. The Final and
    Transitional provisions (Arts. 2252 to 2270) keep their own module."""
    total = len(articles)
    out: list[dict] = []

    def children(items: list[dict], kind: str, lo: int, hi: int) -> list[dict]:
        return [s for s in items if s["kind"] == kind and lo <= s["index"] < hi]

    def emit(module: str, lo: int, hi: int, title: str) -> None:
        first, last, _ = span(articles, lo, hi)
        out.append({"module": module, "from": first, "to": last, "title": title})

    def size(lo: int, hi: int) -> int:
        return span(articles, lo, hi)[2]

    tops = [s for s in structure if s["kind"] in ("prelim", "book", "other") and s["index"] < total]
    tops = [s for s in tops if s["kind"] != "other" or s["name"] in OTHER_TOPS]
    for n, top in enumerate(tops):
        lo = top["index"]
        hi = tops[n + 1]["index"] if n + 1 < len(tops) else total
        if hi <= lo:
            continue
        if top["kind"] == "prelim":
            emit("Preliminary", lo, hi, "Preliminary Title")
            continue
        if top["kind"] == "other":
            module, title = OTHER_TOPS[top["name"]]
            emit(module, lo, hi, title)
            continue
        book = f"Book{top['num']}"
        name = f"Book {to_roman(top['num'])}: {top['name']}"
        if size(lo, hi) <= LIMIT:
            emit(book, lo, hi, name)
            continue
        titles = children(structure, "title", lo, hi)
        for k, title in enumerate(titles):
            t_lo = lo if k == 0 else title["index"]
            t_hi = titles[k + 1]["index"] if k + 1 < len(titles) else hi
            lead = "Preliminary Provision; " if k == 0 and title["index"] > lo else ""
            t_name = f"{name}, {lead}Title {to_roman(title['num'])}: {title['name']}"
            t_mod = f"{book}/Title{title['num']:02d}"
            if size(t_lo, t_hi) <= LIMIT:
                emit(t_mod, t_lo, t_hi, t_name)
                continue
            chapters = children(structure, "chapter", t_lo, t_hi)
            for j, chapter in enumerate(chapters):
                c_lo = t_lo if j == 0 else chapter["index"]
                c_hi = chapters[j + 1]["index"] if j + 1 < len(chapters) else t_hi
                emit(
                    f"{t_mod}/Chapter{chapter['num']:02d}",
                    c_lo,
                    c_hi,
                    f"{t_name}, Chapter {chapter['num']}: {chapter['name']}",
                )
    return out


def to_roman(n: int) -> str:
    out = ""
    for value, sym in ((50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= value:
            out += sym
            n -= value
    return out


def apply_corrections(articles: list[dict], corrections: list[dict]) -> None:
    for fix in corrections:
        hits = [a for a in articles if a["id"] == fix["article"]]
        if len(hits) != 1:
            raise ValueError(f"unknown article {fix['article']}")
        art = hits[0]
        field = fix.get("field", "text")
        if art[field].count(fix["from"]) != 1:
            raise ValueError(f"correction not unique: {fix}")
        art[field] = art[field].replace(fix["from"], fix["to"])


def main() -> None:
    articles, structure = parse(SOURCE.read_bytes())
    if "--raw" not in sys.argv and CORRECTIONS.exists():
        data = json.loads(CORRECTIONS.read_text(encoding="utf-8"))
        apply_corrections(articles, data["corrections"])
    config = json.loads(INSTRUMENT.read_text(encoding="utf-8"))
    out = {"date": config["base"]["effective"], "articles": articles}
    VERSIONS.mkdir(parents=True, exist_ok=True)
    (VERSIONS / f"{out['date']}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    config["groups"] = groups(articles, structure)
    lines = [
        '{ "id": %s, "title": %s, "unit": %s,'
        % tuple(json.dumps(config[k], ensure_ascii=False) for k in ("id", "title", "unit")),
        '  "base": %s,' % json.dumps(config["base"], ensure_ascii=False),
        '  "groups": [',
    ]
    lines.append(",\n".join(f"    {json.dumps(g, ensure_ascii=False)}" for g in config["groups"]))
    lines.append("  ] }")
    INSTRUMENT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(articles)} articles, {len(config['groups'])} groups")


if __name__ == "__main__":
    main()
