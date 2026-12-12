"""Extract the NIRC edits of 16 amending laws (RA 9224 to RA 10864) into data/nirc/edits/a/.

Run: uv run python tools/extract_nirc_a.py            write the 16 edit files
     uv run python tools/extract_nirc_a.py check      same, but fail if a file would change
     uv run python tools/extract_nirc_a.py survey LAW print the clauses and quoted regions of one law

How it works. A saved page is cut into blocks (one per paragraph, one per table
row). An amendatory clause ("Section 2. Section 175 of the Code ... is hereby
amended to read as follows") is a block that does not start with a quote mark and
starts with "Section N." or "SEC. N.". The blocks up to the next clause are its
region: the text the law quotes. A region that starts with a printed section
head ("SEC. 175. Heading. - text") is the whole new section. A region that
prints only a part of a section is joined into the section's text by a recipe
in RECIPES (the words changed are in docs/roadmaps/v1/nodes/nirc-edits-a/log.md).

Laws are applied in effective-date order on the base text, because a partial
amendment needs the text the law amended.
"""

import html
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data/nirc/sources"
OUT = ROOT / "data/nirc/printed/a"
sys.path.insert(0, str(ROOT / "tools"))

import replay  # noqa: E402

LAWS = [
    "ra9224", "ra9238", "ra9243", "ra9294", "ra9334", "ra9337", "ra9361", "ra9504",
    "ra9648", "ra10001", "ra10021", "ra10026", "ra10351", "ra10378", "ra10653", "ra10864",
]

QUOTES = "\"“”"
CLAUSE_RE = re.compile(r"^(?:SECTION|SEC|Section|Sec)\.?\s*\.?\s*(\d+)\s*\.", re.I)
HEAD_RE = re.compile(r"^(?:SEC|Sec|SECTION|Section)\.?\s*(\d+(?:-[A-Za-z]+)?)\s*\.\s*(.*)$", re.S)
DASH_RE = re.compile(r"\s[-–—]+(?:\s|$)")
# A run of dots or ellipsis marks that leads to a rate: "less . . . . 5%", "years. . 1%".
LEADER_RE = re.compile(r"(?:\s*(?:\.|…)){2,}\s*(?=P?\d)|\s*…\s*(?=P?\d)")


def clean(fragment: str) -> str:
    text = re.sub(r"<CITE>.*?</CITE>", "", fragment, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return unicodedata.normalize("NFC", text)


def leaders(line: str) -> str:
    """A run of dots (or ellipsis marks) between a label and a rate becomes ' | '. A trailing run is dropped."""
    line = re.sub(r"(?:\s*(?:\.|…)){4,}\s*$", "", line)
    return LEADER_RE.sub(" | ", line)


def blocks(law: str) -> list[str]:
    """The page body as a list of blocks. A table row is its own block, cells joined by ' | '."""
    page = (SOURCES / f"{law}.html").read_bytes().decode("cp1252", errors="replace")
    out: list[str] = []
    # The page sits in a layout table; only a table with no table inside is data.
    for piece in re.split(r"(<table(?:(?!<table).)*?</table>)", page, flags=re.S | re.I):
        if piece.lower().startswith("<table"):
            for tr in re.findall(r"<tr[^>]*>(.*?)(?=<tr|</table)", piece, re.S | re.I):
                cells = [clean(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S | re.I)]
                if any(cells):
                    out.append("ROW " + " | ".join(cells))
            continue
        for inner in re.split(r"<p(?=[\s>])[^>]*>", piece, flags=re.I)[1:]:
            inner = re.split(r"</p>|<dir>|</dir>|<hr|</blockquote>", inner, flags=re.I)[0]
            text = clean(inner)
            if text:
                out.append(text)
    return out


def unquote(block: str) -> str:
    """Drop the opening quote mark of a quoted paragraph and the closing mark that has no opening mark in the paragraph."""
    if block.startswith("ROW "):
        # A quote mark can sit on the first or last cell of a table row. A cell of dots only fills the row.
        cells = [c.strip().lstrip(QUOTES) for c in block[4:].split(" | ")]
        cells[-1] = cells[-1].rstrip(QUOTES)
        return " | ".join(c for c in cells if c.strip(". …"))
    block = leaders(block.lstrip(QUOTES).lstrip())
    m = re.search(r"([\"”])(\.?)$", block)
    if m:
        # A closing mark counts when the paragraph holds one mark more than it opens.
        if m.group(1) == '"':
            odd = block.count('"') % 2 == 1
        else:
            odd = block.count("”") > block.count("“")
        if odd:
            block = block[: m.start()] + m.group(2)
            block = block.rstrip()
    if " | " in block:
        # Two table rows on one line: "5% "On any amount ... | 10%".
        block = re.sub(r"(%)\s*[" + QUOTES + r"](?=[A-Z])", r"\1\n", block)
        # The mark that ends the last row closes the whole quoted section.
        block = block.rstrip(QUOTES + " ")
    return block


def page_lines(law: str) -> list[str]:
    """Every block of the page with quote marks at both ends removed, the way edits quote it."""
    lines = []
    for b in blocks(law):
        line = unquote(b)
        lines.append(line)
    return lines


def clause_indexes(b: list[str]) -> list[int]:
    return [i for i, x in enumerate(b) if x[:1] not in QUOTES and not x.startswith("ROW ") and CLAUSE_RE.match(x)]


def regions(law: str) -> list[dict]:
    """The amendatory clauses of a law, each with its quoted blocks (quote marks removed)."""
    b = blocks(law)
    marks = clause_indexes(b)
    out = []
    for n, i in enumerate(marks):
        stop = marks[n + 1] if n + 1 < len(marks) else len(b)
        for j in range(i + 1, stop):
            if b[j].startswith(("Approved", "ROW ")) and not b[j - 1][:1] in QUOTES and j > i + 1 and b[j].startswith("Approved"):
                stop = j
                break
        body = b[i + 1 : stop]
        # The end of a region is the block that closes the quote.
        if body:
            lines = [unquote(x) for x in body]
        else:
            lines = []
        out.append({"index": i, "clause": b[i], "lines": lines, "raw": body})
    return out


def split_head(line: str):
    """('266-A', heading, text) from a printed section head, else None."""
    m = HEAD_RE.match(line)
    if not m:
        return None
    number, rest = m.group(1), m.group(2)
    d = DASH_RE.search(rest)
    if not d:
        return number, rest.strip(), ""
    return number, rest[: d.start()].strip(), rest[d.end() :].strip()


def sections_of(region: dict) -> list[dict]:
    """Split a region at each printed section head. Each item: id, heading, lines (text paragraphs)."""
    items: list[dict] = []
    for raw, line in zip(region["raw"], region["lines"]):
        head = split_head(line) if raw[:1] in QUOTES else None
        if head:
            number, heading, text = head
            items.append({"id": number, "heading": heading, "lines": [text] if text else []})
        elif items:
            items[-1]["lines"].append(line)
        else:
            items.append({"id": None, "heading": None, "lines": [line]})
    return items


MARK_RE = re.compile(r"\bx\s?x\s?x\b", re.I)


def marks(lines: list[str]) -> list[str]:
    """Normalize each "x x x" mark (printed "xxx", "x x x") and keep every line as printed, so the label and the
    punctuation around a mark stay on its line. A stray quote mark before a mark is dropped."""
    out: list[str] = []
    for line in lines:
        line = re.sub(r'\s*["\u201c\u201d]*\s*(?<![A-Za-z])x\s?x\s?x(?![A-Za-z])', lambda m: (" " if m.start() else "") + "x x x", line, flags=re.I)
        line = line.strip()
        if "x x x" in line:
            line = line.rstrip('"\u201c\u201d ')
        if not line.strip(" .,;:\u2014\u2013-"):
            continue
        # A mark that ends a long paragraph is its own elision line; a label or heading stays with it.
        head, mark, tail = line.partition(" x x x")
        if mark and len(head) > 60 and not tail:
            out.extend([head, "x x x"])
        else:
            out.append(line)
    return out


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def sort_key(art_id: str):
    num, _, suffix = art_id.partition("-")
    return (int(num), suffix.lower())


class Law:
    """One law's edits, built on the text in force just before it."""

    def __init__(self, law: str, state: list[dict]):
        self.law = law
        self.regs = {r["index"]: r for r in regions(law)}
        self.lines = page_lines(law)
        self.state = [dict(a) for a in state]
        self.edits: list[dict] = []
        self.fixes: list[dict] = []
        self.stats: list[str] = []

    def get(self, sec: str) -> dict:
        for a in self.state:
            if a["id"] == sec:
                return a
        raise KeyError(f"{self.law}: no section {sec}")

    def has(self, sec: str) -> bool:
        return any(a["id"] == sec for a in self.state)

    def push(self, edit: dict) -> None:
        old = self.get(edit["article"])["text"] if self.has(edit["article"]) else None
        self.state = replay.apply_edits(self.state, self.law, [edit])
        self.edits.append(edit)
        new = edit.get("text")
        if old and new:
            before = old.split("\n")
            after = new.split("\n")
            kept = sum(1 for p in after if p in before)
            self.stats.append(f"{edit['op']} {edit['article']}: {len(after)} paras, {kept} same as before, {len(before)} before")
        else:
            self.stats.append(f"{edit['op']} {edit['article']}")

    def items(self, idx: int) -> list[dict]:
        return sections_of(self.regs[idx])

    def put(
        self, sec: str, text: str, heading: str | None = None, after: str | None = None, partial: bool = False, note: str | None = None
    ) -> None:
        """Replace the section's text (insert it, with `after`, when it is new). The heading is kept when it only differs in case or punctuation.

        A second put on a section the law already edited changes that edit: one edit per section."""
        done = [e for e in self.edits if e["article"] == sec and e["op"] != "repeal"]
        if done:
            edit = done[0]
            edit["text"] = text
            self.mark(edit, partial, note)
            if heading is not None and (edit["op"] == "insert" or norm(heading) != norm(self.get(sec)["heading"])):
                edit["heading"] = heading
            target = self.get(sec)
            target["text"] = text
            if "heading" in edit:
                target["heading"] = edit["heading"]
            return
        if not self.has(sec):
            if after is None:
                after = self.previous(sec)
            edit = {"op": "insert", "article": sec, "after": after, "heading": heading, "text": text}
            self.mark(edit, partial, note)
            self.push(edit)
            return
        edit = {"op": "replace", "article": sec}
        if heading is not None and norm(heading) != norm(self.get(sec)["heading"]):
            edit["heading"] = heading
        edit["text"] = text
        self.mark(edit, partial, note)
        self.push(edit)

    @staticmethod
    def mark(edit: dict, partial: bool, note: str | None) -> None:
        if partial:
            edit["partial"] = True
        if note:
            edit["note"] = note

    def part(self, idx: int, sec: str | None = None, lines: list[str] | None = None, heading: bool = True, note: str | None = None) -> None:
        """A region that prints only part of a section: the printed lines are the edit, with each
        "x x x" mark on a line of its own. Nothing is merged with the text in force."""
        item = self.items(idx)[0]
        sec = sec or item["id"]
        text = "\n".join(marks(lines if lines is not None else item["lines"]))
        self.put(sec, text, item["heading"] if heading else None, partial=True, note=note)

    def previous(self, sec: str) -> str:
        """The id of the last existing section that sorts before `sec`."""
        before = [a["id"] for a in self.state if sort_key(a["id"]) < sort_key(sec)]
        return before[-1]

    def full(self, idx: int, only: set[str] | None = None) -> None:
        """Every printed section of a region is a whole new section."""
        for item in self.items(idx):
            if item["id"] is None or (only is not None and item["id"] not in only):
                continue
            self.put(item["id"], "\n".join(item["lines"]), item["heading"])

    def lines_of(self, idx: int, start: int = 0, stop: int | None = None) -> list[str]:
        """The text lines of a region's first section, from line `start`."""
        item = self.items(idx)[0]
        return item["lines"][start:stop]

    def splice(self, sec: str, start: str, end: str | None, new: list[str], heading: str | None = None) -> None:
        """Replace the paragraphs from the one that starts with `start` up to (not including) the one that starts with `end`."""
        paras = self.get(sec)["text"].split("\n")
        s = [i for i, p in enumerate(paras) if p.startswith(start)]
        if len(s) != 1:
            raise ValueError(f"{self.law} {sec}: start {start!r} matches {len(s)} paragraphs")
        e = len(paras)
        if end is not None:
            later = [i for i, p in enumerate(paras) if i > s[0] and p.startswith(end)]
            if not later:
                raise ValueError(f"{self.law} {sec}: end {end!r} not found")
            e = later[0]
        self.put(sec, "\n".join(paras[: s[0]] + new + paras[e:]), heading)

    def swap(self, sec: str, start: str, new: list[str] | str) -> None:
        """Replace the one paragraph that starts with `start`."""
        paras = self.get(sec)["text"].split("\n")
        s = [i for i, p in enumerate(paras) if p.startswith(start)]
        if len(s) != 1:
            raise ValueError(f"{self.law} {sec}: paragraph {start!r} matches {len(s)} paragraphs")
        new = [new] if isinstance(new, str) else new
        self.put(sec, "\n".join(paras[: s[0]] + new + paras[s[0] + 1 :]))

    def insert_after_para(self, sec: str, anchor: str, new: list[str]) -> None:
        """Add paragraphs after the paragraph that starts with `anchor`."""
        paras = self.get(sec)["text"].split("\n")
        s = [i for i, p in enumerate(paras) if p.startswith(anchor)]
        if len(s) != 1:
            raise ValueError(f"{self.law} {sec}: anchor {anchor!r} matches {len(s)} paragraphs")
        self.put(sec, "\n".join(paras[: s[0] + 1] + new + paras[s[0] + 1 :]))

    def repeal(self, sec: str) -> None:
        self.push({"op": "repeal", "article": sec})

    def fix(self, sec: str, frm: str, to: str, field: str = "text", source: str | None = None) -> None:
        self.fixes.append(
            {"article": sec, "from": frm, "to": to, **({"field": field} if field != "text" else {}), **({"source": source} if source else {})}
        )

    def typo(self, frm: str, to: str, source: str | None = None) -> None:
        """Fix a page misprint (a scan or typing slip, not the law's own wording) in the edit that holds it."""
        hit = [e["article"] for e in self.edits if frm in e.get("text", "")]
        if len(hit) != 1:
            raise ValueError(f"{self.law}: {frm!r} is in {len(hit)} edits")
        self.fix(hit[0], frm, to, source=source)

    def finish(self) -> dict:
        """Apply the corrections to the edits and return the edit file."""
        joined = "\n".join(self.lines)
        for fx in self.fixes:
            field = fx.get("field", "text")
            if joined.count(fx["from"]) != 1:
                raise ValueError(f"{self.law}: correction {fx['from']!r} occurs {joined.count(fx['from'])} times in the page")
            hit = [e for e in self.edits if e["article"] == fx["article"] and fx["from"] in e.get(field, "")]
            if not hit:
                raise ValueError(f"{self.law}: correction {fx['from']!r} not in an edit of {fx['article']}")
            for e in hit:
                e[field] = e[field].replace(fx["from"], fx["to"])
            # The corrected text is what the next law amends.
            art = self.get(fx["article"])
            art[field] = art[field].replace(fx["from"], fx["to"])
        data = {"law": self.law, "edits": self.edits}
        if self.fixes:
            data["corrections"] = self.fixes
        return data


RECIPES: dict = {}
STATS: dict[str, list[str]] = {}


def diff_report() -> None:
    build_all()
    for law_id, rows in STATS.items():
        print(f"## {law_id}")
        for row in rows:
            print("  " + row)


def recipe(law: str):
    def wrap(fn):
        RECIPES[law] = fn
        return fn

    return wrap


@recipe("ra9224")
def ra9224(w: Law) -> None:
    w.full(5)
    w.typo("row pf seats", "row of seats")


@recipe("ra9238")
def ra9238(w: Law) -> None:
    # Sec. 1 prints Sec. 108 without its head: the heading stays.
    w.put("108", "\n".join(w.lines_of(5)))
    w.full(25)
    w.full(58)
    w.full(69)
    w.typo("are exemp from", "are exempt from")


@recipe("ra9243")
def ra9243(w: Law) -> None:
    # Old Sec. 174 is deleted, old 175 to 180 move to 174 to 179 and a new 180 is inserted.
    # Every id from 174 to 180 holds new text (survey Gotchas), so each is a replace.
    old = {n: dict(w.get(n)) for n in ("174", "175", "176", "177", "178", "179", "180")}
    w.full(6)  # new 174 (old 175, amended)
    w.full(8)  # new 175 (old 176, amended)
    for new, was in (("176", "177"), ("177", "178"), ("178", "179")):
        w.put(new, old[was]["text"], old[was]["heading"])
    w.full(11)  # new 179 (old 180, amended)
    w.full(14)  # new 180
    w.full(16)
    w.full(18)
    w.full(20)


@recipe("ra9294")
def ra9294(w: Law) -> None:
    w.part(5, note="prints Sec. 27(D)(3) only")
    w.full(10)
    w.typo("or carmarked for remittance", "or earmarked for remittance")
    w.typo("Arrangements and Royaties.", "Arrangements and Royalties.")


@recipe("ra9361")
def ra9361(w: Law) -> None:
    w.part(5, "110", note="prints Sec. 110(B) only")


@recipe("ra9334")
def ra9334(w: Law) -> None:
    for idx in (5, 31, 53, 73, 86, 132, 141):
        w.full(idx)
    w.typo("shall indlude whisky", "shall include whisky")
    w.typo("proper classifcation", "proper classification")
    w.typo("a particuIar new brand", "a particular new brand")
    # Digits and words change here, so the E-Library copy (sources/elibrary-ra9334.html) is the second source.
    w.typo("but doesnot exceed Ten pesos (Pl0.00)", "but does not exceed Ten pesos (P10.00)", source="elibrary-ra9334")


@recipe("ra9337")
def ra9337(w: Law) -> None:
    for idx in (5, 40):
        w.full(idx)
    w.part(74, note="prints the chapeau, (A) and (B)(1) only; later paragraphs are not printed")
    for idx in (88, 120, 126, 150, 176, 199, 205, 212, 235, 242, 244, 258, 261, 272, 286, 305, 347, 351):
        w.full(idx)
    for frm, to in (
        ("in Subdection (A)", "in Subsection (A)"),
        ("for tbe fiscal year", "for the fiscal year"),
        ("spent equdly for", "spent equally for"),
        ("under 8ubsection (F)", "under Subsection (F)"),
        ("taxable aoods existing", "taxable goods existing"),
        ("tax base incases where", "tax base in cases where"),
        ("technicai advice", "technical advice"),
        ("Reveenue Collection Officer", "Revenue Collection Officer"),
        ("refined sugac release", "refined sugar release"),
        ("financial intermedieries", "financial intermediaries"),
        ("as transforting, handling", "as transporting, handling"),
    ):
        w.typo(frm, to)


@recipe("ra9504")
def ra9504(w: Law) -> None:
    for idx in (5, 12, 29, 36, 46, 58):
        w.part(idx)
    # "Over P5000,000" stays: the E-Library copy prints it the same way (lead for nirc-findings).


@recipe("ra9648")
def ra9648(w: Law) -> None:
    w.part(5)


@recipe("ra10001")
def ra10001(w: Law) -> None:
    w.full(5)
    w.full(9)


@recipe("ra10021")
def ra10021(w: Law) -> None:
    # The page cuts the first paragraph of (F) into three lines; the head's second line is not a paragraph.
    lines = w.lines_of(8)
    k = [i for i, x in enumerate(lines) if x.startswith("(F) Authority")][0]
    w.part(8, lines=["x x x"] + [" ".join(lines[k : k + 3])] + lines[k + 3 :], heading=False)
    w.full(31)
    w.full(35)


@recipe("ra10026")
def ra10026(w: Law) -> None:
    w.part(5)
    w.full(10)  # new Sec. 289-A


@recipe("ra10351")
def ra10351(w: Law) -> None:
    for idx in (5, 32, 56, 89, 104):
        w.full(idx)
    w.part(154, note="prints paragraph (A) only")
    w.part(159)
    w.part(166, "288", note="prints paragraphs (B) and (C) only")
    for frm, to in (
        ("increase shah apply", "increase shall apply"),
        ("shah mean", "shall mean"),
        ("it shah be the duty", "it shall be the duty"),
        ("tax administration,\u2019 cigarette", "tax administration, cigarette"),
    ):
        w.typo(frm, to)
    # Lawphil and the E-Library copy both print these; the signed scan (scan-ra10351) prints "(BIR)" and "(180)".
    w.typo("(B1R)", "(BIR)", source="scan-ra10351")
    w.typo("(] 80) days", "(180) days", source="scan-ra10351")


@recipe("ra10378")
def ra10378(w: Law) -> None:
    w.part(5)
    w.part(15)
    w.full(25)
    w.part(29)
    # Lawphil and the E-Library copy print "(3). International \u2013 Carrier. \u2014 An"; the signed scan (scan-ra10378) prints "(3) International Carrier. \u2013 An".
    w.typo("(3). International \u2013 Carrier. \u2014 An", "(3) International Carrier. \u2013 An", source="scan-ra10378")
    w.typo("\u2018Gross . Philippine Billings\u2019 means", "\u2018Gross Philippine Billings\u2019 means")


@recipe("ra10653")
def ra10653(w: Law) -> None:
    w.part(5)


@recipe("ra10864")
def ra10864(w: Law) -> None:
    w.part(5)


def build_all(upto: str | None = None) -> dict[str, dict]:
    """Build the edit files in effective-date order, each on the text the earlier laws left."""
    laws = {x["id"]: x for x in replay.amendments("nirc") if x["id"] in LAWS}
    base = replay.load(replay.base_path("nirc"))["articles"]
    state = base
    out: dict[str, dict] = {}
    for item in replay.law_order(list(laws.values())):
        law_id = item["id"]
        if law_id == upto:
            out["__state__"] = {"articles": state}
            return out
        if law_id not in RECIPES:
            continue
        work = Law(law_id, state)
        RECIPES[law_id](work)
        out[law_id] = work.finish()
        STATS[law_id] = work.stats
        state = work.state
    out["__state__"] = {"articles": state}
    return out


def show_state(upto: str, sec: str) -> None:
    """Print the paragraphs of a section as it stands just before a law."""
    art = [a for a in build_all(upto)["__state__"]["articles"] if a["id"] == sec][0]
    print(f"{sec} {art['heading']!r}")
    for n, p in enumerate((art["text"] or "").split("\n")):
        print(f"{n}: {p[:int(sys.argv[4]) if len(sys.argv) > 4 else 110]}")


def survey(law: str) -> None:
    for r in regions(law):
        print(f"[{r['index']}] {r['clause'][:170]}")
        for item in sections_of(r):
            first = item["lines"][0][:70] if item["lines"] else ""
            print(f"    id={item['id']} head={item['heading']!r} paras={len(item['lines'])} {first!r}")


def main(argv: list[str]) -> int:
    if argv and argv[0] == "survey":
        survey(argv[1])
        return 0
    if argv and argv[0] == "state":
        show_state(argv[1], argv[2])  # state LAW SEC [WIDTH]: SEC just before LAW
        return 0
    if argv and argv[0] == "diff":
        diff_report()
        return 0
    built = build_all()
    built.pop("__state__")
    for law_id, data in built.items():
        text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        path = OUT / f"{law_id}.json"
        if argv and argv[0] == "check":
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                print(f"out of date: {path}")
                return 1
            continue
        OUT.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print(f"{len(built)} laws, {sum(len(d['edits']) for d in built.values())} edits")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
