"""Parse the six special penal laws and their amendments into data/<id>/.

Run `uv run python tools/parse_spl.py [id ...]` (no id: all six; add `--raw` to skip the
corrections files). For each law it writes:

- data/<id>/versions/<base effective>.json: the law as enacted, one entry per Section.
- data/<id>/instrument.json: title, unit, base and the module groups.
- data/<id>/edits/<law>.json: one file per amending law listed in data/<id>/amendments.json.
  The edit text is the amended section as the amending law prints it. When the law prints
  `x x x` for a part it leaves alone, that part is copied from the section it amends.

Run `uv run python tools/replay.py <id>` and `tools/gen_lean.py <id>` afterwards.

Sources (data/<id>/sources/, saved pages, read as text and never run): the Supreme Court
E-Library copy of each law is the base text, because it prints the law in one uniform shape and
in UTF-8. Lawphil's copy is the second copy. Where the E-Library page leaves out a list label,
the parser gives the item the label its `<ol type>` implies, as for the Labor Code: `(a)` for
type a, `(A)` for type A, `(1)` for a plain list. The text is kept as printed. A word is changed
only through data/<id>/corrections.json, and only where two other copies of the sentence print
the corrected word.

Section ids follow each law's own numbering. Articles and Chapters become module groups.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
import unicodedata
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ITALIC_OPEN, ITALIC_CLOSE = "\x01", "\x02"

# id -> title, base page, effective date (see spl-survey), section count, the page's source file.
LAWS = {
    "ra9165": {
        "title": "Comprehensive Dangerous Drugs Act of 2002",
        "page": "sc-elibrary-ra9165.html",
        "effective": "2002-07-04",
        "count": 102,
    },
    "ra10175": {
        "title": "Cybercrime Prevention Act of 2012",
        "page": "sc-elibrary-ra10175.html",
        "effective": "2012-10-03",
        "count": 31,
    },
    "bp22": {
        "title": "Bouncing Checks Law",
        "page": "sc-elibrary-bp22.html",
        "effective": "1979-04-24",
        "count": 7,
    },
    "ra3019": {
        "title": "Anti-Graft and Corrupt Practices Act",
        "page": "sc-elibrary-ra3019.html",
        "effective": "1960-08-17",
        "count": 16,
    },
    "pd1612": {
        "title": "Anti-Fencing Law of 1979",
        "page": "sc-elibrary-pd1612.html",
        "effective": "1979-03-02",
        "count": 8,
    },
    "ra9262": {
        "title": "Anti-Violence Against Women and Their Children Act of 2004",
        "page": "sc-elibrary-ra9262.html",
        "effective": "2004-03-27",
        "count": 50,
    },
}

# Sec. 3 of RA 3019: the E-Library list is plain and puts two items in one `<li>` twice, so its
# derived numbers are wrong. The other copies print (a) to (k) and the section cites (b), (c), (d) and
# (k). Each item gets its letter, by the words it starts with. The item the page prints as `(h)` keeps it.
LETTERED = {
    ("ra3019", "3"): [
        "Persuading", "Directly or indirectly requesting or receiving any gift, present, share",
        "Directly or indirectly requesting or receiving any gift, present or other", "Accepting or", "Causing",
        "Neglecting", "Entering", "(h) Directly", "Directly or indirectly becoming", "Knowingly", "Divulging",
    ]
}

# Sec. 8 of RA 9262: the E-Library page puts the support relief ("Directing the respondent to provide
# support ...") inside the `<li>` of the custody relief, so the list derives (a) to (j) for eleven items.
# Lawphil prints (a) to (k). Each item gets its letter, by the words it starts with.
RELETTERED = {
    ("ra9262", "8"): [
        "Prohibition of the respondent from threatening", "Prohibition of the respondent from harassing",
        "Removal and exclusion", "Directing the respondent to stay away", "Directing lawful possession",
        "Granting a temporary", "Directing the respondent to provide support", "Prohibition of the respondent from any use",
        "Restitution", "Directing the DSWD", "Provision of such other",
    ]
}

# The base page of each law ends at the first of these lines after its last section.
END = re.compile(r"^(Approved|Done in|DONE in)\b")
SECTION = re.compile(r"^\s*(?:SECTION|SEC|Section|Sec)\.?\s+(\d+(?:-?[A-Za-z]{1,2})?)\s*(?:[.,])?\s*(.*)$", re.S)
STRUCTURE = re.compile(r"^(ARTICLE|CHAPTER)\s+([IVXL]+)\.?$")


def read_page(path: pathlib.Path) -> str:
    """The page as text, in the encoding its meta tag declares."""
    raw = path.read_bytes()
    meta = re.search(rb"charset=([\w-]+)", raw[:3000], re.I)
    encoding = "cp1252" if meta and meta.group(1).lower() == b"windows-1252" else "utf-8"
    page = raw.decode(encoding, errors="replace")
    # A few pages print `&mdash` with no semicolon.
    return re.sub(r"&(mdash|ndash|rsquo|lsquo|ldquo|rdquo)(?!;)", r"&\1;", page)


class Walker(HTMLParser):
    """Turns a page into lines. Italic text is wrapped in ITALIC_OPEN and ITALIC_CLOSE. A list
    item that prints no label gets one from its list: `(a)` for type a, `(A)` for type A and `(1)`
    for a plain list."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[str] = []
        self.buf: list[str] = []
        self.lists: list[list] = []
        self.pending = False
        self.skip = 0

    def flush(self) -> None:
        text = " ".join("".join(self.buf).replace("\xa0", " ").split())
        self.buf = []
        if text.replace(ITALIC_OPEN, "").replace(ITALIC_CLOSE, "").strip():
            self.lines.append(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.skip += 1
        elif tag in ("i", "em"):
            self.buf.append(ITALIC_OPEN)
        elif tag == "ol":
            self.flush()
            start = a.get("start")
            self.lists.append([a.get("type"), int(start) if start and start.isdigit() else 1])
        elif tag == "li":
            self.flush()
            self.pending = True
        elif tag in ("br", "p", "blockquote", "h1", "h2", "h3", "div", "center", "table", "tr", "td", "th"):
            self.flush()

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
        elif tag in ("i", "em"):
            self.buf.append(ITALIC_CLOSE)
        elif tag == "ol":
            self.flush()
            self.lists.pop()
        elif tag == "li":
            self.flush()
        elif tag in ("p", "blockquote", "h1", "h2", "h3", "div", "center", "table", "tr", "td", "th"):
            self.flush()

    def handle_data(self, data):
        if self.skip:
            return
        if self.pending and data.strip():
            self.pending = False
            if self.lists:
                kind, n = self.lists[-1]
                self.lists[-1][1] += 1
                if not re.match(r"\s*(\(\w{1,3}\)|\w{1,3}\)|\d{1,2}\.)\s", data):
                    if kind in ("a", "A") and n > 26:
                        raise ValueError(f"list item {n} of a lettered list prints no label: {data[:60]}")
                    label = chr((65 if kind == "A" else 97) + n - 1) if kind in ("a", "A") else str(n)
                    self.buf.insert(0, f"({label}) ")
        self.buf.append(data)


def page_lines(path: pathlib.Path) -> list[str]:
    """The lines of the law on a saved page, from the print link to the E-Library footer."""
    page = read_page(path)
    start = page.find("View printer friendly version")
    end = page.find("Supreme Court E-Library 2019")
    if start < 0:
        start = 0
    if end < 0:
        end = len(page)
    walker = Walker()
    walker.feed(page[start:end])
    walker.flush()
    # RA 3047's E-Library page prints the dash as the text `&mdash`.
    return [unicodedata.normalize("NFC", line.replace("&mdash;", "—").replace("&mdash", "—")) for line in walker.lines]


def plain(text: str) -> str:
    return text.replace(ITALIC_OPEN, "").replace(ITALIC_CLOSE, "")


def split_head(rest: str) -> tuple[str, str]:
    """`<i>Heading.</i> — text` or `Heading. — text` -> (heading, text). The heading keeps one
    final full stop."""
    rest = rest.lstrip()
    m = re.match(rf"^{ITALIC_OPEN}(.*?){ITALIC_CLOSE}\s*\.?\s*[—–-]*\s*(.*)$", rest)
    if m and m.group(1).strip():
        head, text = m.group(1), m.group(2)
    else:
        m = re.match(r"^(.*?)(?:\.?\s*[—–]|\.-|\.\?)\s*(.*)$", plain(rest))
        if not m:
            return "", plain(rest).strip()
        head, text = m.group(1), m.group(2)
    head = " ".join(plain(head).split()).strip(" .—–-?")
    return (head + "." if head else ""), plain(text).strip()


def join_wrapped(lines: list[str]) -> list[str]:
    """A line that starts in lower case continues the line before it (the page broke a sentence)."""
    out: list[str] = []
    for line in lines:
        if out and re.match(r"[a-z]", line) and not re.match(r"[a-z]{1,3}[.)]\s", line):
            out[-1] += " " + line
        else:
            out.append(line)
    return out


def base_sections(inst: str) -> tuple[list[dict], list[dict]]:
    """The law's sections as {id, heading, text} in page order, and its structure lines
    (`{"label", "title", "index"}`: index is the count of sections before it)."""
    spec = LAWS[inst]
    lines = page_lines(DATA / inst / "sources" / spec["page"])
    sections: list[dict] = []
    structure: list[dict] = []
    current = None
    stop = False
    expected = 1
    i = 0
    while i < len(lines) and not stop:
        line = lines[i]
        i += 1
        text = plain(line)
        m = SECTION.match(text)
        if m and m.group(1) == str(expected):
            expected += 1
            tail = re.sub(rf"^(?:{ITALIC_OPEN}|{ITALIC_CLOSE})*\s*(?:SECTION|SEC|Section|Sec)\.?\s+\d+(?:-?[A-Za-z]{{1,2}})?\s*[.,]?\s*", "", line)
            head, body = split_head(tail)
            current = {"id": m.group(1), "heading": head, "lines": [body] if body else []}
            sections.append(current)
            continue
        if len(sections) == spec["count"] and END.match(text):
            stop = True
            continue
        s = STRUCTURE.match(text)
        if s:
            title = ""
            if i < len(lines) and not SECTION.match(plain(lines[i])) and not STRUCTURE.match(plain(lines[i])):
                title = plain(lines[i])
                i += 1
            structure.append({"label": f"{s.group(1).title()} {s.group(2)}", "title": title, "index": len(sections)})
            current = None
            continue
        if current is not None:
            current["lines"].append(text)
    if len(sections) != spec["count"] or not stop:
        raise ValueError(f"{inst}: found {len(sections)} sections, expected {spec['count']}")
    out = []
    for sec in sections:
        letter_items(inst, sec)
        reletter_items(inst, sec)
        body = "\n".join(l.strip() for l in join_wrapped(sec["lines"]) if l.strip())
        out.append({"id": sec["id"], "heading": sec["heading"], "text": body})
    return out, structure


def reletter_items(inst: str, sec: dict) -> None:
    """Give each item of a RELETTERED section the letter of its place, whatever the list derived."""
    starts = RELETTERED.get((inst, sec["id"]))
    if not starts:
        return
    k = 0
    lines = []
    for line in sec["lines"]:
        bare = re.sub(r"^\([a-z]\)\s+", "", line)
        if k < len(starts) and bare.startswith(starts[k]):
            line = f"({chr(97 + k)}) {bare}"
            k += 1
        lines.append(line)
    if k != len(starts):
        raise ValueError(f"{inst} Sec. {sec['id']}: found {k} items of {len(starts)}")
    sec["lines"] = lines


def letter_items(inst: str, sec: dict) -> None:
    """Give each item of a LETTERED section the letter of its place."""
    starts = LETTERED.get((inst, sec["id"]))
    if not starts:
        return
    k = 0
    lines = []
    for line in sec["lines"]:
        bare = re.sub(r"^\(\d+\)\s*", "", line)  # drop a derived number
        if k < len(starts) and bare.startswith(starts[k]):
            label = f"({chr(97 + k)})"
            if bare.startswith("(") and not bare.startswith(label):
                raise ValueError(f"{inst} Sec. {sec['id']}: item {k + 1} prints {bare[:5]}")
            line = bare if bare.startswith("(") else f"{label} {bare}"
            k += 1
        lines.append(line)
    if k != len(starts):
        raise ValueError(f"{inst} Sec. {sec['id']}: found {k} items of {len(starts)}")
    sec["lines"] = lines


def groups(inst: str, sections: list[dict], structure: list[dict]) -> list[dict]:
    """Module groups: one per Article or Chapter, the first one also holding the sections before
    it. A law with neither is one module `Main`, or the parts named in SPLITS."""
    ids = [s["id"] for s in sections]
    if structure:
        # The sections before the first Article or Chapter join its module.
        starts = [0] + [m["index"] for m in structure[1:] if 0 < m["index"] < len(ids)]
        word = "Art" if structure[0]["label"].startswith("Article") else "Ch"
    else:
        starts = [0] + list(SPLITS.get(inst, []))
        word = "Part"
    out = []
    for n, a in enumerate(starts):
        b = (starts[n + 1] if n + 1 < len(starts) else len(ids)) - 1
        module = f"{word}{n + 1:02d}" if len(starts) > 1 else "Main"
        mark = next((m for m in structure if m["index"] == a), None)
        if mark is None and structure:  # the first group, which also holds the opening sections
            mark = structure[0]
        if mark:
            title = f"{mark['label']}: {mark['title']}" if mark["title"] else mark["label"]
            if a == 0 and mark["index"] > 0:
                title = f"Sections {ids[a]} to {ids[mark['index'] - 1]} and {title}"
        else:
            title = f"Sections {ids[a]} to {ids[b]}"
        out.append({"module": module, "from": ids[a], "to": ids[b], "title": title})
    return out


# Laws with no Article or Chapter that are too long for one module: the section index to cut at.
SPLITS: dict[str, list[int]] = {}


def corrections(inst: str, law: str | None = None) -> list[dict]:
    """The entries of data/<id>/corrections.json for the base text (`law` is None) or for one
    amending law (an entry with that `law`)."""
    path = DATA / inst / "corrections.json"
    if not path.exists():
        return []
    return [c for c in json.loads(path.read_text(encoding="utf-8"))["corrections"] if c.get("law") == law]


def correct(items: list[dict], fixes: list[dict]) -> None:
    """Apply each fix once to the item with its article id. A `from` that is not in the text exactly
    once is an error."""
    for fix in fixes:
        hits = [s for s in items if s["id"] == fix["article"]]
        if len(hits) != 1:
            raise ValueError(f"unknown section {fix['article']}")
        field = fix.get("field", "text")
        if hits[0][field].count(fix["from"]) != 1:
            raise ValueError(f"correction not unique: {fix}")
        hits[0][field] = hits[0][field].replace(fix["from"], fix["to"])


# ---------------------------------------------------------------------------------------------
# Amending laws
# ---------------------------------------------------------------------------------------------

OPEN_QUOTES = "“\""
ELISION = re.compile(r"^x x x\.?$")


def amending_page(inst: str, law: str) -> pathlib.Path:
    """The E-Library copy of an amending law when it is saved, else the Lawphil copy."""
    sources = DATA / inst / "sources"
    for name in (f"sc-elibrary-{law}.html", f"{law}.html"):
        if (sources / name).exists():
            return sources / name
    raise ValueError(f"{inst}: no saved page for {law}")


def quoted_block(lines: list[str], number: str) -> list[str]:
    """The lines of the section `number` that an amending law quotes: the line that opens with a
    quotation mark and `Sec. N`, then each line after it that opens with a quotation mark."""
    start = re.compile(rf"^[{OPEN_QUOTES}]\s*(?:SEC|SECTION|Sec|Section)\.?\s+{re.escape(number)}\b")
    for i, line in enumerate(lines):
        if start.match(plain(line)):
            block = [line]
            for later in lines[i + 1 :]:
                if plain(later)[:1] not in OPEN_QUOTES:
                    break
                block.append(later)
            return block
    raise ValueError(f"no quoted Sec. {number}")


def amended_section(lines: list[str], number: str, old: dict) -> tuple[str, str]:
    """(heading, text) of Sec. `number` as the amending law prints it. A line `x x x` stands for the
    paragraphs of `old` (the section as it stood) that the law leaves alone."""
    block = quoted_block(lines, number)
    first = re.sub(rf"^[{OPEN_QUOTES}]\s*(?:SEC|SECTION|Sec|Section)\.?\s+{re.escape(number)}\s*[.,]?\s*", "", block[0])
    shown = " ".join(plain(first).lower().split())
    wanted = old["heading"].rstrip(".").lower()
    if shown.startswith(wanted) and not re.match(rf"^{ITALIC_OPEN}", first.strip()):
        # No dash after the heading (Lawphil's decrees): the heading is the words the old one has.
        cut = len(old["heading"].rstrip("."))
        text = plain(first).strip()
        head, body = text[:cut].strip() + ".", text[cut:].lstrip(". –—-").strip()
    else:
        head, body = split_head(first)
    paragraphs = [body] + [plain(line).strip() for line in block[1:]]
    paragraphs = [p[1:].strip() if p[:1] in OPEN_QUOTES else p for p in paragraphs]
    paragraphs[-1] = re.sub(r"[”\"]\s*(\.?)\s*$", r"\1", paragraphs[-1])
    paragraphs = [p for p in paragraphs if p]
    old_lines = old["text"].split("\n")
    labels = [re.match(r"\((\w+)\)", l).group(1) if re.match(r"\((\w+)\)", l) else None for l in old_lines]
    out: list[str] = []
    done = 0  # index in old_lines after the last paragraph that was matched
    for k, para in enumerate(paragraphs):
        if ELISION.match(para):
            end = len(old_lines)
            if k + 1 < len(paragraphs):
                nxt = re.match(r"\((\w+)\)", paragraphs[k + 1])
                if not nxt or nxt.group(1) not in labels:
                    raise ValueError(f"Sec. {number}: cannot place the paragraph after `x x x`")
                end = labels.index(nxt.group(1))
            out.extend(old_lines[done:end])
            done = end
        else:
            out.append(para)
            m = re.match(r"\((\w+)\)", para)
            if m and m.group(1) in labels:
                done = labels.index(m.group(1)) + 1
            else:
                done = max(done, 1)
    return head, "\n".join(out)


def repeal_paragraph(old: dict, prefix: str) -> str:
    """The section's text without the one line that starts with `prefix`."""
    lines = old["text"].split("\n")
    hits = [i for i, line in enumerate(lines) if line.startswith(prefix)]
    if len(hits) != 1:
        raise ValueError(f"{prefix!r}: {len(hits)} lines")
    return "\n".join(lines[: hits[0]] + lines[hits[0] + 1 :])


def build_edits(inst: str, versions: list[dict], raw: bool = False) -> dict[str, dict]:
    """Each listed amending law -> its edit file, written in the order the laws take effect so each
    one starts from the sections as the laws before it left them."""
    laws = sorted(json.loads((DATA / inst / "amendments.json").read_text(encoding="utf-8"))["laws"], key=lambda l: (l["effective"], l["id"]))
    current = {s["id"]: dict(s) for s in versions}
    out: dict[str, dict] = {}
    for law in laws:
        edits = []
        for change in law["changes"]:
            number = change["article"]
            old = current[number]
            if law["id"] == "ra11930":
                # Sec. 44 repeals only paragraph (c)(1), Cybersex. The rest of Sec. 4 stays as printed.
                new = {"heading": old["heading"], "text": repeal_paragraph(old, "(1) Cybersex.")}
                edit = {"op": "replace", "article": number, "text": new["text"]}
            else:
                lines = page_lines(amending_page(inst, law["id"]))
                heading, text = amended_section(lines, number, old)
                new = {"heading": heading, "text": text}
                edit = {"op": "replace", "article": number}
                if heading != old["heading"]:
                    edit["heading"] = heading
                edit["text"] = text
            edits.append(edit)
            current[number] = {"id": number, "heading": new["heading"], "text": new["text"]}
        fixes = [] if raw else corrections(inst, law["id"])
        correct([{"id": e["article"], **e} for e in edits], fixes)  # edits are changed in place below
        for e in edits:
            for fix in fixes:
                if fix["article"] == e["article"]:
                    e[fix.get("field", "text")] = e[fix.get("field", "text")].replace(fix["from"], fix["to"])
                    current[e["article"]][fix.get("field", "text")] = e[fix.get("field", "text")]
        out[law["id"]] = {"law": law["id"], "edits": edits}
        if fixes:
            out[law["id"]]["corrections"] = [{k: f[k] for k in ("article", "from", "to")} for f in fixes]
    return out


def build(inst: str, raw: bool = False) -> tuple[list[dict], list[dict], dict[str, dict]]:
    sections, structure = base_sections(inst)
    if not raw:
        correct(sections, corrections(inst))
    for s in sections:
        s["heading"] = unicodedata.normalize("NFC", s["heading"])
        s["text"] = unicodedata.normalize("NFC", s["text"])
    return sections, structure, build_edits(inst, sections, raw)


def write(inst: str, raw: bool) -> None:
    spec = LAWS[inst]
    sections, structure, edits = build(inst, raw)
    folder = DATA / inst
    (folder / "versions").mkdir(parents=True, exist_ok=True)
    version = {"date": spec["effective"], "articles": sections}
    (folder / "versions" / f"{spec['effective']}.json").write_text(
        json.dumps(version, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    config = {
        "id": inst,
        "title": spec["title"],
        "unit": "Section",
        "base": {"law": inst, "effective": spec["effective"], "source": f"sources/{spec['page']}"},
        "groups": groups(inst, sections, structure),
    }
    (folder / "instrument.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (folder / "edits").mkdir(exist_ok=True)
    for law, data in edits.items():
        (folder / "edits" / f"{law}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str]) -> None:
    raw = "--raw" in argv
    ids = [a for a in argv if not a.startswith("--")] or list(LAWS)
    for inst in ids:
        write(inst, raw)
        print(f"{inst}: ok")


if __name__ == "__main__":
    main(sys.argv[1:])
