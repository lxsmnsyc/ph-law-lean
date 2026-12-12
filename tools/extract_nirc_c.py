"""Extract the NIRC edits of the laws of 2024 to 2026 into data/nirc/edits/c/.

Laws: RA 11976, 12001, 12023, 12066, 12079, 12214, 12235, 12253 and 12316. Each saved
page in data/nirc/sources/ quotes every new or amended Code section in full,
inside quotation marks, after a line such as "Section 34 of the National
Internal Revenue Code of 1997, as amended, is hereby amended to read as
follows:". This tool finds each quoted section and writes one edit-format file
per law.

Run: uv run python tools/extract_nirc_c.py [--check]
"""

import html
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data/nirc/sources"
OUT = ROOT / "data/nirc/printed/c"

LAWS = ["ra11976", "ra12001", "ra12023", "ra12066", "ra12079", "ra12214", "ra12235", "ra12253", "ra12316"]

BLOCK_TAG = re.compile(r"<(/?)(p|blockquote|dir|table|tr|td|th|br|hr|li|ul|ol|center|div)(?=[\s>/])[^>]*>", re.I)


def page(law: str) -> str:
    return (SOURCES / f"{law}.html").read_bytes().decode("cp1252", errors="replace")


def clean(fragment: str) -> str:
    """Strip tags and entities, collapse whitespace, NFC."""
    text = re.sub(r"<cite>.*?</cite>", "", fragment, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return unicodedata.normalize("NFC", text)


def table_spans(body: str) -> list[tuple[int, int]]:
    """Spans of data tables: tables that hold no paragraph and no other table."""
    stack = []
    spans = []
    for m in re.finditer(r"<(/?)table\b[^>]*>", body, re.I):
        if not m.group(1):
            stack.append(m.start())
        elif stack:
            start = stack.pop()
            inner = body[start : m.end()]
            if not re.search(r"<p[\s>]", inner, re.I) and inner.lower().count("<table") == 1:
                spans.append((start, m.end()))
    return sorted(spans)


def table_rows(table: str) -> list[list[str]]:
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)(?=<tr|</table)", table, re.S | re.I):
        cells = [clean(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S | re.I)]
        while cells and not cells[-1]:
            cells.pop()
        if any(cells):
            rows.append(cells)
    return rows


def blocks(law: str) -> list[dict]:
    """The page body as blocks in order.

    A paragraph is {"kind": "p", "html", "text", "depth"}, where depth counts the
    open <blockquote> elements. A data table is {"kind": "table", "rows", "depth"}.
    """
    raw = page(law)
    body = raw[raw.lower().find("<body") :]
    out = []
    pos = 0
    depth = 0

    def flush(fragment: str) -> None:
        text = clean(fragment)
        if text:
            out.append({"kind": "p", "html": fragment, "text": text, "depth": depth})

    for start, end in table_spans(body) + [(len(body), len(body))]:
        segment = body[pos:start]
        last = 0
        for m in BLOCK_TAG.finditer(segment):
            flush(segment[last : m.start()])
            last = m.end()
            if m.group(2).lower() == "blockquote":
                depth += -1 if m.group(1) else 1
        flush(segment[last:])
        if start < len(body):
            rows = table_rows(body[start:end])
            if rows:
                out.append({"kind": "table", "rows": rows, "depth": depth})
        pos = end
    return out


# Fixes to the saved pages. Each `from` occurs once in the page's cleaned
# paragraph text. Only transcription errors and misprinted section numbers are
# fixed: the law's own wording, typos and heading capitals stay as printed
# (review rule R1), unless a second copy prints the corrected form. A fix with a
# `source` names the saved signed scan (data/nirc/sources/scan-<law>.pdf) that
# prints it. A slip that the scan also prints is a lead for nirc-findings.
CORRECTIONS: dict[str, list[dict]] = {
    "ra11976": [
        # Act Sec. 22 amends Sec. 114; the quoted header prints 144. Number only.
        # The signed scan (scan-ra11976) also prints "Return and Payment" (capital R) here.
        {"article": "114", "from": '"Section 144. return and Payment', "to": '"Section 114. Return and Payment', "source": "scan-ra11976"},
        # Act Sec. 24 amends Sec. 116; the quoted header prints 16. Number only.
        {"article": "116", "from": '"Section 16. Tax on Persons', "to": '"Section 116. Tax on Persons'},
        {"article": "236", "field": "heading", "from": "Section 236. Registration, Requirements.", "to": "Section 236. Registration Requirements.", "source": "scan-ra11976"},
        {"article": "269", "from": '"Section 269. violations Committed', "to": '"Section 269. Violations Committed', "source": "scan-ra11976"},
        {"article": "21", "from": "Less than Three million pesos (P3,000.00)", "to": "Less than Three million pesos (P3,000,000)", "source": "scan-ra11976"},
        {"article": "21", "from": "Three million pesos (P3,000.00) to less than Twenty million pesos (P20,000.00)", "to": "Three million pesos (P3,000,000) to less than Twenty million pesos (P20,000,000)", "source": "scan-ra11976"},
        {"article": "21", "from": "Twenty million pesos (P20,000.00) to less than One billion pesos (P1,000,000.00)", "to": "Twenty million pesos (P20,000,000) to less than One billion pesos (P1,000,000,000)", "source": "scan-ra11976"},
        {"article": "21", "from": "One billion pesos (P1,000,000.00) and above", "to": "One billion pesos (P1,000,000,000) and above", "source": "scan-ra11976"},
    ],
    "ra12023": [
        {"article": "108", "field": "heading", "from": "and the Use of Lease of Properties", "to": "and the Use or Lease of Properties", "source": "scan-ra12023"},
        {"article": "109", "from": '"(C) x x x."', "to": '"(CC) x x x."', "source": "scan-ra12023"},
        {"article": "114", "field": "heading", "from": "Return and payment of Value-Added Tax", "to": "Return and Payment of Value-Added Tax", "source": "scan-ra12023"},
    ],
    "ra12066": [
        {"article": "106", "from": "shall be subject to zero percent (5%) rate", "to": "shall be subject to zero percent (0%) rate", "source": "scan-ra12066"},
    ],
    "ra12316": [
        {"article": "148", "field": "heading", "from": "Manufactures Oils and Other Fuels", "to": "Manufactured Oils and Other Fuels", "source": "scan-ra12316"},
    ],
    "ra12253": [
        {"article": "151-D", "field": "heading", "from": "Monitoring an d Audit", "to": "Monitoring and Audit"},
        {"article": "34", "from": "No declaration shall be allowed", "to": "No deduction shall be allowed", "source": "scan-ra12253"},
    ],
}

def scan_fixes(law: str) -> list[dict]:
    """Word fixes from data/nirc/sources/scan-fixes.json (nirc-post2021): a saved scan prints the corrected form."""
    path = SOURCES / "scan-fixes.json"
    return json.loads(path.read_text(encoding="utf-8"))["laws"].get(law, []) if path.is_file() else []


def corrections_for(law: str) -> list[dict]:
    return CORRECTIONS.get(law, []) + scan_fixes(law)


# Changes the page states without quoting any text. RA 11976 Sec. 5: "Section
# 34(K) ... is repealed, and the succeeding paragraph is renumbered
# accordingly." The law prints no text of Sec. 34, so the edit carries only the
# elision mark; nirc-replay merges it with the text in force (outcome.md).
# Each entry is (Act section number, edit); the edit goes where that Act
# section stands in the page.
UNQUOTED: dict[str, list[tuple[int, dict]]] = {
    "ra11976": [
        (
            5,
            {
                "op": "replace",
                "article": "34",
                "text": "x x x",
                "partial": True,
                "note": "repeals (K) and reletters the next paragraph: \"Section 34(K) of the National Internal Revenue Code of 1997, as amended, is repealed, and the succeeding paragraph is renumbered accordingly.\"",
            },
        )
    ],
    # RA 12001 Sec. 38(c): "Section 6(e) of RA No. 8424, otherwise known as the
    # 'National Internal Revenue Code of 1997', as amended" is repealed. Only
    # paragraph (E) goes; no text of Sec. 6 is printed. Sec. 38 also amends
    # Secs. 24(D), 27(d)(5) and 88(b) "insofar as they are inconsistent": an
    # implied change, so no edit (finding lead).
    "ra12001": [
        (
            38,
            {
                "op": "replace",
                "article": "6",
                "text": "x x x",
                "partial": True,
                "note": "repeals paragraph (E): \"Section 6(e) of RA No. 8424, otherwise known as the 'National Internal Revenue Code of 1997', as amended\" is repealed (Sec. 38(c)).",
            },
        )
    ],
}

# Shared convention of the nirc edit nodes (edit-format v2.2): an edit whose
# text is not the whole section carries "partial": true. Each elision is the
# printed line that holds `x x x`, with the label and punctuation the law prints
# around it, as printed. The merge with the text in force happens after all eras
# land.
# Partial sections the law prints without any elision mark.
PARTIAL_UNMARKED = {("ra12023", "288")}  # only the new paragraph (H) is printed


ACT_HEAD = re.compile(r"^(?:SECTION|Section|SEC\.|Sec\.)\s*(\d+)\.")
CODE_HEAD = re.compile(r'^["“]?\s*(?:SECTION|Section|SEC\.|Sec\.)\s*(\d+(?:-[A-Z])?)\.\s*(.*)$', re.S)
HEAD_SPLIT = re.compile(r"^(.*?\.)\s*[-–—]+\s*(.*)$", re.S)
QUOTES = '"“”'


def corrected_blocks(law: str) -> list[dict]:
    """The page's blocks with this law's corrections applied (each `from` once)."""
    out = [dict(b) for b in blocks(law)]
    for fix in corrections_for(law):
        # A fix may hit a paragraph or a cell of a table (RA 11976 Sec. 21).
        hits = []
        for b in out:
            if b["kind"] == "p":
                hits += [(b, None, None)] * b["text"].count(fix["from"])
            else:
                for ri, row in enumerate(b["rows"]):
                    for ci, cell in enumerate(row):
                        hits += [(b, ri, ci)] * cell.count(fix["from"])
        if len(hits) != 1:
            raise ValueError(f"{law}: correction {fix['from']!r} occurs {len(hits)} times")
        b, ri, ci = hits[0]
        if ri is None:
            b["text"] = b["text"].replace(fix["from"], fix["to"])
        else:
            b["rows"] = [list(r) for r in b["rows"]]
            b["rows"][ri][ci] = b["rows"][ri][ci].replace(fix["from"], fix["to"])
    return out


def act_sections(law: str) -> list[list[dict]]:
    """Split the law's blocks into its own sections (Section 1, 2, ...)."""
    sections: list[list[dict]] = []
    expected = 1
    for b in corrected_blocks(law):
        if b["kind"] == "p":
            m = ACT_HEAD.match(b["text"])
            if m and int(m.group(1)) == expected:
                sections.append([])
                expected += 1
            elif b["text"].startswith("Approved,"):
                break
        if sections:
            sections[-1].append(b)
    return sections


def strip_quotes(para: str) -> str:
    """Drop an opening quote that has no closing partner in the paragraph.

    Some pages open every quoted paragraph with a quote mark. A paragraph that
    starts with a quoted term ("x" means ...) has an even count and is kept.
    """
    if para[:1] in QUOTES and sum(para.count(q) for q in QUOTES) % 2 == 1:
        return para[1:].lstrip()
    return para


def block_text(b: dict) -> str:
    if b["kind"] == "table":
        return "\n".join(" | ".join(row) for row in b["rows"])
    return b["text"]


def code_sections(body: list[dict]) -> list[tuple[str, str, str]]:
    """The quoted Code sections in one Act section, as (id, heading, text)."""
    found = []
    current = None
    for b in body[1:]:
        m = CODE_HEAD.match(b["text"]) if b["kind"] == "p" else None
        if m:
            current = {"id": m.group(1), "first": m.group(2), "rest": []}
            found.append(current)
        elif current is not None:
            current["rest"].append(b)
    out = []
    for sec in found:
        rest = list(sec["rest"])
        first = sec["first"]
        # The closing quote ends the last paragraph of the section.
        if rest and rest[-1]["kind"] == "p":
            rest[-1] = dict(rest[-1], text=rest[-1]["text"].rstrip().rstrip(QUOTES).rstrip())
        elif not rest:
            first = first.rstrip().rstrip(QUOTES).rstrip()
        hm = HEAD_SPLIT.match(first)
        if not hm:
            raise ValueError(f"no heading in {first[:60]!r}")
        heading, lead = hm.group(1).strip(), hm.group(2).strip()
        paras = [lead] if lead else []
        for b in rest:
            paras.append(strip_quotes(block_text(b)) if b["kind"] == "p" else block_text(b))
        text = "\n".join(p for p in paras if p)
        out.append((sec["id"], heading, unicodedata.normalize("NFC", text)))
    return out


def changes(law: str) -> dict[str, str]:
    data = json.loads((ROOT / "data/nirc/amendments.json").read_text(encoding="utf-8"))
    entry = next(x for x in data["laws"] if x["id"] == law)
    return {c["article"]: c["action"] for c in entry["changes"]}


def previous_id(art: str) -> str:
    """For an insert: the id it follows. 151-B follows 151-A; 135-A follows 135."""
    base, _, suffix = art.partition("-")
    if suffix and suffix != "A":
        return f"{base}-{chr(ord(suffix) - 1)}"
    return base


def extract(law: str) -> dict:
    wanted = changes(law)
    edits = []
    unquoted = dict(UNQUOTED.get(law, []))
    for number, body in enumerate(act_sections(law), start=1):
        if number in unquoted:
            edits.append(unquoted.pop(number))
        for art, heading, text in code_sections(body):
            action = wanted.get(art)
            if action is None:
                raise ValueError(f"{law}: quoted Sec. {art} is not in amendments.json")
            if action == "insert":
                edit = {"op": "insert", "article": art, "after": previous_id(art), "heading": heading, "text": text}
            else:
                edit = {"op": "replace", "article": art, "heading": heading, "text": text}
            if "x x x" in text or (law, art) in PARTIAL_UNMARKED:
                edit["partial"] = True
            edits.append(edit)
    if unquoted:
        raise ValueError(f"{law}: no Act section {sorted(unquoted)}")
    seen = [e["article"] for e in edits]
    if sorted(seen) != sorted(wanted) or len(set(seen)) != len(seen):
        raise ValueError(f"{law}: edits {sorted(seen)} do not match changes {sorted(wanted)}")
    out = {"law": law, "edits": edits}
    if corrections_for(law):
        out["corrections"] = corrections_for(law)
    return out


def dumps(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main(argv: list[str]) -> int:
    check = argv == ["--check"]
    if argv and not check:
        sys.exit(__doc__)
    stale = []
    OUT.mkdir(parents=True, exist_ok=True)
    for law in LAWS:
        path = OUT / f"{law}.json"
        text = dumps(extract(law))
        if check:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                stale.append(path)
        else:
            path.write_text(text, encoding="utf-8")
    for path in stale:
        print(f"out of date: {path.relative_to(ROOT)}")
    if not check:
        print(f"wrote {len(LAWS)} files")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
