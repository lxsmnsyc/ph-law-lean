"""Parse the Local Government Code (RA 7160) as it took effect into data/lgc/.

Run `uv run python tools/parse_lgc.py [--raw]` (`--raw` skips data/lgc/corrections.json). It writes:

- data/lgc/versions/1992-01-01.json: the Code on its effective date, one entry per Section.
- data/lgc/instrument.json: title, unit, base law and the module groups.

Run `python3 tools/gen_lean.py lgc` afterwards.

Sources (data/lgc/sources/, saved pages, read as text and never run): the Supreme Court E-Library
copy `sc-elibrary-ra7160.html` is the base text; Lawphil's `ra7160.html` is the second copy. The
Code was never printed in a consolidated form on the base page, so the page is the text as passed
(87 OG No. 43, 1, Oct. 28, 1991). The text is kept as printed. A word is changed only through
data/lgc/corrections.json, and only where two other copies of the sentence print the corrected word.

Layout of the E-Library page. Books, Titles, Chapters and Articles sit in `<center>` blocks. A
Section is a line `SECTION n. <i>Heading.</i> - text`. Paragraphs and list items are lines
(`<br><br>`); a list set in a `<table>` is one row per item (label cell, then the text), and a
schedule is one row per table row. Section 389 centres its heading instead of setting it in italic.

How a page becomes text:
- A paragraph or item is one line; lines of a Section are joined by `\\n`.
- A table row whose first cell is a list label (`(1)`, `(a)`, `(i)`) and which has two filled cells
  is one line, `(1) text`. Any other row (the tax and assessment schedules, the salary scales) is one
  line with its filled cells joined by ` | `. Every row of every table is kept.
- Text is NFC. Curly quotes and apostrophes stay as printed.
"""

from __future__ import annotations

import html
import json
import pathlib
import re
import sys
import unicodedata
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
LGC = ROOT / "data" / "lgc"
SOURCES = LGC / "sources"
SOURCE = SOURCES / "sc-elibrary-ra7160.html"
SECOND = SOURCES / "ra7160.html"
EFFECTIVE = "1992-01-01"
COUNT = 536

ITALIC_OPEN, ITALIC_CLOSE, CENTER = "\x01", "\x02", "\x03"
LABEL = re.compile(r"^\((?:[0-9]{1,2}|[a-z]{1,3}|[A-Z]{1,3}|[ivxl]{1,6}|[IVXL]{1,6})\)$")
SECTION = re.compile(r"^SECTION\s+(\d+)\.\s*(.*)$", re.S)
BLOCKS = ("br", "p", "blockquote", "h1", "h2", "h3", "div", "dir", "table", "ul", "ol", "li")


def read_page(path: pathlib.Path) -> str:
    """The page as text, in the encoding its meta tag declares."""
    raw = path.read_bytes()
    meta = re.search(rb"charset=([\w-]+)", raw[:3000], re.I)
    encoding = "cp1252" if meta and meta.group(1).lower() == b"windows-1252" else "utf-8"
    return raw.decode(encoding, errors="replace")


def squash(text: str) -> str:
    return " ".join(text.replace("\xa0", " ").split())


class Walker(HTMLParser):
    """Turns a page into lines. Italic text is wrapped in ITALIC_OPEN and ITALIC_CLOSE, a centred
    line starts with CENTER, a table row is one line."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = []
        self.buf: list[str] = []
        self.skip = 0
        self.center = 0
        self.row: list[str] | None = None
        self.cell: list[str] | None = None
        self.tables = 0

    def flush(self) -> None:
        text = squash("".join(self.buf))
        self.buf = []
        if text.replace(ITALIC_OPEN, "").replace(ITALIC_CLOSE, "").strip():
            self.lines.append((CENTER if self.center else "") + text)

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        elif tag in ("i", "em"):
            (self.cell if self.cell is not None else self.buf).append(ITALIC_OPEN)
        elif tag == "center":
            self.flush()
            self.center += 1
        elif tag == "tr":
            self.flush()
            self.row = []
        elif tag in ("td", "th"):
            if self.row is not None:
                self.cell = []
        elif tag in BLOCKS and self.cell is None:
            self.flush()
        elif tag == "br" and self.cell is not None:
            self.cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
        elif tag in ("i", "em"):
            (self.cell if self.cell is not None else self.buf).append(ITALIC_CLOSE)
        elif tag == "center":
            self.flush()
            self.center -= 1
        elif tag in ("td", "th"):
            if self.cell is not None and self.row is not None:
                self.row.append(squash("".join(self.cell)))
            self.cell = None
        elif tag == "tr":
            if self.row is not None:
                self.emit_row(self.row)
            self.row = None
        elif tag in BLOCKS and self.cell is None:
            self.flush()

    def emit_row(self, row: list[str]) -> None:
        cells = [c for c in row if c]
        if not cells:
            return
        if len(cells) == 2 and LABEL.match(cells[0]):
            line = f"{cells[0]} {cells[1]}"
        else:
            line = " | ".join(cells)
        self.lines.append((CENTER if self.center else "") + line)

    def handle_data(self, data):
        if self.skip:
            return
        (self.cell if self.cell is not None else self.buf).append(data)


def page_lines(path: pathlib.Path) -> list[str]:
    """The lines of the Code on the E-Library page, from the print link to the E-Library footer."""
    page = read_page(path)
    start = page.find("View printer friendly version")
    end = page.find("Supreme Court E-Library 2019")
    page = page[start if start >= 0 else 0 : end if end >= 0 else len(page)]
    # Section 389 centres its heading where every other Section sets it in italic.
    page = re.sub(r"(SECTION\s+\d+\.\s*)<center>(.*?)</center>", r"\1<i>\2</i>", page, flags=re.S)
    walker = Walker()
    walker.feed(page)
    walker.flush()
    return [unicodedata.normalize("NFC", line) for line in walker.lines]


def plain(text: str) -> str:
    return text.replace(ITALIC_OPEN, "").replace(ITALIC_CLOSE, "").replace(CENTER, "")


def split_head(rest: str) -> tuple[str, str]:
    """`<i>Heading.</i> - text` -> (heading, text). The heading keeps the full stop it prints."""
    m = re.match(rf"^\s*{ITALIC_OPEN}(.*?){ITALIC_CLOSE}\s*-\s*(.*)$", rest, re.S)
    if not m:
        # a few Sections print the heading in roman type: it ends at the first full stop and dash
        m = re.match(r"^\s*(.*?\.)\s*-\s*(.*)$", plain(rest), re.S)
        if not m:
            raise ValueError(f"no heading: {plain(rest)[:80]}")
        return " ".join(m.group(1).split()), m.group(2).strip()
    return " ".join(plain(m.group(1)).split()), plain(m.group(2)).strip()


# Two structure lines are not centred on the page and would end up in the text of the Section before
# them: "CHAPTER 7. - Disposition of Proceeds" (after Sec. 270) and "Article Two. - Barangay Budgets"
# (after Sec. 328). No Section body has a line like these.
UNCENTRED = re.compile(r"^(?:CHAPTER \d+\s*\.?\s*-\s*[A-Z][^.]{3,90}|Article (?:One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten)\s*\.?\s*-\s*[A-Z][^.]{3,90})$")


def base_sections() -> tuple[list[dict], list[dict]]:
    """The Code's sections as {id, heading, text} in page order, and its structure lines
    (`{"text", "index"}`: the centred lines and the count of sections before them)."""
    lines = page_lines(SOURCE)
    sections: list[dict] = []
    structure: list[dict] = []
    current = None
    for line in lines:
        centred = line.startswith(CENTER)
        text = plain(line)
        m = SECTION.match(text)
        if m and not centred and int(m.group(1)) == len(sections) + 1:
            tail = line.lstrip(CENTER)
            tail = re.sub(r"^SECTION\s+\d+\.", "", tail, count=1)
            head, body = split_head(tail)
            current = {"id": m.group(1), "heading": head, "lines": [body] if body else []}
            sections.append(current)
            continue
        if len(sections) == COUNT and re.match(r"^Approved\b", text):
            break
        if centred or UNCENTRED.match(text):
            structure.append({"text": text, "index": len(sections)})
            current = None
            continue
        if current is not None:
            current["lines"].append(text)
    if len(sections) != COUNT:
        raise ValueError(f"found {len(sections)} sections, expected {COUNT}")
    out = [{"id": s["id"], "heading": s["heading"], "text": "\n".join(l.strip() for l in s["lines"] if l.strip())} for s in sections]
    return out, structure


CHANROBLES = SOURCES / "chanrobles-ra7160-full.html"


def lawphil_sections() -> dict[str, str]:
    """Lawphil's copy as {id: text}: heading and body in one string, lines joined by a newline. The
    text of a Section ends where the page's next centred line (a Book, Title, Chapter or Article)
    starts."""
    page = read_page(SECOND)
    page = re.sub(r"(?s)<(script|style).*?</\1>", " ", page)
    page = re.sub(r"(?s)<cite>.*?</cite>", "", page)
    pieces = re.split(r"<b>Section (\d+)\.", page)
    out: dict[str, str] = {}
    for n in range(1, len(pieces), 2):
        body = re.split(r'<p align="center">\s*<b>', pieces[n + 1])[0]
        walker = Walker()
        walker.feed("<p>" + body)
        walker.flush()
        text = "\n".join(plain(line) for line in walker.lines)
        out.setdefault(pieces[n], unicodedata.normalize("NFC", text))
    return out


def chanrobles_sections() -> dict[str, str]:
    """ChanRobles' copy as {id: text} in one flat string per Section (the page is not split into
    lines). It carries site marks (`chanrobles virtual law library` and the like) between lines and
    runs the text of the next Chapter or Article on after a Section's last line; the readers of this
    copy compare words only."""
    page = read_page(CHANROBLES)
    page = re.sub(r"(?s)<(script|style).*?</\1>", " ", page)
    page = re.sub(r"<span[^>]*>cralaw:red</span>", "", page)
    text = squash(re.sub(r"<[^>]+>", " ", page))
    text = squash(re.sub(r"chanrobles\s*virtual\s*law\s*library", " ", text, flags=re.I))
    text = unicodedata.normalize("NFC", html.unescape(text))
    text = squash(text.replace("cralaw:red", " "))
    # a Section starts at `SEC. n` or `Sec. n` (the full stop after the number is sometimes missing);
    # only the next number in order counts, so `Section 17 hereof` inside a sentence is not a start
    pieces: dict[str, str] = {}
    here, expected = None, 1
    last = 0
    for m in re.finditer(r"\b(?:SEC\.|SECTION|Sec\.)\s+(\d+)\b\.?", text):
        if int(m.group(1)) != expected:
            continue
        if here is not None:
            pieces[here] = text[last : m.start()].strip()
        here, last, expected = m.group(1), m.end(), expected + 1
    pieces[here] = text[last:].strip()
    out = pieces
    return out


def apply_corrections(sections: list[dict]) -> list[dict]:
    """Apply data/lgc/corrections.json. Each fix replaces one phrase, `from`, that occurs once in
    the field (`text` or `heading`) of the Section it names. The phrases are found in the page's
    text, then replaced together, so one fix never changes where another one matches."""
    path = LGC / "corrections.json"
    if not path.exists():
        return sections
    by_id = {s["id"]: s for s in sections}
    found: dict[tuple[str, str], list[tuple[int, int, str]]] = {}
    for fix in json.loads(path.read_text(encoding="utf-8"))["corrections"]:
        field = fix.get("field", "text")
        value = by_id[fix["article"]][field]
        if value.count(fix["from"]) != 1:
            raise ValueError(f"Sec. {fix['article']}: {fix['from']!r} found {value.count(fix['from'])} times")
        start = value.index(fix["from"])
        found.setdefault((fix["article"], field), []).append((start, start + len(fix["from"]), fix["to"]))
    for (article, field), spans in found.items():
        spans.sort()
        for before, after in zip(spans, spans[1:]):
            if before[1] > after[0]:
                raise ValueError(f"Sec. {article}: two corrections overlap")
        value = by_id[article][field]
        for start, end, to in reversed(spans):
            value = value[:start] + to + value[end:]
        by_id[article][field] = value
    return sections


BOOK = re.compile(r"^BOOK ([IVX]+)$")
TITLE = re.compile(r"^Title (One|Two|Three|Four|Five|Six|Seven|Eight|Nine)$")
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4}
NUMBER = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5, "Six": 6, "Seven": 7, "Eight": 8, "Nine": 9}

# Module groups: (Book, first Title, last Title) -> header comment. A group runs from the first Section
# of its first Title to the last Section of its last Title. Small Titles share a module.
GROUPS = [
    (1, 1, 1, "Book I, Title One: Basic Principles"),
    (1, 2, 2, "Book I, Title Two: Elective Officials"),
    (1, 3, 3, "Book I, Title Three: Human Resources and Development"),
    (1, 4, 9, "Book I, Titles Four to Nine: School Boards, Health Boards, Development Councils, Peace and Order Council, Special Economic Zones and Other Provisions"),
    (2, 1, 1, "Book II, Title One: Local Government Taxation"),
    (2, 2, 2, "Book II, Title Two: Real Property Taxation"),
    (2, 3, 4, "Book II, Titles Three and Four: Shares in National Taxes and Credit Financing"),
    (2, 5, 5, "Book II, Title Five: Local Fiscal Administration"),
    (2, 6, 6, "Book II, Title Six: Property and Supply Management"),
    (3, 1, 1, "Book III, Title One: The Barangay"),
    (3, 2, 3, "Book III, Titles Two and Three: The Municipality and the City"),
    (3, 4, 5, "Book III, Titles Four and Five: The Province and Appointive Local Officials"),
    (3, 6, 6, "Book III, Title Six: Leagues of Local Government Units and Elective Officials"),
    (4, 1, 4, "Book IV: Miscellaneous and Final Provisions"),
]


def outline(structure: list[dict]) -> dict[tuple[int, int], int]:
    """(book, title) -> the number of Sections before the Title: its first Section is one more."""
    out: dict[tuple[int, int], int] = {}
    book = 0
    for item in structure:
        m = BOOK.match(item["text"])
        if m:
            book = ROMAN[m.group(1)]
            out.setdefault((book, 1), item["index"])  # a Book opens its first Title
        t = TITLE.match(item["text"])
        if t:
            out[(book, NUMBER[t.group(1)])] = item["index"]
    return out


def groups(structure: list[dict]) -> list[dict]:
    starts = outline(structure)
    keys = sorted(starts)
    out = []
    for book, first, last, title in GROUPS:
        a = starts[(book, first)] + 1
        later = [k for k in keys if k > (book, last)]
        b = starts[later[0]] if later else COUNT
        module = f"Book{book:02d}/Title{first:02d}" + (f"{last:02d}" if last != first else "")
        if (book, first, last) == (4, 1, 4):
            module = "Book04"
        out.append({"module": module, "from": str(a), "to": str(b), "title": title})
    return out


def build(raw: bool = False) -> tuple[list[dict], list[dict]]:
    sections, structure = base_sections()
    if not raw:
        sections = apply_corrections(sections)
    for s in sections:
        for field in ("heading", "text"):
            s[field] = unicodedata.normalize("NFC", s[field])
    return sections, structure


def write(sections: list[dict], structure: list[dict]) -> None:
    version = LGC / "versions" / f"{EFFECTIVE}.json"
    version.parent.mkdir(parents=True, exist_ok=True)
    version.write_text(json.dumps({"date": EFFECTIVE, "articles": sections}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    config = {
        "id": "lgc",
        "title": "Local Government Code of 1991",
        "unit": "Section",
        "base": {"law": "ra7160", "effective": EFFECTIVE, "source": "sources/sc-elibrary-ra7160.html"},
        "groups": groups(structure),
    }
    lines = [json.dumps({k: v for k, v in config.items() if k != "groups"}, ensure_ascii=False)[:-1] + ',\n  "groups": [']
    lines.append(",\n".join("    " + json.dumps(g, ensure_ascii=False) for g in config["groups"]))
    lines.append("  ] }\n")
    (LGC / "instrument.json").write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str]) -> None:
    sections, structure = build("--raw" in argv)
    if "--raw" in argv:
        print(len(sections), "sections (raw, nothing written)")
        return
    write(sections, structure)
    print(f"wrote {len(sections)} sections, {len(groups(structure))} groups")


if __name__ == "__main__":
    main(sys.argv[1:])
