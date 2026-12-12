"""Extract the NIRC edits of RA 10963 (TRAIN) to RA 11635 into data/nirc/edits/b/.

Run: uv run python tools/extract_nirc_b.py             (write every file)
     uv run python tools/extract_nirc_b.py --check     (exit 1 if a file would change)
     uv run python tools/extract_nirc_b.py --dump STEM (print the page paragraphs, numbered)

Each law quotes the sections it changes as "Sec. N. Heading. - text". The edit
holds the text as the law prints it. Many laws print only the changed parts and
mark the rest with "x x x" (or "xxx", "x x -"). Those marks are kept, each as a
line "x x x" of its own, and the edit carries `"partial": true`; a later pass
merges them with the text in force once every era's edits exist. An edit for a
law that prints only a subsection with no marks is also `partial`. A repeal of
part of a section, with no quoted text, is a `replace` with text "x x x",
`partial` and a `note`.
"""

import html
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
NIRC = ROOT / "data/nirc"
OUT = NIRC / "printed/b"

LAWS = ["ra10963", "ra11213", "ra11256", "ra11346", "ra11467", "ra11534", "ra11590", "ra11635"]
MARK = "x x x"


# ---------------------------------------------------------------- page text


def clean(fragment: str) -> str:
    """Strip tags and entities, collapse whitespace, normalize to NFC."""
    text = re.sub(r"<cite>.*?</cite>", "", fragment, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return unicodedata.normalize("NFC", text)


BREAK = re.compile(r"<p\b[^>]*>|</p>|</?dir>|</?blockquote>|<hr[^>]*>|</?center>|</?div[^>]*>", re.I)


def source_path(stem: str) -> pathlib.Path:
    """A saved page: data/nirc/sources/ first, then this node's own sources folder."""
    for folder in (NIRC / "sources", OUT / "sources"):
        path = folder / f"{stem}.html"
        if path.is_file():
            return path
    raise FileNotFoundError(stem)


def page_text(stem: str) -> str:
    """A saved page decoded: Lawphil pages are cp1252, the E-Library page UTF-8."""
    raw = source_path(stem).read_bytes()
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def blocks(stem: str) -> list[str]:
    """The page body as paragraphs. A table row is one paragraph, cells joined by ' | '."""
    page = page_text(stem)
    body = page[page.find("enacted by the Senate") :]
    body = re.sub(r"<br\s*/?>", " ", body, flags=re.I)
    out: list[str] = []
    for piece in re.split(r"(<table\b.*?</table>)", body, flags=re.S | re.I):
        if piece[:6].lower() == "<table":
            for tr in re.findall(r"<tr[^>]*>(.*?)(?=<tr|</table)", piece, re.S | re.I):
                cells = [clean(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S | re.I)]
                if any(cells):
                    out.append(" | ".join(cells).strip())
            continue
        for part in BREAK.split(piece):
            text = clean(part)
            if text:
                out.append(text)
    return out


# ---------------------------------------------------------------- per-law config

# Per law:
# - "source": page stem when it is not the law id.
# - "corrections": (article, from, to) fixes to the printed text of that
#   section, applied before it is parsed. Each `from` occurs once in the page
#   (whitespace collapsed; a "\n" in `from` joins two page paragraphs).
# - "sections": per section id:
#     "act": the law quotes only a subsection, with no "Sec. N." line; take the
#            quoted text of this section of the amending law (partial);
#     "note": the law changes the section without quoting it (partial, text x x x).
CONFIG: dict[str, dict] = {
    "ra10963": {
        # The page prints the Sec. 181 heading under the number "Sec. 180" (a misprint, the
        # amending clause says Section 181). Taken by heading, so the text keeps as printed.
        "renumber": {("180", "Stamp Tax Upon Acceptance"): "181"},
        "corrections": [
            ("192", "Stamp Tax on Proms", "Stamp Tax on Proxies", "heading"),
            ("186", "Policies ofAnnuities", "Policies of Annuities", "heading"),
            ("150-B", "shall be crirninal1y liable", "shall be criminally liable"),
            ("149", "of the jitney type Jocally designed", "of the jitney type locally designed"),
            ("149", "within the freeoort zone shall be exempt from. excise tax", "within the freeport zone shall be exempt from excise tax"),
            ("151", "One hundred fifty pesos {₱150.00)", "One hundred fifty pesos (₱150.00)"),
            ("6", "The Commissioner is hereby -authorized", "The Commissioner is hereby authorized"),
            # Lawphil slips that the signed scan (scan-ra10963, pages of the ADB PDF) prints the other way.
            ("24", "Over ₱2,000,000 but not over ₱5,000,000 |", "Over ₱2,000,000 but not over ₱8,000,000 |", "text", "scan-ra10963"),
            ("33", "(a) Imposition of Tax. - Effective January 1, 2018", "(A) Imposition of Tax. - Effective January 1, 2018", "text", "scan-ra10963"),
        ],
        "sections": {},
    },
    "ra11213": {"sections": {}},
    "ra11256": {"source": "elib-ra11256", "sections": {}},
    "ra11346": {
        "corrections": [
            ("288-A", "tobacco farmers in p [anting alternative crops", "tobacco farmers in planting alternative crops"),
        ],
        "sections": {"288": {"note": "Sec. 15 repeals Subsections (B) and (C) of Sec. 288."}},
    },
    "ra11467": {
        "corrections": [
            ("109", "approved drugs and' medicines", "approved drugs and medicines"),
            ("141", "SEC. 141. Distilled Spirits-On distilled spirits", "SEC. 141. Distilled Spirits. - On distilled spirits", "heading"),
            ("141", "value-added tax) perproof; and", "value-added tax) per proof; and"),
            ("141", "shall he those with the highest", "shall be those with the highest"),
            ("144", "'\"Effective on January 1, 2020, Twenty-five pesos (P25.G0)", "Effective on January 1, 2020, Twenty-five pesos (P25.00)"),
            ("144", "twenty (20) unite or packaging", "twenty (20) units or packaging"),
            ("144", "'The rates of tax imposed under this Subsection, shall", "The rates of tax imposed under this Subsection, shall"),
            ("144", "Forty-two pesos (P42.G0)", "Forty-two pesos (P42.00)"),
            ("144", "Forty-seven pesos CP47.00) per- milliliter", "Forty-seven pesos (P47.00) per milliliter"),
            ("144", "''Provided, That the rates of tax", "Provided, That the rates of tax"),
            ("144", "Selling heated tobacco products to persons below twenty-one (21) years old shall he prohibited", "Selling heated tobacco products to persons below twenty-one (21) years old shall be prohibited"),
            ("263", "has not been p aid in accordance", "has not been paid in accordance"),
            ("263", "(P200,000.00}", "(P200,000.00)"),
            ("288-A", "Excise Tax on. Heated Tobacco", "Excise Tax on Heated Tobacco"),
            ("288-A", "Provided, farther, That", "Provided, further, That"),
            # Lawphil slips (the E-Library copy has most of them too) that the signed scan
            # (scan-ra11467) prints the other way.
            ("141", "\"(A.) Effective January 1, 2020", "\"(A) Effective January 1, 2020", "text", "scan-ra11467"),
            ("141", "twenty-two percent 22%) of the net retail price", "twenty-two percent (22%) of the net retail price", "text", "scan-ra11467"),
            ("141", "Fifty-two pesos (P59.00) per proof liter", "Fifty-two pesos (P52.00) per proof liter", "text", "scan-ra11467"),
            ("263", "(P100.000.00)", "(P100,000.00)", "text", "scan-ra11467"),
            ("265", "(P50,000,000,00)", "(P50,000,000.00)", "text", "scan-ra11467"),
            ("265", "(P500,000,000-00)", "(P500,000,000.00)", "text", "scan-ra11467"),
        ],
        "sections": {},
    },
    "ra11534": {
        "corrections": [
            # Words from another provision pasted into Sec. 28(A)(6)(c) on the page. The Official
            # Gazette copy (page 10 of the scan) prints "A final tax at the rate".
            ("28", "A final senior high schools, public higher education tax at the rate", "A final tax at the rate", "text", "og-ra11534"),
            ("25", "Four (4) years to less than five (50 years", "Four (4) years to less than five (5) years"),
            ("25", "Less than three (30 years", "Less than three (3) years"),
            ("27", "the end of the taxable yea.r,", "the end of the taxable year,"),
            ("290", "is herevy constituted", "is hereby constituted"),
            ("293", "(J) Other govenrment agencies", "(J) Other government agencies"),
        ],
        # Sec. 16 re-sections the old Titles XIII and XIV. The old Secs. 291 and 292 become
        # Secs. 312 and 313 (decision at nirc-replay).
        "sections": {"312": {"from_base": "291"}, "313": {"from_base": "292"}},
    },
    "ra11590": {"sections": {}},
    "ra11635": {"sections": {"27": {"act": "1"}}},
}


# ---------------------------------------------------------------- segmenting

ACT = re.compile(r"^(?:Section|SECTION|SEC\.?|Sec\.)\s*(\d+)\s*\.")
SEC = re.compile(r"^(?:Sec\.|SEC\.?|Section)\s*(\d+(?:-[A-Z])?)\s*[.:]?\s*(.*)$", re.S)
QUOTE = "\"“”"
ELIDE = re.compile(r"\bx\s?x\s?(?:x\b|-)")
STRUCT = re.compile(r"^[\"“]?\s*(TITLE|CHAPTER)\b")


def unquote(para: str) -> str:
    """Drop the opening quote of a quoted paragraph and an unmatched closing quote."""
    text = para.strip()
    text = re.sub(r"^[\"“]\s*", "", text)
    count = sum(text.count(q) for q in QUOTE)
    if text and text[-1] in "\"”" and count % 2 == 1:
        text = text[:-1].rstrip()
    elif text.endswith(("\".", "”.")) and count % 2 == 1:
        text = text[:-2] + "."
    return text


def split_inner(para: str) -> list[str]:
    """Some paragraphs hold several quoted ones: '- "(A) ... "(1) x x x'."""
    return [p for p in re.split(r"\s+[\"“](?=\s*\(|\s*x\s?x)", para) if p.strip()]


def is_structure(para: str) -> bool:
    """A Title or Chapter line, or its all-capitals name."""
    text = unquote(para)
    return bool(STRUCT.match(para)) or (bool(re.search(r"[A-Z]", text)) and not re.search(r"[a-z]", text) and len(text) < 150)


def act_sections(paras: list[str]) -> list[tuple[int, int]]:
    """(start, end) of each section of the amending law itself."""
    heads = [i for i, p in enumerate(paras) if ACT.match(p)]
    return [(h, heads[k + 1] if k + 1 < len(heads) else len(paras)) for k, h in enumerate(heads)]


def printed_sections(paras: list[str]) -> list[dict]:
    """Every Code section the page quotes, in order: {id, act, lines}."""
    found: list[dict] = []
    for start, end in act_sections(paras):
        act_head = paras[start]
        # Only sections that amend the Code; the repealing clauses quote other laws.
        if not re.search(r"National Internal Revenue|NIRC|same Code", act_head) or re.search(r"Repealing Clause|Amendatory Clause", act_head):
            continue
        current = None
        for i in range(start + 1, end):
            m = SEC.match(unquote(paras[i]))
            if m and paras[i].lstrip()[:1] in QUOTE + "S":
                current = {"id": m.group(1), "act": act_head, "lines": [paras[i]]}
                found.append(current)
            elif current is not None:
                current["lines"].append(paras[i])
    # Title and Chapter lines between sections belong to no section.
    for sec in found:
        while sec["lines"] and is_structure(sec["lines"][-1]):
            sec["lines"].pop()
    return found


def split_heading(rest: str) -> tuple[str | None, str]:
    """Split 'Heading. - text' into (heading, text). No heading when text starts with a label."""
    rest = re.sub(r"^[-–—]\s*", "", rest.strip())
    if rest.startswith("("):
        return None, rest
    m = re.match(r"(.+?)\s*(?:\.\s*[-–—]+|\s+[-–—]+|[–—])\s*(.*)$", rest, re.S)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return rest.strip(), ""


def finish_heading(heading: str) -> str:
    """Headings end in a period, as in the base text."""
    heading = heading.strip().rstrip(" -–—")
    return heading if heading.endswith((".", ",")) else heading + "."


LABELS = re.compile(r"^(?:\(\w{1,4}\)\s*)+$")
TAIL = re.compile(r"^[\s;:,.\-–—]*(?:(?:and|or)\b[\s;:,.]*)?$")


def mark_lines(paras: list[str]) -> list[str]:
    """Each elision is one line: the label before it and the punctuation after it, as printed.

    "(B) x x x; and" is one line. Words between a label and the mark ("(4) Tax on
    Branch Profits Remittances. - x x x") stay a line of their own before it.
    """
    out: list[str] = []
    for para in paras:
        pieces = ELIDE.split(para)
        if len(pieces) == 1:
            if para.strip() and para.strip() not in QUOTE:
                out.append(para.strip())
            continue
        label = ""
        for k, piece in enumerate(pieces):
            piece = piece.strip()
            if k > 0:
                piece = unquote(piece).strip()
            bare = piece.strip(QUOTE + " ")
            if k > 0 and TAIL.match(bare):
                # Punctuation and "and"/"or" after the mark belong to its line.
                tail = bare.strip()
                if tail:
                    out[-1] = out[-1] + (" " if tail[0].isalpha() else "") + tail
                piece = ""
            elif k > 0 and bare[:1] in ";:,.":
                # "x x x; (2) next": the punctuation stays on the mark line.
                out[-1] += bare[0]
                piece = bare[1:].strip()
            if k < len(pieces) - 1:
                if LABELS.match(piece):
                    label, piece = piece, ""
                elif piece:
                    out.append(piece)
                    piece = ""
                out.append((label + " " if label else "") + MARK)
                label = ""
            elif piece and piece not in QUOTE:
                out.append(piece)
    deduped: list[str] = []
    for line in out:
        if not (line == MARK and deduped and deduped[-1] == MARK):
            deduped.append(line)
    return deduped


def section_paras(lines: list[str]) -> tuple[str, str | None, list[str]]:
    """(id, heading, printed paragraphs) of one quoted section."""
    paras = []
    for line in lines:
        paras.extend(split_inner(line))
    paras = [p for p in (unquote(p) for p in paras) if p]
    m = SEC.match(paras[0])
    heading, first = split_heading(m.group(2))
    body = ([first] if first else []) + paras[1:]
    return m.group(1), heading, mark_lines(body)


# ---------------------------------------------------------------- edits


class ExtractError(ValueError):
    pass


def id_key(art: str) -> tuple:
    m = re.match(r"(\d+)(?:-([A-Z]))?$", art)
    return int(m.group(1)), m.group(2) or ""


def ids_before(law_id: str) -> list[str]:
    """Section ids in force just before the law: the base ids plus every listed insert of an earlier law."""
    laws = json.loads((NIRC / "amendments.json").read_text(encoding="utf-8"))["laws"]
    base = json.loads((NIRC / "instrument.json").read_text(encoding="utf-8"))["base"]["effective"]
    ids = [a["id"] for a in json.loads((NIRC / "versions" / f"{base}.json").read_text(encoding="utf-8"))["articles"]]
    for law in sorted(laws, key=lambda x: (x["effective"], x["id"])):
        if law["id"] == law_id:
            break
        ids += [c["article"] for c in law["changes"] if c["action"] == "insert"]
    return sorted(ids, key=id_key)


def base_section(art: str) -> dict:
    """The section as the base version holds it."""
    base = json.loads((NIRC / "instrument.json").read_text(encoding="utf-8"))["base"]["effective"]
    articles = json.loads((NIRC / "versions" / f"{base}.json").read_text(encoding="utf-8"))["articles"]
    return next(a for a in articles if a["id"] == art)


def apply_corrections(lines: list[str], art: str, corrections: list[dict], law_id: str) -> list[str]:
    for fix in corrections:
        if fix["article"] != art:
            continue
        joined = "\n".join(lines)
        if joined.count(fix["from"]) != 1:
            raise ExtractError(f"{law_id} Sec. {art}: correction must occur once: {fix['from']!r}")
        lines = joined.replace(fix["from"], fix["to"]).split("\n")
        fix["_used"] = True
    return lines


def extract(law_id: str) -> dict:
    config = CONFIG[law_id]
    stem = config.get("source", law_id)
    laws = json.loads((NIRC / "amendments.json").read_text(encoding="utf-8"))["laws"]
    law = next(x for x in laws if x["id"] == law_id)
    actions = {c["article"]: c["action"] for c in law["changes"]}
    ids = ids_before(law_id)
    paras = blocks(stem)
    corrections = []
    scan_fixes: list[dict] = []
    for fix in config.get("corrections", []):
        entry = {"article": fix[0], "from": fix[1], "to": fix[2]}
        if len(fix) > 3 and fix[3] != "text":
            entry["field"] = fix[3]
        if len(fix) > 4:
            entry["source"] = fix[4]
        corrections.append(entry)
    # Word fixes from a saved scan (nirc-post2021), applied after the ones above.
    sheet = NIRC / "sources" / "scan-fixes.json"
    if sheet.is_file():
        scan_fixes = json.loads(sheet.read_text(encoding="utf-8"))["laws"].get(law_id, [])
        corrections += scan_fixes
    edits = []
    seen = set()
    for sec in printed_sections(paras):
        # A correction may fix the printed section number, so match on the act's target too.
        target = {sec["id"]} | {f["article"] for f in corrections if f not in scan_fixes and f["from"] in "\n".join(sec["lines"])}
        lines = sec["lines"]
        for art_id in target:
            lines = apply_corrections(lines, art_id, corrections, law_id)
        art, heading, body = section_paras(lines)
        for (num, head), real in config.get("renumber", {}).items():
            if art == num and (heading or "").startswith(head):
                art = real
        where = f"{law_id} Sec. {art}"
        if art not in actions:
            raise ExtractError(f"{where}: printed but not listed (act: {sec['act'][:80]})")
        if art in seen:
            raise ExtractError(f"{where}: printed twice")
        seen.add(art)
        if not body:
            raise ExtractError(f"{where}: no text")
        partial = any(MARK in line for line in body)
        if actions[art] == "insert":
            if art in ids:
                raise ExtractError(f"{where}: insert but the id exists")
            if partial:
                raise ExtractError(f"{where}: new section with x x x")
            if not heading:
                raise ExtractError(f"{where}: new section with no heading")
            after = max((x for x in ids if id_key(x) < id_key(art)), key=id_key)
            ids = sorted(ids + [art], key=id_key)
            edit = {"op": "insert", "article": art, "after": after, "heading": finish_heading(heading), "text": "\n".join(body)}
        else:
            edit = {"op": "replace", "article": art}
            if heading:
                edit["heading"] = finish_heading(heading)
            edit["text"] = "\n".join(body)
            if partial:
                edit["partial"] = True
        edits.append(edit)
    # Sections the law changes without a "Sec. N." line.
    for art, action in actions.items():
        if art in seen:
            continue
        opts = config["sections"].get(art, {})
        if action == "repeal":
            edits.append({"op": "repeal", "article": art})
        elif "from_base" in opts:
            # Moved text (RA 11534 re-sections old Titles XIII and XIV): the base text of
            # another id, inserted under its new id.
            old = base_section(opts["from_base"])
            after = max((x for x in ids if id_key(x) < id_key(art)), key=id_key)
            ids = sorted(ids + [art], key=id_key)
            edits.append({"op": "insert", "article": art, "after": after, "heading": old["heading"], "text": old["text"]})
        elif "act" in opts:
            start, end = next((s, e) for s, e in act_sections(paras) if ACT.match(paras[s]).group(1) == opts["act"])
            body = mark_lines([unquote(p) for line in paras[start + 1 : end] for p in split_inner(line)])
            edits.append({"op": "replace", "article": art, "text": "\n".join(body), "partial": True})
        elif "note" in opts:
            edits.append({"op": "replace", "article": art, "text": MARK, "partial": True, "note": opts["note"]})
        else:
            raise ExtractError(f"{law_id} Sec. {art}: listed but not printed")
    for fix in corrections:
        if not fix.pop("_used", False):
            raise ExtractError(f"{law_id}: correction not applied: {fix}")
    out: dict = {"law": law_id, "edits": edits}
    if stem != law_id:
        out["source"] = stem
    if corrections:
        out["corrections"] = corrections
    return out


def dumps(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main(argv: list[str]) -> int:
    if argv[:1] == ["--dump"]:
        for i, para in enumerate(blocks(argv[1])):
            print(f"{i}: {para}")
        return 0
    stale = []
    total = 0
    for law_id in LAWS:
        data = extract(law_id)
        total += len(data["edits"])
        path = OUT / f"{law_id}.json"
        text = dumps(data)
        if "--check" in argv:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                stale.append(str(path.relative_to(ROOT)))
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    if "--check" in argv:
        for name in stale:
            print(f"out of date: {name}")
        return 1 if stale else 0
    print(f"wrote {len(LAWS)} files, {total} edits")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
