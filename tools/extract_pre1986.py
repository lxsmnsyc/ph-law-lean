"""Extract the edits of laws effective before 1986-02-25 into data/rpc/edits/pre/.

Usage:
  uv run python tools/extract_pre1986.py dump ID   print the cleaned paragraphs of a saved page
  uv run python tools/extract_pre1986.py write     write every data/rpc/edits/pre/<id>.json

Saved pages are read as data only. Output is deterministic.
"""

import html
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAWS = ROOT / "data/rpc/sources/laws"
LIST = ROOT / "data/rpc/amendments.json"
BASE = ROOT / "data/rpc/versions/1932-01-01.json"
OUT = ROOT / "data/rpc/edits/pre"
CUTOFF = "1986-02-25"


def clean(fragment: str) -> str:
    """Strip tags, entities and Lawphil markers, collapse whitespace, NFC."""
    text = re.sub(r"<cite>.*?</cite>", "", fragment, flags=re.S)
    text = re.sub(r"<br\s*/?>", " ", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = text.replace("\xa0", " ").replace("\xad", "")
    text = re.sub(r"\s+", " ", text).strip()
    return unicodedata.normalize("NFC", text)


def page_text(law_id: str) -> str:
    raw = (LAWS / f"{law_id}.html").read_bytes()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def table_rows(table_html: str) -> list[str]:
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)(?=<tr|</table)", table_html, re.S | re.I):
        cells = [clean(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S | re.I)]
        if any(cells):
            rows.append(" | ".join(cells))
    return rows


CHANROBLES_MARK = re.compile(
    r'<span style="color: ?#fff[fF]ff;[^"]*">[^<]*</span>'
    r'|<font color="#dadad2">\.?<font face="Botanical">'
    r"(?:<font[^>]*>[^<]*</font>|<span[^>]*>[^<]*</span>)</font></font>"
    r'|<font color="#dadad2"><font size="-2">\.</font></font>',
    re.S,
)


def chanrobles_paragraphs(page: str) -> list[str]:
    """ChanRobles pages: paragraphs end at <br>, <p>, <blockquote> or a hidden watermark."""
    start = page.find("WHEREAS")
    end = page.find("DONE in the City", start)
    if end < 0:
        end = page.find("Done in the City", start)
    body = CHANROBLES_MARK.sub("<br>", page[start:end])
    out = []
    for block in re.split(r"<br\s*/?>|</?p[^>]*>|</?blockquote>", body):
        para = clean(block)
        if para:
            out.append(para)
    return out


def paragraphs(law_id: str) -> list[str]:
    """Return the page body as cleaned paragraphs; a table row is one paragraph."""
    page = page_text(law_id)
    if "CHAN ROBLES" in page[:3000]:
        return chanrobles_paragraphs(page)
    start = page.find('<hr color="#000080"')
    end = page.find('<a class="id">')
    body = page[start if start >= 0 else 0 : end if end >= 0 else len(page)]
    out = []
    for piece in re.split(r"(<table.*?</table>)", body, flags=re.S | re.I):
        if piece.lower().startswith("<table"):
            out.extend(table_rows(piece))
            continue
        for block in re.split(r"<p[^>]*>|</p>|<br\s*/?>\s*<br\s*/?>", piece):
            para = clean(block)
            if para:
                out.append(para)
    return out


OPENER = re.compile(
    r"^[\"“'‘]*\s*(?:ART\.|Art\.|Article|ARTICLE|Sec\.)\s*(\d+(?:-[A-Za-z]+)?)\s*\.?\s*"
)
STOP = re.compile(
    r"^(?:Section|SECTION|Sec\.)\s*\d+[.\s]|^(?:\d+\. )?This (?:Decree|Act)\b"
    r"|^(?:Approved|Enacted|Done|DONE)\b"
)
DOT_DASH = re.compile(r"\s*\.\s*(?:-+|—+|–+)\s*")
QUOTES_OPEN = "\"“"
QUOTES_CLOSE = "\"”"


def apply_fixes(law_id: str, paras: list[str], fixes: list[tuple]) -> list[str]:
    """Apply OCR fixes to the page; each `from` must occur exactly once."""
    text = "\n".join(paras)
    for _article, old, new in fixes:
        count = text.count(old)
        if count != 1:
            raise ValueError(f"{law_id}: {old!r} occurs {count} times")
        text = text.replace(old, new)
    return text.split("\n")


def split_inline(para: str) -> list[str]:
    """Split a paragraph where a new quoted paragraph starts inside it."""
    return re.split(r"(?<=[.;:,])\s*[\"“](?=[A-Z0-9])|\s+[\"“](?=\d+\.\s)", para)


def strip_quotes(para: str) -> str:
    para = para.strip()
    while para and para[0] in QUOTES_OPEN:
        para = para[1:].lstrip()
    while para and para[-1] in QUOTES_CLOSE:
        para = para[:-1].rstrip()
    return para


def find_opener(paras: list[str], article: str, start: int = 0) -> int:
    for i in range(start, len(paras)):
        m = OPENER.match(paras[i])
        if m and m.group(1).upper() == article.upper():
            return i
    raise ValueError(f"no opener for article {article}")


def block(paras: list[str], first: int) -> list[str]:
    """Paragraphs from an opener up to the next opener or section line."""
    out = [paras[first]]
    for para in paras[first + 1 :]:
        if OPENER.match(para) or STOP.match(para):
            break
        out.append(para)
    return out


def split_heading(first: str, split_at: str | None, no_heading: bool) -> tuple[str | None, str]:
    rest = OPENER.sub("", first, count=1)
    if no_heading:
        return None, rest
    if split_at:
        head, sep, text = rest.partition(split_at)
        assert sep, split_at
        head = re.sub(r"[\s\-—–]+$", "", head)
        return head, split_at + text
    m = DOT_DASH.search(rest)
    if m and m.start() < 250:
        return rest[: m.start()].rstrip() + ".", rest[m.end() :]
    head, sep, text = rest.partition(". ")
    assert sep, rest[:80]
    return head + ".", text


def words(value: str | None) -> list[str]:
    return re.findall(r"[a-z0-9]+", (value or "").lower())


def extract(law: dict, cfg: dict, in_force: dict) -> tuple[list[dict], list[dict]]:
    law_id = law["id"]
    fixes = cfg.get("fix", [])
    paras = paragraphs(law_id)
    paras = apply_fixes(law_id, paras, fixes)
    for i in sorted(cfg.get("join", []), reverse=True):
        paras[i : i + 2] = [paras[i] + " " + paras[i + 1]]
    edits = []
    for change in law["changes"]:
        article, action = change["article"], change["action"]
        if action == "repeal":
            edits.append({"op": "repeal", "article": article})
            continue
        acfg = cfg.get(article, {})
        if "paras" in acfg:
            a, b = acfg["paras"]
            raw = paras[a:b]
            has_opener = bool(OPENER.match(raw[0])) and not acfg.get("no_opener")
        else:
            raw = block(paras, find_opener(paras, article))
            has_opener = True
        pieces = []
        for para in raw:
            if re.fullmatch(r"[x\s]+", para):
                continue
            pieces.extend(split_inline(para))
        heading = None
        if has_opener:
            heading, first = split_heading(
                strip_quotes(pieces[0]), acfg.get("split"), acfg.get("no_heading", False)
            )
            pieces = [first] + pieces[1:]
        new = [strip_quotes(p) for p in pieces]
        new = [p for p in new if p]
        if "prefix" in acfg:
            new[0] = acfg["prefix"] + new[0]
        if "build" in acfg:
            new = acfg["build"](new)
        old = in_force.get(article)
        if "partial" in acfg:
            cur = old["text"].split("\n")
            for step in acfg["partial"]:
                at = step["at"]
                if at == "end":
                    at = len(cur)
                elif isinstance(at, str):
                    hits = [i for i, p in enumerate(cur) if p.startswith(at)]
                    assert len(hits) == 1, (law_id, article, at, hits)
                    at = hits[0]
                if at < 0:
                    at = len(cur) + at
                a, b = step.get("new", (0, len(new)))
                cur[at : at + step["old"]] = new[a:b]
            new = cur
        edit = {"op": "replace" if action != "insert" else "insert", "article": article}
        if action == "insert":
            edit["after"] = acfg["after"]
            edit["heading"] = acfg.get("heading", heading or "")
        else:
            if "heading" in acfg:
                heading = acfg["heading"]
            if heading is not None and words(heading) != words(old["heading"]):
                edit["heading"] = heading
        edit["text"] = unicodedata.normalize("NFC", "\n".join(new))
        edits.append(edit)
    corrections = [{"article": a, "from": f, "to": t} for a, f, t in fixes]
    return edits, corrections


def pre_laws() -> list[dict]:
    laws = json.loads(LIST.read_text(encoding="utf-8"))["laws"]
    return [law for law in laws if law["effective"] < CUTOFF]


def apply_edits(in_force: dict, edits: list[dict]) -> None:
    for edit in edits:
        art = in_force.setdefault(edit["article"], {"heading": "", "text": None})
        if edit["op"] == "repeal":
            art["text"] = None
            continue
        art["text"] = edit["text"]
        if "heading" in edit:
            art["heading"] = edit["heading"]


def run() -> dict[str, dict]:
    base = json.loads(BASE.read_text(encoding="utf-8"))["articles"]
    in_force = {a["id"]: {"heading": a["heading"], "text": a["text"]} for a in base}
    out = {}
    for law in pre_laws():
        edits, corrections = extract(law, CONFIG.get(law["id"], {}), in_force)
        apply_edits(in_force, edits)
        data = {"law": law["id"], "edits": edits}
        if corrections:
            data["corrections"] = corrections
        out[law["id"]] = data
    return out


def pd970_build(paras: list[str]) -> list[str]:
    """PD 970 Sec. 1 gives no new article text. Its penalty clause and four acts
    become new closing paragraphs of the article in force (see log.md)."""
    clause = paras[0]
    start = clause.index("prision mayor or fine")
    end = clause.index("imposed upon:") + len("imposed upon:")
    return ["The penalty of " + clause[start:end]] + paras[1:5]


PD970 = {
    "paras": (5, 10),
    "no_opener": True,
    "build": pd970_build,
    "partial": [{"at": "end", "old": 0}],
}

# Per law: "fix" lists OCR fixes as (article, from, to), applied to the page text.
# Per article: "paras" (a, b) takes page paragraphs a..b-1 instead of the quoted
# block; "partial" splices the new paragraphs into the text in force, each step
# replacing "old" paragraphs at "at" (an index, or the paragraph that starts with
# that string) with new paragraphs "new" (a slice, default all); "split" marks
# where the text starts after the heading; "no_heading" when the law prints none.
CONFIG: dict[str, dict] = {
    "act4117": {
        "fix": [("80", "responsible parson", "responsible person")],
        "80": {"partial": [{"at": 0, "old": 1}]},
    },
    "ca52": {"fix": [("150", "records in' his", "records in his")]},
    "ca157": {"315": {"paras": (4, 5), "partial": [{"at": "3. Through", "old": 0}]}},
    "ca202": {
        "fix": [
            ("139", "attain by force; intimidation", "attain by force, intimidation"),
            ("142", "prision. correctional", "prision correctional"),
            ("154", "unlawful titterancex.--", "unlawful utterances.-"),
            ("154", "means of printing:,", "means of printing,"),
            ("154", "officially: or", "officially; or"),
            ("154", "real printer's rtnme. nr which", "real printer's name, or which"),
            ("154", "classified as anonymous,", "classified as anonymous."),
        ]
    },
    "ca217": {
        "fix": [
            ("61", "guilty aa principals", "guilty as principals"),
            ("61", "com posed", "composed"),
            ("61", "divisi ble", "divisible"),
            ("61", "grad uated", "graduated"),
            ("61", "the proper, divisible", "the proper divisible"),
            ("70", "Frision mayor", "Prision mayor"),
            ("70", "duration of ¦ perpetual", "duration of perpetual"),
            ("71", "shall.be taken", "shall be taken"),
            ("71", "SCALE NO. l", "SCALE NO. 1"),
            ("71", "Rechisifin temporal", "Reclusion temporal"),
        ]
    },
    "ca99": {
        "fix": [
            ("80", "relatives or-those", "relatives or those"),
            ("80", "able to do so,, in", "able to do so, in"),
        ]
    },
    "ca264": {
        "fix": [
            (
                "143",
                "the meeting of the prevent meeting of Assembly and Assembly and similar bodies",
                "the meeting of the Assembly and similar bodies",
            ),
        ]
    },
    "ca273": {
        "fix": [
            ("310", "next preceding, article", "next preceding article"),
            ("310", "domestice servant", "domestic servant"),
        ]
    },
    "ca417": {
        "join": [11],
        "fix": [
            ("302", "\"'Art. 302", "\"Art. 302"),
            ("302", "entrance or:egress", "entrance or egress"),
            ("302", "any wall,roof", "any wall, roof"),
            ("302", "If the:entrance", "If the entrance"),
            ("302", "next higher i in degree", "next higher in degree"),
            ("310", "theft shall.be punished", "theft shall be punished"),
        ],
    },
    "ca578": {"fix": [("152", "whether as in individual", "whether as an individual")]},
    "ra18": {
        "62": {"paras": (4, 5), "partial": [{"at": "For the purposes of this article", "old": 1}]},
        "294": {
            "paras": (21, 24),
            "partial": [
                {"at": "2. ", "old": 1, "new": (0, 1)},
                {"at": "4. ", "old": 1, "new": (1, 2)},
                {"at": "5. ", "old": 1, "new": (2, 3)},
            ],
        },
        "299": {"partial": [{"at": 0, "old": 9}]},
    },
    "ra47": {"80": {"partial": [{"at": 0, "old": 1}]}},
    # RA 373 quotes only the first paragraph of Art. 295. The RA 12 sentence on the
    # leader of the band stays (user decision at the replay gate, 2026-12-11).
    "ra373": {"295": {"partial": [{"at": 0, "old": 1}]}},
    "ra384": {
        "365": {"paras": (4, 5), "partial": [{"at": "In the imposition of these penalties", "old": 1}]}
    },
    "ra1060": {
        "fix": [("217", "personal uses.\"<<", "personal uses.\"")],
        "217": {"split": "Any public officer"},
    },
    "ra1790": {"fix": [("365", "maximum periodical shall", "maximum period shall")]},
    "ra1956": {
        "fix": [
            ("186", "penalty of prison correctional in its minimum period of a fine", "penalty of prision correctional in its minimum period or a fine"),
            ("186", "that of prison mayor", "that of prision mayor"),
        ]
    },
    "ra2060": {"fix": [("190", "cannabis satival", "cannabis sativa L.")]},
    "ra4363": {"fix": [("360", "the province of city", "the province or city")]},
    "ra4885": {"315": {"paras": (4, 5), "partial": [{"at": "d. By postdating", "old": 1}]}},
    "ra5438": {"14": {"paras": (4, 5), "partial": [{"at": "20. ", "old": 1}]}},
    "ra5465": {"fix": [("39", "penalty imposed by only a fine", "penalty imposed be only a fine")]},
    "ra5467": {
        "join": [7],
        "fix": [
            ("321", "When the \"arson consists", "When the arson consists"),
            ("321", "exceed 6/000 pesos", "exceed 6,000 pesos"),
            ("321", "(a.) If the value", "(a) If the value"),
            ("321", "located is a populated place", "located in a populated place"),
            ("326-B", "Prima fade evidence", "Prima facie evidence"),
        ],
        "326-A": {"after": "326"},
        "326-B": {"after": "326-A"},
    },
    "pd38": {"fix": [("135", "who promotes, maintenance, or heads", "who promotes, maintains, or heads")]},
    "pd767": {
        "294": {"paras": (10, 11), "no_opener": True, "prefix": "2. ", "partial": [{"at": "2. ", "old": 1}]}
    },
    "pd942": {
        "fix": [
            ("137", "Disloyalty of public officer or employees", "Disloyalty of public officers or employees"),
            ("142", "which lead to tend to stir", "which lead or tend to stir"),
        ],
        "142-A": {"after": "142"},
    },
    "pd960": {"fix": [("201", "give away of exhibit", "give away or exhibit")]},
    "pd970": {"138": PD970, "142": PD970},
    "pd1404": {
        "fix": [
            ("125", "or for as longs as", "or for as long as"),
            ("125", "talking into consideration", "taking into consideration"),
        ]
    },
    "pd1834": {
        "fix": [("144", "The penalty or prision", "The penalty of prision")],
        "142-B": {"after": "142-A", "no_heading": True},
    },
    "pd1974": {
        "fix": [
            ("142", "The penalty ofprision", "The penalty of prision"),
            ("141", "not exceeding 10,000 pesos,", "not exceeding 10,000 pesos."),
            ("146", "he is concerned, it to commit", "he is concerned, is to commit"),
        ],
        "142-B": {"no_heading": True},
    },
    "pd1996": {
        "fix": [
            ("135", "destroying property for committing", "destroying property or committing"),
            ("146", "to include in gathering", "to include a gathering"),
        ],
        "142-B": {"no_heading": True},
    },
    "bp873": {"fix": [("152", "agents of persons is authority", "agents of persons in authority")]},
}


def main() -> None:
    cmd = sys.argv[1]
    if cmd == "dump":
        for i, para in enumerate(paragraphs(sys.argv[2])):
            print(f"[{i}] {para}")
    elif cmd == "show":
        result = run()
        only = sys.argv[2:]
        for law_id, data in result.items():
            if only and law_id not in only:
                continue
            for edit in data["edits"]:
                print(f"== {law_id} {edit['op']} {edit['article']} | {edit.get('heading', '')}")
                if edit.get("text") is not None:
                    print(edit["text"])
    elif cmd == "write":
        OUT.mkdir(parents=True, exist_ok=True)
        for law_id, data in run().items():
            path = OUT / f"{law_id}.json"
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{len(pre_laws())} files")


if __name__ == "__main__":
    main()
