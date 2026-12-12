"""Parse data/nirc/sources/ra8424.html into data/nirc/versions/1998-01-01.json.

Also writes the `groups` of data/nirc/instrument.json from the Titles and
Chapters of the page. Run `uv run python tools/parse_nirc.py` (add `--raw` to
skip data/nirc/corrections.json).

The page holds RA 8424 itself (its Sections 1 to 8) and then the Code (Titles I
to XIV, Sections 1 to 292). Only the Code is parsed.
"""

import html
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data/nirc/sources/ra8424.html"
CORRECTIONS = ROOT / "data/nirc/corrections.json"
INSTRUMENT = ROOT / "data/nirc/instrument.json"
OUT = ROOT / "data/nirc/versions/1998-01-01.json"

CODE_START = '<A NAME="t1">'
SECTION_RE = re.compile(r"<b>Section\s*(\d*)\.?\s*</b>\s*(.*)", re.S)
TITLE_RE = re.compile(r"TITLE\s+([IVXL]+)\s*(?:<br\s*/?>)?\s*(.*)", re.S | re.I)
CHAPTER_RE = re.compile(r"CHAPTER\s+([IVXL1]+)\s*-\s*(.*)", re.S | re.I)
SPLIT_TITLE_SECTIONS = 50 # a Title with more Sections than this is split by Chapter

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}
SMALL_WORDS = {"of", "on", "in", "and", "or", "the", "to", "for", "a", "an", "etc."}


def clean(fragment: str) -> str:
    """Strip tags and entities, collapse whitespace, normalize to NFC."""
    # <CITE>1avvphil.net</CITE> is a site watermark inside a few paragraphs.
    text = re.sub(r"<CITE>.*?</CITE>", "", fragment, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return unicodedata.normalize("NFC", text)


def leaders(line: str) -> str:
    """Turn a dot-leader run (five or more dots) into a table cell break.

    "Over two years ..... 5%" becomes "Over two years | 5%". A run at the end of
    the line only fills the line and is dropped.
    """
    line = re.sub(r"\s*\.{5,}\s*$", "", line)
    return re.sub(r"\s*\.{5,}\s*", " | ", line)


def table_rows(table_html: str) -> list[list[str]]:
    """Return each <tr> of a table as a list of cleaned cell strings."""
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)(?=<tr|</table)", table_html, re.S | re.I):
        # Cells end in a run of leader dots (byte 0x85) that only fills the line.
        cells = [
            re.sub(r"\s*…+$", "", clean(c))
            for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S | re.I)
        ]
        if any(cells):
            rows.append(cells)
    return rows


def split_blocks(body: str):
    """Yield (kind, inner) for each <p> element or <table> of the page body.

    A table yields ("table", rows). A paragraph yields ("p", inner html).
    """
    for piece in re.split(r"(<table.*?</table>)", body, flags=re.S | re.I):
        if piece.lower().startswith("<table"):
            yield "table", table_rows(piece)
            continue
        parts = re.split(r"<p(?=[\s>])[^>]*>", piece, flags=re.I)
        for inner in parts[1:]:
            inner = re.split(r"</p>|<dir>|</dir>|<hr|</blockquote>", inner, flags=re.I)[0]
            yield "p", inner


def roman(text: str) -> int:
    if text == "1":
        return 1
    total = 0
    for i, ch in enumerate(text):
        value = ROMAN[ch]
        if i + 1 < len(text) and ROMAN[text[i + 1]] > value:
            total -= value
        else:
            total += value
    return total


def title_case(text: str) -> str:
    words = re.sub(r"-\s+", "-", text).lower().split()  # "VALUE- ADDED" is a page typo
    out = []
    for i, word in enumerate(words):
        out.append(word if i and word in SMALL_WORDS else word[:1].upper() + word[1:])
    return " ".join(out)


def split_heading(rest: str) -> tuple[str, str]:
    """Split the html after the section number into (heading, text)."""
    m = re.match(r"\s*<i>(.*?)</i>\s*-?\s*(.*)", rest, re.S)
    if m:
        return clean(m.group(1)), clean(m.group(2))
    plain = clean(rest)
    m = re.match(r"(.*?\.)\s*-\s*(.*)$", plain, re.S)
    if not m:
        raise ValueError(f"no heading split in {plain[:60]!r}")
    return m.group(1), m.group(2).strip()


def parse(raw: bytes) -> tuple[list[dict], list[dict]]:
    """Return (sections, structure). Structure items are
    {"kind": "title"|"chapter", "roman", "name", "first": id of the next section}."""
    page = raw.decode("cp1252", errors="replace")
    body = page[page.index(CODE_START) :]
    sections: list[dict] = []
    structure: list[dict] = []
    current = None
    for kind, inner in split_blocks(body):
        if kind == "p":
            stripped = inner.strip()
            tm = TITLE_RE.match(clean(stripped)) if stripped.startswith("<b>TITLE") else None
            cm = CHAPTER_RE.match(clean(stripped)) if stripped.startswith("<b>CHAPTER") else None
            if tm or cm:
                m = tm or cm
                structure.append(
                    {
                        "kind": "title" if tm else "chapter",
                        "roman": m.group(1),
                        "name": clean(m.group(2)),
                        "index": len(sections),
                    }
                )
                current = None
                continue
            m = SECTION_RE.match(stripped)
            if m:
                number = m.group(1)
                rest = m.group(2)
                if not number:
                    # "<b>Section </b>132. Heading. - ..." has the number outside the bold.
                    nm = re.match(r"(\d+)\.\s*(.*)", rest, re.S)
                    number, rest = nm.group(1), nm.group(2)
                heading, text = split_heading(rest)
                current = {"id": number, "heading": heading, "text": text}
                sections.append(current)
                continue
            para = leaders(clean(inner))
        else:
            para = "\n".join(" | ".join(row).strip() for row in inner)
        if current is None or not para:
            continue
        current["text"] = current["text"] + "\n" + para if current["text"] else para
    return sections, structure


LAST_1997_GROUP = 290  # groups from here on follow the amended Code, not the 1997 text


def groups(sections: list[dict], structure: list[dict]) -> list[dict]:
    """One group per Title, or per Chapter when the Title has many Sections."""
    titles = [s for s in structure if s["kind"] == "title"]
    out = []
    for n, title in enumerate(titles):
        end = titles[n + 1]["index"] if n + 1 < len(titles) else len(sections)
        chapters = [
            s for s in structure if s["kind"] == "chapter" and title["index"] <= s["index"] < end
        ]
        t_num = roman(title["roman"])
        t_name = f"Title {title['roman']}: {title_case(title['name'])}"
        if end - title["index"] <= SPLIT_TITLE_SECTIONS or not chapters:
            out.append(
                {
                    "module": f"Title{t_num:02d}",
                    "from": sections[title["index"]]["id"],
                    "to": sections[end - 1]["id"],
                    "title": t_name,
                }
            )
            continue
        for k, chapter in enumerate(chapters):
            stop = chapters[k + 1]["index"] if k + 1 < len(chapters) else end
            start = chapter["index"]
            if k == 0:
                start = title["index"]  # sections before Chapter I, if any
            c_num = roman(chapter["roman"])
            out.append(
                {
                    "module": f"Title{t_num:02d}/Chapter{c_num:02d}",
                    "from": sections[start]["id"],
                    "to": sections[stop - 1]["id"],
                    "title": f"{t_name}, Chapter {chapter['roman']}: {title_case(chapter['name'])}",
                }
            )
    return out


def apply_corrections(sections: list[dict], corrections: list[dict]) -> None:
    for fix in corrections:
        hits = [s for s in sections if s["id"] == fix["article"]]
        if len(hits) != 1:
            raise ValueError(f"unknown section {fix['article']}")
        sec = hits[0]
        field = fix.get("field", "text")
        if sec[field].count(fix["from"]) != 1:
            raise ValueError(f"correction not unique: {fix}")
        sec[field] = sec[field].replace(fix["from"], fix["to"])


def main() -> None:
    sections, structure = parse(SOURCE.read_bytes())
    if "--raw" not in sys.argv and CORRECTIONS.exists():
        data = json.loads(CORRECTIONS.read_text(encoding="utf-8"))
        apply_corrections(sections, data["corrections"])
    out = {"date": "1998-01-01", "articles": sections}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    config = json.loads(INSTRUMENT.read_text(encoding="utf-8"))
    # RA 11534 re-sectioned the Code after Sec. 290 (nirc-replay): keep the groups already in
    # instrument.json for Secs. 291 and later, and write only what the 1997 text gives up to 290.
    parsed = groups(sections, structure)
    tail = [g for g in config["groups"] if int(g["from"]) > LAST_1997_GROUP] or [g for g in parsed if int(g["from"]) > LAST_1997_GROUP]
    config["groups"] = [g for g in parsed if int(g["from"]) <= LAST_1997_GROUP] + tail
    lines = [
        '{ "id": %s, "title": %s, "unit": %s,'
        % tuple(json.dumps(config[k], ensure_ascii=False) for k in ("id", "title", "unit")),
        '  "base": %s,' % json.dumps(config["base"], ensure_ascii=False),
        '  "groups": [',
    ]
    items = [f"    {json.dumps(g, ensure_ascii=False)}" for g in config["groups"]]
    lines.append(",\n".join(items))
    lines.append("  ] }")
    INSTRUMENT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(sections)} sections, {len(config['groups'])} groups")


if __name__ == "__main__":
    main()
