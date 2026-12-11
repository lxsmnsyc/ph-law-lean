"""Parse data/rpc/sources/act3815.html into data/rpc/versions/1932-01-01.json."""

import html
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data/rpc/sources/act3815.html"
CORRECTIONS = ROOT / "data/rpc/corrections.json"
OUT = ROOT / "data/rpc/versions/1932-01-01.json"

ART_RE = re.compile(r"<b>Article (\d+)\.</b>\s*(.*)", re.S)
PRELIM_RE = re.compile(r"PRELIMINARY ARTICLE\.-")
STRUCT_RE = re.compile(r"(BOOK|TITLE|PRELIMINARY TITLE|CHAPTER|SECTION)\b", re.I)
SUMMARY_TABLE = "TABULATION OF THE PROVISIONS"


def clean(fragment: str) -> str:
    """Strip tags and entities, collapse whitespace, normalize to NFC."""
    text = re.sub(r"<\?p>", "", fragment)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return unicodedata.normalize("NFC", text)


def table_rows(table_html: str) -> list[list[str]]:
    """Return each <tr> of a table as a list of cleaned cell strings."""
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)(?=<tr|</table)", table_html, re.S):
        cells = [clean(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if any(cells):
            rows.append(cells)
    return rows


def split_blocks(body: str):
    """Yield (class, inner) for each <p> element or <table> of the page body.

    A table yields ("table", rows).
    """
    pieces = re.split(r"(<table.*?</table>)", body, flags=re.S)
    for piece in pieces:
        if piece.startswith("<table"):
            yield "table", table_rows(piece)
            continue
        parts = re.split(r"<p(?: class=\"(\w*)\")?>", piece)
        # parts: [prefix, class1, inner1, class2, inner2, ...]
        for i in range(1, len(parts), 2):
            inner = parts[i + 1]
            inner = re.split(r"</p>|<dir>|</dir>|<hr|</blockquote>|</td>", inner)[0]
            yield parts[i] or "", inner


def split_heading(first: str) -> tuple[str, str]:
    """Split 'Heading.-Text' into heading and text for one article opener."""
    m = re.match(r"\s*<i>(.*?)</i>\s*-?(.*)", first, re.S)
    if m:
        return clean(m.group(1)), clean(m.group(2))
    # Art. 1 has no italics: split at the first '.-'.
    plain = clean(first)
    head, sep, rest = plain.partition(".-")
    if not sep:
        raise ValueError(f"no heading split in {plain[:60]!r}")
    return head + ".", rest.strip()


def parse(raw: bytes) -> list[dict]:
    page = raw.decode("cp1252", errors="strict")
    start = page.rindex("<p", 0, page.index("PRELIMINARY ARTICLE"))
    body = page[start:]
    articles = []
    current = None
    in_heading_run = False
    for cls, inner in split_blocks(body):
        is_table = cls == "table"
        if not is_table and not articles and PRELIM_RE.search(clean(inner)):
            # The Preliminary Article gets id "0": it has no number in the source.
            text = PRELIM_RE.split(clean(inner), maxsplit=1)[1]
            articles.append(
                {"id": "0", "heading": "Preliminary Article.", "text": text}
            )
            continue
        m = None if is_table else ART_RE.match(inner.strip())
        if m:
            heading, text = split_heading(m.group(2))
            current = {"id": m.group(1), "heading": heading, "text": text}
            articles.append(current)
            in_heading_run = False
            continue
        if cls in ("c", "cb"):
            # A division heading starts with a keyword. Lines right after it are
            # its name. Any other centered line (SCALE, ACCESSORY PENALTIES)
            # is article content.
            if STRUCT_RE.match(clean(inner)):
                in_heading_run = True
                current = None
                continue
            if in_heading_run:
                continue
        else:
            in_heading_run = False
        if current is None:
            continue
        if cls == "table":
            if inner[0][0].startswith(SUMMARY_TABLE):
                # Chapter summary, not article text.
                continue
            para = "\n".join(" | ".join(row) for row in inner)
        else:
            para = clean(inner)
        if para.startswith("Approved, December"):
            # Approval line after the last article.
            current = None
            continue
        if para:
            current["text"] += "\n" + para
    return articles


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
    articles = parse(SOURCE.read_bytes())
    if "--raw" not in sys.argv and CORRECTIONS.exists():
        data = json.loads(CORRECTIONS.read_text(encoding="utf-8"))
        apply_corrections(articles, data["corrections"])
    out = {"date": "1932-01-01", "articles": articles}
    OUT.write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"{len(articles)} entries")


if __name__ == "__main__":
    main()
