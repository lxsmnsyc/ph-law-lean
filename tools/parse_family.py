"""Parse the Family Code into data/family/versions/<effective>.json.

Also writes the `groups` of data/family/instrument.json from the Titles and Chapters.
Run `uv run python tools/parse_family.py` (add `--raw` to skip data/family/corrections.json).

The base text is EO 209 (1987-07-06) as amended by EO 227 (1987-07-17), which took effect
with the Code. The parser reads:

- data/family/sources/sc-elibrary-eo209.html: the Supreme Court E-Library copy of EO 209
  (83 OG No. 42, 5131, October 19, 1987). It has all 257 articles in order. It is a
  consolidated copy: it prints Arts. 26 and 36 with EO 227's words added to EO 209's, and
  Art. 39 as RA 8533 left it. None of EO 209's other later amendments is applied.
- data/family/sources/sc-elibrary-eo227.html: EO 227 (83 OG No. 30, 3422-0-64 Supp., July 27,
  1987). The parser replaces Arts. 26, 36 and 39 with the text EO 227 prints.
- data/family/sources/eo209.html: the Lawphil copy, used only by `lawphil_articles` as a second
  copy to compare against. It is missing Art. 253 and misnumbers some articles.

Each article ends with the Code Commission's source note, such as `(52a)`, `(n)` or `(27a,
E.O. 91 and PD 603)`. It is not enacted text, so it is cut. The Code prints no heading for an
article, so `heading` is "".
"""

import html
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data/family/sources"
SOURCE = SOURCES / "sc-elibrary-eo209.html"
EO227 = SOURCES / "sc-elibrary-eo227.html"
LAWPHIL = SOURCES / "eo209.html"
CORRECTIONS = ROOT / "data/family/corrections.json"
INSTRUMENT = ROOT / "data/family/instrument.json"
VERSIONS = ROOT / "data/family/versions"

LAST_ARTICLE = 257
# Articles the E-Library copy prints under the wrong number: Art. 150 as "Art. 50" and Art. 219 as
# "Art. 129". The parser finds each article by its place in the sequence. (The Lawphil copy also
# prints Art. 150 as "50", and Art. 195 as "105".)
MISNUMBERED = {150: 50, 219: 129}
LIMIT = 70000  # a module holds at most this many characters of text (nirc's largest has 69,399)

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}
SMALL_WORDS = {"of", "on", "in", "and", "or", "the", "to", "for", "a", "an", "by", "with", "at", "from"}
# The note at the end of a paragraph: (n), (52a), (117a, 118a), (161a, 162a, 163a, 202a-205a),
# (27a, E.O. 91 and PD 603), (39(1)a, (2)a, (3)a, PD 603), (2180(2)a and (4)a), (103). A bare
# number is a note only with three or more digits: "Article 35 (2)." ends a sentence of the text.
NOTE_BODY = re.compile(r"^(?:n|\d{3,}|\d+(?:\(\d+\))?a\b[\w\s,.()\-]*)$")
# The consolidated copy's own note on the articles EO 227 and RA 8533 amended.
AMENDED_RE = re.compile(r"\s*\(As amended by Executive Order[^()]*(?:\[[^\]]*\][^()]*)?\)\.?\s*$")


def clean(fragment: str) -> str:
    """Strip tags and entities, collapse whitespace, normalize to NFC."""
    text = re.sub(r"<[^>]+>", "", fragment)
    text = html.unescape(text).replace("\xa0", " ")
    return unicodedata.normalize("NFC", " ".join(text.split()))


def roman(text: str) -> int:
    total = 0
    for i, ch in enumerate(text):
        value = ROMAN[ch]
        if i + 1 < len(text) and ROMAN[text[i + 1]] > value:
            total -= value
        else:
            total += value
    return total


def to_roman(n: int) -> str:
    out = ""
    for value, sym in ((50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= value:
            out += sym
            n -= value
    return out


def title_case(text: str) -> str:
    words = text.lower().split()
    out = []
    for i, word in enumerate(words):
        out.append(word if i and word in SMALL_WORDS else word[:1].upper() + word[1:])
    return " ".join(out)


def cut_note(line: str) -> str:
    line = AMENDED_RE.sub("", line).strip()
    end = line.rstrip(".")
    if not end.endswith(")"):
        return line
    depth = 0
    for i in range(len(end) - 1, -1, -1):  # the "(" that closes the last ")"
        depth += {")": 1, "(": -1}.get(end[i], 0)
        if depth == 0:
            if NOTE_BODY.match(end[i + 1 : -1].strip()):
                return end[:i].rstrip()
            break
    return line


def paragraphs(raw: bytes) -> list[str]:
    """The paragraphs of the Code, from the heading of Title I to the date line (the preamble is not an article)."""
    page = raw.decode("utf-8", errors="replace")
    body = page[page.rindex("<p", 0, page.index("TITLE I - MARRIAGE")) : page.index("Done in the City of Manila")]
    out = []
    for m in re.finditer(r"<p(?=[\s>])[^>]*>(.*?)</p>", body, re.S | re.I):
        text = clean(re.sub(r"<br\s*/?>", " ", m.group(1)))
        if text:
            out.append(text)
    return out


def parse(raw: bytes) -> tuple[list[dict], list[dict]]:
    """Return (articles, structure). Structure items are
    {"kind": "title"|"chapter"|"section", "num": int, "name": str, "index": position of the
    next article}."""
    articles: list[dict] = []
    structure: list[dict] = []
    current = None
    expected = 1
    for text in paragraphs(raw):
        title = re.match(r"^TITLE ([IVXL]+) - (.+)$", text)
        chapter = re.match(r"^Chapter (\d+)\. (.+)$", text)
        section = re.match(r"^Section (\d+)\. (.+)$", text)
        printed = MISNUMBERED.get(expected, expected)
        marker = re.match(rf"^Art(?:icle)?\.?\s*(?:{printed}|{expected})\.\s*(.*)$", text)
        if marker:
            current = {"id": str(expected), "heading": "", "text": marker.group(1)}
            articles.append(current)
            expected += 1
        elif title:
            structure.append({"kind": "title", "num": roman(title.group(1)), "name": title_case(title.group(2)), "index": len(articles)})
            current = None
        elif chapter and not re.search(r"[,;:]$", chapter.group(2)) and len(text) < 160:
            structure.append({"kind": "chapter", "num": int(chapter.group(1)), "name": chapter.group(2), "index": len(articles)})
            current = None
        elif section and not section.group(2).endswith((".", ",", ";", ":")) and len(text) < 160:
            structure.append({"kind": "section", "num": int(section.group(1)), "name": section.group(2), "index": len(articles)})
            current = None
        elif current is not None:
            current["text"] += "\n" + text
        else:
            raise ValueError(f"paragraph outside an article: {text[:80]}")
    if expected != LAST_ARTICLE + 1:
        raise ValueError(f"expected {LAST_ARTICLE} articles, found {expected - 1}")
    for article in articles:
        lines = [cut_note(line) for line in article["text"].split("\n")]
        article["text"] = "\n".join(line for line in lines if line)
    return articles, structure


def eo227_articles(raw: bytes) -> dict[str, str]:
    """The articles EO 227 prints in its Secs. 1 to 3: id -> text, paragraphs joined by \\n."""
    page = raw.decode("utf-8", errors="replace")
    out = {}
    for m in re.finditer(r"<blockquote>(.*?)</blockquote>", page, re.S | re.I):
        paras = [clean(p) for p in re.split(r"<br\s*/?>\s*<br\s*/?>", m.group(1))]
        paras = [p for p in paras if p]
        head = re.match(r'^"ART\.\s*(\d+)\.\s*(.*)$', paras[0])
        if not head:
            raise ValueError(f"not an article: {paras[0][:60]}")
        paras[0] = head.group(2)
        paras[-1] = paras[-1].rstrip('"').rstrip()
        out[head.group(1)] = "\n".join(paras)
    if sorted(out) != ["26", "36", "39"]:
        raise ValueError(f"EO 227 changes Arts. 26, 36 and 39, found {sorted(out)}")
    return out


def apply_eo227(articles: list[dict], changes: dict[str, str]) -> None:
    by_id = {a["id"]: a for a in articles}
    for number, text in changes.items():
        by_id[number]["text"] = text


def lawphil_articles(raw: bytes) -> dict[str, str]:
    """The Lawphil copy as id -> text, for comparison. The page misnumbers some articles
    (Art. 150 as 50, Art. 195 as 105, the last four as 253, 254, 255 and 265) and has no
    Art. 253, so it numbers the articles by position and returns what it has."""
    page = raw.decode("cp1252", errors="replace")
    start = page.index("as follows:")
    page = page[start : page.index("Done in the City of Manila")]
    out: dict[str, str] = {}
    current = None
    expected = 1
    for m in re.finditer(r"<p(?=[\s>])[^>]*>(.*?)(?=<p(?=[\s>])|</p>|</dir>|<dir>|$)", page, re.S | re.I):
        text = clean(re.sub(r"<br\s*/?>", " ", m.group(1)))
        if not text:
            continue
        marker = re.match(r"^Article\.? (\d+)\.\s*(.*)$", text)
        if marker:
            number = expected
            if number == 253:  # the page has no Art. 253, so its "Article 253" is Art. 254
                expected += 1
                number = 254
            current = str(number)
            out[current] = marker.group(2)
            expected = number + 1
        elif current is not None and not re.match(r"^(?:TITLE [IVXL]+|Chapter \d+\.|Section \d+\.)", text):
            out[current] += "\n" + text
    for key, value in out.items():
        lines = [cut_note(line) for line in value.split("\n")]
        out[key] = "\n".join(line for line in lines if line)
    return out


def span(articles: list[dict], start: int, stop: int) -> tuple[str, str, int]:
    chunk = articles[start:stop]
    return chunk[0]["id"], chunk[-1]["id"], sum(len(a["text"]) for a in chunk)


def groups(articles: list[dict], structure: list[dict]) -> list[dict]:
    """One module per Title, split by Chapter when a Title is over LIMIT characters."""
    total = len(articles)
    out: list[dict] = []
    titles = [s for s in structure if s["kind"] == "title"]
    for k, title in enumerate(titles):
        lo = title["index"]
        hi = titles[k + 1]["index"] if k + 1 < len(titles) else total
        name = f"Title {to_roman(title['num'])}: {title['name']}"
        module = f"Title{title['num']:02d}"
        first, last, size = span(articles, lo, hi)
        if size <= LIMIT:
            out.append({"module": module, "from": first, "to": last, "title": name})
            continue
        chapters = [s for s in structure if s["kind"] == "chapter" and lo <= s["index"] < hi]
        for j, chapter in enumerate(chapters):
            c_lo = lo if j == 0 else chapter["index"]
            c_hi = chapters[j + 1]["index"] if j + 1 < len(chapters) else hi
            first, last, _ = span(articles, c_lo, c_hi)
            out.append({
                "module": f"{module}/Chapter{chapter['num']:02d}",
                "from": first,
                "to": last,
                "title": f"{name}, Chapter {chapter['num']}: {chapter['name']}",
            })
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


def build(raw_corrections: bool = False) -> tuple[list[dict], list[dict]]:
    """The base text: EO 209 with EO 227 applied and the corrections made."""
    articles, structure = parse(SOURCE.read_bytes())
    apply_eo227(articles, eo227_articles(EO227.read_bytes()))
    if not raw_corrections and CORRECTIONS.exists():
        apply_corrections(articles, json.loads(CORRECTIONS.read_text(encoding="utf-8"))["corrections"])
    return articles, structure


def main() -> None:
    articles, structure = build("--raw" in sys.argv)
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
