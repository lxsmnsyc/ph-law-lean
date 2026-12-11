"""Extract the edits of laws effective on or after 1986-02-25 into data/rpc/edits/post/.

Deterministic. Reads the saved pages in data/rpc/sources/laws/ and writes one JSON file per law.
Run: uv run python tools/extract_post1986.py
Text copied from a page keeps the page's words. Fixes go in each file's `corrections`.
"""

import html
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data/rpc/sources/laws"
OUT = ROOT / "data/rpc/edits/post"
BASE = ROOT / "data/rpc/versions/1932-01-01.json"

# Markers Lawphil injects into page text.
MARKERS = re.compile(
    r"1[aâ][шw]phi1|[ℒᏞ]αwρhi৷|\(awÞhi\(|1a⍵⍴h!1|lawphi1\.net|\(awÞhi\(|<<"
)

ARTICLE_START = re.compile(r'^"?\s*(?:Art(?:icle|\.)?|ART(?:ICLE|\.)?)\s*(\d+(?:-?[A-Za-z]+)?)\s*[.\-–]', re.I)
BLOCK_END = re.compile(
    r'^"?\s*(?:(?:Art(?:icle|\.)?|ART(?:ICLE|\.)?)\s*\d|Section\b|SECTION\b|Sec\.|SEC\.|Chapter\b|Done\b|DONE\b|Approved\b|The Lawphil)'
)
SEPARATOR = re.compile(r"\s*[-–—]\s+")


def page_lines(law: str) -> list[str]:
    """Return the text lines of a saved page, one per paragraph, markers removed."""
    raw = (SOURCES / f"{law}.html").read_bytes()
    try:
        page = raw.decode("utf-8")
    except UnicodeDecodeError:
        page = raw.decode("cp1252", errors="replace")
    page = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", page, flags=re.S)
    page = re.sub(r"\s*\n\s*", " ", page)
    page = re.sub(r"</(p|div|tr|h\d|li|blockquote|dir)>|<br\s*/?>|<p[^>]*>", "\n", page)
    page = re.sub(r"</t[dh]>", " | ", page)
    page = re.sub(r"<[^>]+>", "", page)
    page = html.unescape(page).replace("\xa0", " ")
    page = MARKERS.sub("", page)
    lines = []
    for line in page.split("\n"):
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            lines.append(unicodedata.normalize("NFC", line))
    return lines


def clean_line(line: str) -> str:
    """Strip the paragraph-opening quote and a closing quote."""
    if line.startswith('"'):
        line = line[1:]
    if line.endswith('"') and line.count('"') % 2 == 1:
        line = line[:-1]
    return line.strip()


def split_head(rest: str, heading: str | None) -> tuple[str, str]:
    """Split 'Heading. - text' into heading and the start of the text."""
    if heading is not None:
        if not rest.startswith(heading):
            raise ValueError(f"heading override {heading!r} not at {rest[:60]!r}")
        return heading, rest[len(heading):].lstrip(" -–—.").strip()
    # A separator after a period, else the first separator.
    match = re.search(r"(?<=\.)\s*[-–—]\s*", rest)
    if match is None:
        match = SEPARATOR.search(rest)
    if match is None:
        raise ValueError(f"no heading separator in {rest[:80]!r}")
    head = rest[: match.start()].strip()
    if not head.endswith("."):
        head += "."
    return head, rest[match.end():].strip()


def article_block(lines: list[str], src_id: str, heading: str | None = None):
    """Return (heading, text) for the article starting at the first line that opens src_id."""
    pat = re.compile(
        r'^"?\s*(?:Art(?:icle|\.)?|ART(?:ICLE|\.)?)\s*' + re.escape(src_id) + r"(?![\w-])\s*[.\-–]?\s*", re.I
    )
    for i, line in enumerate(lines):
        match = pat.match(line)
        if match:
            break
    else:
        raise ValueError(f"article {src_id} not found")
    first = pat.sub("", clean_line(line), count=1)
    head, text_start = split_head(first, heading)
    body = [text_start] if text_start else []
    for line in lines[i + 1:]:
        if BLOCK_END.match(line):
            break
        body.append(clean_line(line))
    return head, "\n".join(body)


def fix_text(text: str) -> str:
    return unicodedata.normalize("NFC", text)


class Law:
    """Collects the edits and corrections of one law."""

    def __init__(self, law_id: str, page: str | None = None):
        self.id = law_id
        self.lines = page_lines(page or law_id)
        self.edits: list[dict] = []
        self.corrections: list[dict] = []
        self.texts: dict[str, tuple[str, str]] = {}

    def add(self, article, op="replace", src_id=None, heading=None, after=None, fixes=(), keep_heading=True):
        head, text = article_block(self.lines, src_id or article, heading)
        for fix in fixes:
            # (old, new), (old, new, source) or ("heading", old, new, source)
            field = "text"
            if fix[0] == "heading":
                field, fix = "heading", fix[1:]
            old, new, *rest = fix
            target = head if field == "heading" else text
            if target.count(old) != 1:
                raise ValueError(f"{self.id} {article}: {old!r} occurs {target.count(old)} times")
            target = target.replace(old, new)
            if field == "heading":
                head = target
            else:
                text = target
            entry = {"article": article, "from": old, "to": new}
            if field == "heading":
                entry["field"] = "heading"
            if rest:
                entry["source"] = rest[0]
            self.corrections.append(entry)
        self.put(article, op, head, text, after, keep_heading)

    def put(self, article, op, head, text, after=None, keep_heading=True):
        edit = {"op": op, "article": article}
        if op == "insert":
            edit["after"] = after
        if keep_heading:
            edit["heading"] = head
        edit["text"] = fix_text(text.strip())
        self.edits.append(edit)
        self.texts[article] = (head, edit["text"])

    def repeal(self, article):
        self.edits.append({"op": "repeal", "article": article})

    def write(self):
        data = {"law": self.id, "edits": self.edits}
        if self.corrections:
            data["corrections"] = self.corrections
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{self.id}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def base_articles() -> dict:
    return {a["id"]: a for a in json.loads(BASE.read_text(encoding="utf-8"))["articles"]}


def source_text(law: str) -> str:
    return "\n".join(page_lines(law)).replace('"', "")


def main() -> int:
    base = base_articles()
    made: dict[str, Law] = {}

    # EO 62
    law = made["eo62"] = Law("eo62")
    law.add("235", heading="Maltreatment of prisoners.", fixes=[("or damaged caused", "or damage caused", "elib-eo62")])

    # RA 1083 / EO 191 and EO 187 restores: see restore_texts below.
    from_post = restore_texts(base)

    law = made["eo191"] = Law("eo191")
    head, text = from_post["125"]
    law.put("125", "replace", head, text)

    law = made["eo187"] = Law("eo187")
    law.repeal("142-A")
    law.repeal("142-B")
    for art in ["135", "136", "137", "138", "140", "141", "142", "143", "144", "146", "147", "177", "178", "179"]:
        head, text = from_post[art]
        law.put(art, "replace", head, text)

    # EO 214
    law = made["eo214"] = Law("eo214")
    law.add("29", heading="Period of preventive imprisonment deducted from term of imprisonment.")

    # EO 272
    law = made["eo272"] = Law("eo272")
    law.add("125", heading="Delay in the delivery of detained persons to the proper judicial authorities.", fixes=[("informed of the caused of his detention", "informed of the cause of his detention", "elib-eo272")])

    # RA 6968
    law = made["ra6968"] = Law("ra6968")
    law.add("134", fixes=[("\"he crime of rebellion", "The crime of rebellion"), ("prerogatives.\"", "prerogatives.")])
    law.add("134-A", op="insert", after="134", heading="Coup D′ÉTAT. – How committed.")
    law.add("135")
    law.add("136")

    # RA 7659
    law = made["ra7659"] = Law("ra7659")
    law.add("27")
    law.add("47")
    law.add("62")
    law.add("81")
    law.add("83")
    law.add("114")
    law.add("122")
    law.add("123")
    law.add("211-A", op="insert", after="211")
    law.add("246", fixes=[("legitimate of illegitimate", "legitimate or illegitimate")])
    law.add("248")
    law.add("255")
    law.add("267")
    law.add("294", heading="Robbery with violence against or intimidation of persons - Penalties.", fixes=[("subdivision I of Article 263", "subdivision 1 of Article 263")])
    law.add("320")
    law.add("335")

    # RA 7890
    law = made["ra7890"] = Law("ra7890")
    law.add("286", fixes=[("the penalty of prision correccional and a fine", "The penalty of prision correccional and a fine")])

    # RA 8177
    law = made["ra8177"] = Law("ra8177")
    law.add("81")

    # RA 8353
    law = made["ra8353"] = Law("ra8353")
    law.add("266-A", op="insert", after="266", src_id="266-A", fixes=[])
    law.add("266-B", op="insert", after="266-A", fixes=[
        ("heading", "Penalty.", "Penalties.", "elib-ra8353"),
        ("l) When the victim is under eighteen", "1) When the victim is under eighteen"),
        ("occasion ofthe rape, homicide is committed, the penalty shall be death", "occasion of the rape, homicide is committed, the penalty shall be death"),
        ("occasion ofthe rape, homicide is committed, the penalty shall be reclusion perpetua", "occasion of the rape, homicide is committed, the penalty shall be reclusion perpetua"),
        ("Reclusion temporal shall be imposed if the rape", "Reclusion temporal shall also be imposed if the rape"),
    ])
    law.add("266-C", op="insert", after="266-B", fixes=[("valid marriage between the offended party", "valid marriage between the offender and the offended party")])
    law.add("266-D", op="insert", after="266-C")
    law.repeal("335")

    # RA 8293
    law = made["ra8293"] = Law("ra8293")
    law.repeal("188")
    law.repeal("189")

    # RA 10159, RA 10158
    law = made["ra10159"] = Law("ra10159")
    law.add("39", fixes=[("imposed be prision correctional or arresto", "imposed be prision correccional or arresto", "elib-ra10159"), ("higher than prision correctional, no subsidiary", "higher than prision correccional, no subsidiary", "elib-ra10159"), ("improve.\" (As amended by Republic Act No. 5465, which lapsed into law on April 21, 1969.)", "improve.")])
    law = made["ra10158"] = Law("ra10158")
    law.add("202")

    # RA 10592
    law = made["ra10592"] = Law("ra10592")
    law.add("29")
    for art in ["94", "97", "98", "99"]:
        law.add(art)

    # RA 10655, RA 10667
    law = made["ra10655"] = Law("ra10655")
    law.repeal("351")
    law = made["ra10667"] = Law("ra10667")
    law.repeal("186")

    # RA 10951 is built by extract_ra10951
    made["ra10951"] = extract_ra10951()

    # RA 11362
    law = made["ra11362"] = Law("ra11362")
    law.add("88-a", op="insert", after="88", src_id="88a")

    # RA 11594
    law = made["ra11594"] = Law("ra11594")
    law.add("183")
    law.add("184")

    # RA 11648
    law = made["ra11648"] = Law("ra11648")
    law.put("266-A", "replace", *build_266a(made["ra8353"], law), keep_heading=True)
    law.add("337")
    law.add("338")

    # RA 11862
    law = made["ra11862"] = Law("ra11862")
    law.repeal("202")

    # RA 11926
    law = made["ra11926"] = Law("ra11926")
    law.put("155", "replace", *build_155(made["ra10951"], law), keep_heading=True)
    law.add("254")

    for item in made.values():
        item.write()
    print(f"wrote {len(made)} files")
    return 0


def restore_texts(base: dict) -> dict:
    """Texts that EO 191 and EO 187 restore: the text before the amendatory decrees."""
    out = {}
    # Unchanged from 1930 until the decrees.
    for art in ["135", "136", "137", "138", "140", "141", "147", "178", "179"]:
        out[art] = (base[art]["heading"], base[art]["text"])
    # Changed before the decrees: take the edit files of edits-pre1986.
    for art, law_id in [("125", "ra1083"), ("142", "ca202"), ("143", "ca264"), ("144", "ca264"), ("146", "ra12"), ("177", "ra379")]:
        pre = json.loads((ROOT / f"data/rpc/edits/pre/{law_id}.json").read_text(encoding="utf-8"))
        edit = next(e for e in pre["edits"] if e["article"] == art)
        out[art] = (edit.get("heading", base[art]["heading"]), edit["text"])
    return out


def build_266a(ra8353: Law, ra11648: Law) -> tuple[str, str]:
    """RA 11648 Sec. 1 changes parts of Art. 266-A and elides the rest with 'x x x'."""
    head8353, text8353 = ra8353.texts["266-A"]
    old = text8353.split("\n")
    # old: intro, 1), a), b), c), d), 2)
    lines = ra11648.lines
    for i, line in enumerate(lines):
        if line.startswith('"1) By a person'):
            break
    new_one = clean_line(lines[i])
    new_d = clean_line(next(line for line in lines if line.startswith("d) When the offended party is under sixteen")))
    new_as_used = clean_line(next(line for line in lines if line.startswith('"As used in this Act, non-abusive')))
    head, intro = split_head(clean_line(next(line for line in lines if line.startswith('"Article 266-A.'))).split("266-A.", 1)[1].strip(), None)
    text = "\n".join([intro, new_one, old[2], old[3], old[4], new_d, new_as_used, old[6]])
    return head, text


def build_155(ra10951: Law, ra11926: Law) -> tuple[str, str]:
    """RA 11926 Sec. 1 changes the first two paragraphs of Art. 155 and elides the rest."""
    _, old_text = ra10951.texts["155"]
    old = old_text.split("\n")
    lines = ra11926.lines
    head, intro = split_head(
        clean_line(next(line for line in lines if line.startswith('"ART. 155'))).split("155.", 1)[1].strip(), None
    )
    item1 = clean_line(next(line for line in lines if line.startswith('"1. Any person who within any town')))
    text = "\n".join([intro, item1] + old[2:])
    return head, text


def extract_ra10951() -> Law:
    law = Law("ra10951")
    overrides = {
        "209": "Betrayal of trust by an attorney or solicitor.— Revelation of Secrets.",
        "217": "Malversation of public funds or property.— Presumption of malversation.",
    }
    fixes = RA10951_FIXES
    ids = []
    for line in law.lines:
        match = re.match(r'^"Art\.\s*(\d+)\.', line)
        if match:
            ids.append(match.group(1))
    for art in ids:
        law.add(art, heading=overrides.get(art), fixes=fixes.get(art, []))
    return law


SRC = "elib-ra10951"
# The signed copy in the Official Gazette (a scan, read by eye). It settles words where the
# Lawphil and E-Library pages disagree with each other or with the text in force.
OG = "og-ra10951"

RA10951_FIXES: dict[str, list[tuple]] = {
    # Fixes without a source are single-word or punctuation errors of the Lawphil page.
    # Fixes with SRC take the word of the E-Library copy where the 1930 text agrees with it.
    "9": [("Less gave felonies", "Less grave felonies"), ("infractions of law or the commission", "infractions of law for the commission", SRC), ("in accordance with abovementioned article", "in accordance with the abovementioned article", OG)],
    "26": [("if it exceeds One million two hundred thousand (₱1,200,000)", "if it exceeds One million two hundred thousand pesos (₱1,200,000)", SRC)],
    "114": [("who commits act of treason", "who commits acts of treason", SRC)],
    "115": [("a fire not exceeding", "a fine not exceeding"), ("(₱1,000.000)", "(₱1,000,000)")],
    "129": [("commission of any offense, the", "commission of any other offense, the", SRC), ("a fine not exceeding (₱200,000)", "a fine not exceeding Two hundred thousand pesos (₱200,000)", SRC)],
    "140": [("prisión mayorin its", "prisión mayor in its"), ("The leader of sedition shall", "The leader of a sedition shall", SRC), ("and fine not exceeding Two million", "and a fine not exceeding Two million", SRC)],
    "142": [("The penally of", "The penalty of")],
    "144": [("subcommittees. Constitutional Commissions", "subcommittees, Constitutional Commissions")],
    "147": [("some purposed contrary", "some purpose contrary", SRC), ("Mere members said associations", "Mere members of said associations", SRC)],
    "148": [("Any persons who, without a public uprising", "Any person or persons who, without a public uprising", OG), ("person in authority of any of his agents", "person in authority or any of his agents")],
    "149": [("One hundred thousand (₱100,000) shall be imposed upon any person who shall make use", "One hundred thousand pesos (₱100,000) shall be imposed upon any person who shall make use", SRC)],
    "150": [("any person who shall induce disobedience", "any person who shall restrain another from attending as a witness, or who shall induce disobedience", SRC)],
    "153": [("provisions of Article 131 and 132", "provisions of Articles 131 and 132", SRC), ("caused by more three (3) persons", "caused by more than three (3) persons", SRC), ("The penalty of arresto mayor and a fine not to exceed Forty thousand", "The penalty of arresto menor and a fine not to exceed Forty thousand", SRC), ("upon these person who", "upon these persons who", SRC)],
    "154": [("extol an, act", "extol any act")],
    "163": [("Any person who make, imports", "Any person who makes, imports", SRC)],
    "166": [("false or forced obligation or notes", "false or forged obligations or notes", SRC), ("falsified or altered documents is a circulating", "falsified or altered document is a circulating", SRC), ("3. By arresto mayor in its medium period", "3. By prision mayor in its medium period", SRC)],
    "170": [("in its maximum two hundred thousand pesos (₱1,200,000)", "in its maximum period and a fine not exceeding One million two hundred thousand pesos (₱1,200,000)", SRC)],
    "171": [("7 issuing in an authenticated", "7. Issuing in an authenticated"), ("advantage of his of position", "advantage of his official position", SRC), ("Counterfeiting or using any handwriting", "Counterfeiting or imitating any handwriting", SRC)],
    "176": [("mentioned in the preceding section of this Chapter", "mentioned in the preceding sections of this Chapter", SRC)],
    "180": [("shall further a fine", "shall further suffer a fine", SRC)],
    "181": [("in its maximum period of prisión correccional", "in its maximum period to prisión correccional", SRC)],
    "187": [("shall not be less than more than three one-thousandth", "shall not be less by more than three one-thousandth", SRC)],
    "201": [("public orders, morals", "public order, morals", SRC)],
    "217": [("suffer t he penalty", "suffer the penalty")],
    "219": [("(₱200,000, or both", "(₱200,000), or both")],
    "221": [("leas than Ten thousand", "less than Ten thousand"), ("refuse to make a delivery", "refuse to make such delivery", SRC)],
    "229": [("One hundred thousand (₱100,000) pesos shall be imposed", "One hundred thousand pesos (₱100,000) shall be imposed", SRC)],
    "231": [("issue with all the legal formalities", "issued with all the legal formalities", SRC)],
    "233": [("in tits medium period", "in its medium period")],
    "235": [("or damage.", "or damage caused.", SRC)],
    "236": [("public or employment", "public officer or employment", OG)],
    "237": [("suffer the penalties prisión correccional", "suffer the penalties of prisión correccional", SRC)],
    "242": [("question of\njurisdiction", "question of jurisdiction")],
    "266": [("without causing any injury.’", "without causing any injury."), ("from one (1) days to nine (9) days", "from one (1) to nine (9) days", SRC)],
    "268": [("therein.\"The same penalty", "therein.\nThe same penalty")],
    "277": [("having charge off the rearing", "having charge of the rearing")],
    "278": [("under twelve years (12) years of age", "under twelve (12) years of age", OG)],
    "288": [("heading", "by means of tokens.", "by means of tokens).", SRC)],
    "290": [("guardians, or person entrusted", "guardians, or persons entrusted", SRC)],
    "299": [("broken or forced upon outside", "broken or forced open outside", SRC)],
    "311": [("any property of the National Museum", "any property of the National Library or the National Museum", SRC)],
    "315": [("(3) clays from receipt", "(3) days from receipt"), ("prime facie evidence", "prima facie evidence"), ("(a) altering the substance", "(a) By altering the substance", SRC)],
    "328": [("2. Bv arresto mayor", "2. By arresto mayor")],
    "347": [("or office. shall cooperate", "or office, shall cooperate")],
    "359": [("serious nature. the penalty", "serious nature, the penalty")],
    "365": [("be Less than Five thousand", "be less than Five thousand"), ("(₱40.000)", "(₱40,000)")],
}


if __name__ == "__main__":
    sys.exit(main())
