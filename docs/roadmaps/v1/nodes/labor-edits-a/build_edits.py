"""Build data/labor/edits/<law>.json for the 19 Labor Code laws of 1975 to 1986 (node labor-edits-a).

Run from the repo root: python3 -I docs/roadmaps/v1/nodes/labor-edits-a/build_edits.py
It reads the saved law pages in data/labor/sources/ and the 1974 base, replays each law on the
running text so that partial amendments (one paragraph of an article) give the whole new article,
and writes one edit file per law. Line numbers are those of `lines(name)`: the page walked by
tools/parse_labor.py's Walker, one line per paragraph, list item or table row.
It is a build aid, not part of the checks.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tools"))
import parse_labor as pl  # noqa: E402
import replay as rp  # noqa: E402

SRC = ROOT / "data/labor/sources"
OUT = ROOT / "data/labor/edits"
_cache: dict[str, list[str]] = {}


def lines(name: str) -> list[str]:
    if name not in _cache:
        raw = (SRC / f"{name}.html").read_bytes()
        try:
            page = raw.decode("utf-8")
        except UnicodeDecodeError:
            page = raw.decode("cp1252", "replace")
        walker = pl.Walker()
        walker.feed(page)
        walker.flush()
        _cache[name] = [pl.plain(t) for t, _ in walker.lines]
    return _cache[name]


def norm(s: str) -> str:
    s = s.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    return " ".join(s.replace("\xa0", " ").split())


def unquote(s: str) -> str:
    """Drop the quotation mark that opens a quoted paragraph, and the one that closes it."""
    s = norm(s)
    if s.startswith('"'):
        s = s[1:].lstrip()
    if s.endswith('"') and s.count('"') % 2 == 1:
        s = s[:-1].rstrip()
    return s


def strip_head(line: str, heading: str) -> str:
    """Text of a first line after `Art. N. Heading.` (heading printed on the line or alone)."""
    m = re.search(re.escape(heading) + r"\.?", line[:200], re.I)
    if not m:
        raise ValueError(f"heading {heading!r} not in {line[:80]!r}")
    return line[m.end():].lstrip(" —–-.").strip()


def paras(name: str, i: int, j: int | None = None) -> list[str]:
    j = i if j is None else j
    return [unquote(t) for t in lines(name)[i : j + 1]]


def art(name: str, i: int, j: int, heading: str) -> tuple[str, list[str]]:
    ls = paras(name, i, j)
    first = strip_head(ls[0], heading)
    ls = ([first] if first else []) + ls[1:]
    return heading + ".", ls


def label_of(line: str):
    m = re.match(r"^\(([a-z]{1,2})\) ", line)
    return m.group(1) if m else None


def block(ls: list[str], label: str) -> tuple[int, int]:
    """Index range of the paragraph `(label)` with its unlabelled lines. (a) may be unlabelled at the top."""
    for k, line in enumerate(ls):
        if label_of(line) == label:
            end = k + 1
            while end < len(ls) and label_of(ls[end]) is None:
                end += 1
            return k, end
    if label == "a":
        end = 1
        while end < len(ls) and label_of(ls[end]) is None:
            end += 1
        return 0, end
    raise ValueError(f"no paragraph ({label})")


def setp(ls, label, new):
    a, b = block(ls, label)
    return ls[:a] + new + ls[b:]


def addp(ls, after, new):
    _, b = block(ls, after)
    return ls[:b] + new + ls[b:]


def delp(ls, label):
    a, b = block(ls, label)
    return ls[:a] + ls[b:]


class Builder:
    def __init__(self):
        base = rp.load(ROOT / "data/labor/versions/1974-11-01.json")
        self.articles = base["articles"]
        self.files: dict[str, dict] = {}
        self.corr: list[dict] = []

    def cur(self, art_id):
        for a in self.articles:
            if a["id"] == art_id:
                return a
        raise KeyError(art_id)

    def has(self, art_id):
        return any(a["id"] == art_id for a in self.articles)

    def lines_of(self, art_id):
        return self.cur(art_id)["text"].split("\n")

    # edit makers (they return one edit dict; `law` applies it to the running text at once)
    def replace(self, art_id, heading, ls, note=None):
        e = {"op": "replace", "article": art_id}
        if heading and heading != self.cur(art_id)["heading"]:
            e["heading"] = heading
        e["text"] = "\n".join(ls)
        if note:
            e["note"] = note
        return e

    def put(self, art_id, heading, ls, after=None, note=None):
        """Replace the article, or insert it after `after` when it does not exist."""
        if self.has(art_id):
            return self.replace(art_id, heading, ls, note)
        e = {"op": "insert", "article": art_id, "after": after, "heading": heading, "text": "\n".join(ls)}
        if note:
            e["note"] = note
        return e

    def partial(self, art_id, fn, note, heading=None):
        return self.replace(art_id, heading, fn(self.lines_of(art_id)), note)

    def repeal(self, art_id, note=None):
        e = {"op": "repeal", "article": art_id}
        if note:
            e["note"] = note
        return e

    def start(self, law_id, corrections=()):
        self.law_id, self.edits, self.fixes = law_id, [], [list(f) + [0] for f in corrections]

    def emit(self, e):
        """Apply a correction if one is due, then the edit, to the running text."""
        if e["op"] != "repeal":
            for f in self.fixes:
                if f[0] == e["article"] and f[1] in e["text"]:
                    e["text"] = e["text"].replace(f[1], f[2])
                    f[-1] += 1
        self.edits.append(e)
        self.articles = rp.apply_edits(self.articles, self.law_id, [e])

    def finish(self):
        for f in self.fixes:
            if f[-1] != 1:
                raise ValueError(f"{self.law_id} {f[0]}: correction {f[1]!r} used {f[-1]} times")
        data = {"law": self.law_id, "edits": self.edits}
        if self.fixes:
            data["corrections"] = [
                {"article": f[0], "from": f[1], "to": f[2], **({"source": f[3]} if len(f) > 4 else {})} for f in self.fixes
            ]
        self.files[self.law_id] = data

    def write(self):
        OUT.mkdir(parents=True, exist_ok=True)
        for law_id, data in self.files.items():
            (OUT / f"{law_id}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def pd626_articles(name="pd626"):
    """Articles printed as `Article N. Heading. — text` followed by unlabelled paragraphs."""
    out, cur = [], None
    for k, raw in enumerate(lines(name)):
        t = norm(raw)
        m = re.match(r"^Article (\d+)\. (.+?)\. — (.*)$", t)
        if m:
            cur = {"n": int(m.group(1)), "heading": m.group(2) + ".", "paras": [m.group(3)], "line": k}
            out.append(cur)
        elif cur is not None and (t.startswith("CHAPTER") or t.startswith("Section ")):
            cur = None
        elif cur is not None:
            cur["paras"].append(unquote(t))
    return out




def main():
    b = Builder()

    def P(art_id, name, i, j, heading, after=None, note=None):
        h, t = art(name, i, j, heading)
        b.emit(b.put(art_id, h, t, after, note))

    def PART(art_id, fn, note):
        b.emit(b.partial(art_id, fn, note))

    # ---- PD 643, 1975-01-21
    b.start("pd643")
    b.emit(b.replace("212", None, b.lines_of("212")[:-1], "Sec. 32 deletes paragraph (o), which PD 570-A added."))
    P("223", "pd643", 10, 23, "Appeal", note="Sec. 42. PD 570-A printed this article as Art. 302; PD 643 prints it as Art. 272.")
    b.finish()

    # ---- PD 626, 1975-01-01: Title II (printed Arts. 164 to 206), Title III (Art. 207), Arts. 331, 336, 339
    b.start("pd626")
    printed = {a["n"]: a for a in pd626_articles()}
    prev = None
    for n in range(164, 208):
        a = printed[n]
        art_id = str(n + 2)
        note = None
        if art_id == "172":
            note = "The base holds this article as 167-b (Limitation of Liability for Compensation); 167-b is repealed below."
        b.emit(b.put(art_id, a["heading"], a["paras"], prev, note))
        prev = art_id
    b.emit(b.repeal("167-b", "Moved to Art. 172: same heading, replaced by Art. 170 (printed) of PD 626."))
    legacy = [
        a["id"]
        for a in b.articles
        if "-" in a["id"] and 166 <= int(a["id"].split("-")[0]) <= 209 and a["id"] not in ("167-b", "209-y") and a["text"] is not None
    ]
    for art_id in legacy:
        b.emit(b.repeal(art_id, "Sec. 1 and Sec. 2 replace Title II and Title III of Book IV as a whole."))
    for n in (331, 336, 339):
        a = printed[n]
        b.emit(b.replace(str(n - 40), a["heading"], a["paras"]))
    b.finish()

    # ---- PD 850, 1975-12-16
    L = "pd850"
    b.start("pd850", [("19", "may require.\\", "may require.")])
    P("13", L, 9, 18, "Definitions")
    P("15", L, 19, 19, "Public Employment Offices")
    P("16", L, 20, 20, "Private recruitment", after="15")
    P("17", L, 21, 29, "Overseas Employment Development Board")
    P("18", L, 30, 30, "Ban on direct-hiring")
    P("19", L, 31, 34, "Registration of emigrant workers")
    b.emit(b.repeal("19-b", "Registration of immigrant workers: replaced by Art. 19 (registration of emigrant workers)."))
    P("20", L, 35, 41, "National Seamen Board")
    P("21", L, 42, 48, "Foreign service role and participation", after="20")
    b.emit(b.repeal("35-a", "Foreign Service Role/Participation: moved to Art. 21."))
    P("22", L, 49, 49, "Mandatory remittance of foreign exchange earnings", after="21", note="The base holds this subject under id 33; Art. 33 below takes the new text.")
    P("23", L, 50, 54, "Compositions of the Boards")
    P("24", L, 55, 55, "Boards to issue rules and collect fees")
    b.emit(b.repeal("19-a", "Board to Issue Rules and Regulations: merged into Art. 24."))
    b.emit(b.repeal("23-a", "Boards authorized to collect and utilize fees: merged into Art. 24."))
    P("25", L, 56, 59, "Authority or license to recruit")
    P("27", L, 60, 60, "Citizen requirement")
    P("28", L, 61, 61, "Capitalization")
    P("30", L, 62, 62, "License Fee")
    P("31", L, 63, 64, "Bonds")
    P("33", L, 65, 65, "Reports on employment status")
    P("36", L, 66, 66, "Regulatory power")
    P("37", L, 67, 67, "Visitorial power")
    P("38", L, 68, 68, "Jurisdiction", after="37")
    P("39", L, 69, 73, "Penalties")
    P("45", L, 75, 76, "National Manpower and Youth Council, Composition")
    P("50", L, 77, 78, "Industry Boards")
    P("52", L, 79, 80, "Incentive scheme")
    P("53", L, 81, 93, "Council Secretariat")
    P("54", L, 94, 94, "Regional manpower development offices")
    P("61", L, 96, 96, "Contents of apprenticeship agreements")
    h, t = art(L, 97, 98, "Signing of apprenticeship agreement")
    # the page runs a quoted second paragraph into the first: split at its opening quotation mark
    t = t[:1] + [x.strip() for x in t[1].replace('time. "Every', 'time.\n"Every').split("\n")]
    t[2] = t[2].lstrip('"').rstrip('"')
    b.emit(b.put("62", h, t, None))
    P("68", L, 99, 99, "Aptitude testing of applicants")
    P("70", L, 100, 103, "Voluntary organization of apprenticeship programs; Exemptions")
    P("82", L, 105, 107, "Coverage")
    P("83", L, 108, 109, "Normal hours of work")
    P("86", L, 110, 110, "Night shift differential", after="85")
    P("87", L, 111, 111, "Overtime work")
    b.emit(b.repeal("87-a", "Premium and Overtime Pay for Holiday and Rest Day Work: Art. 87 and Art. 93 now carry the holiday and rest day rates."))
    P("91", L, 112, 114, "Right to weekly rest day")
    b.emit(b.repeal("91-a", "Determination of Rest Day: Art. 91(b) now carries it."))
    P("92", L, 115, 121, "When employer may require work on a rest day")
    P("93", L, 122, 126, "Compensation for rest day, Sunday or holiday work")
    P("94", L, 127, 130, "Right to holiday pay", after="93", note="Sec. 4 prints Art. 94 although its first line does not name it. The base holds holiday pay as 209-y.")
    b.emit(b.repeal("209-y", "Right to holiday pay: moved to Art. 94."))
    P("95", L, 131, 134, "Right to service incentive leave", after="94")
    P("96", L, 165, 165, "Service charges", after="95", note="Sec. 14: a provision inserted in Book Three; the page prints no article number.")
    P("100", L, 138, 138, "Prohibition against elimination or diminution of benefits", note="Sec. 6 prints Art. 99.")
    P("111", L, 140, 141, "Attorney's fees", note="Sec. 7 prints Art. 110.")
    P("118", L, 143, 143, "Retaliatory measures", note="Sec. 8 prints Art. 117.")
    P("120", L, 145, 146, "Wage studies", note="Sec. 9 says Article 199 and prints Art. 119.")
    P("128", L, 148, 154, "Visitorial and enforcement powers", note="Sec. 10 says Article 27 and prints Art. 127.")
    P("138", L, 156, 156, "Classification of certain women workers", note="Sec. 11 prints Art. 137.")
    P("139", L, 158, 161, "Minimum employable age", note="Sec. 12 prints Art. 138.")
    P("140", L, 163, 163, "Prohibition against child discrimination", note="Sec. 13 prints Art. 139.")

    def sec15(ls):
        ls = setp(ls, "i", paras(L, 167))
        ls = setp(ls, "y", paras(L, 168))
        return setp(ls, "z", paras(L, 169, 170))

    PART("167", sec15, "Sec. 15 replaces paragraphs (i), (y) and (z) of the definitions (printed Art. 166).")
    P("168", L, 172, 172, "Compulsory coverage", note="Sec. 16 prints Art. 167.")
    P("174", L, 174, 176, "Liability of third parties", note="Sec. 17 prints Art. 173.")

    def sec18(ls):
        ls = setp(ls, "f", paras(L, 180))
        return setp(ls, "j", paras(L, 181, 183))

    PART("177", sec18, "Sec. 18 replaces paragraphs (f) and (j) and adds (k) and (l) (printed Art. 176).")
    PART("191", lambda ls: setp(ls, "b", paras(L, 185)), "Sec. 19 replaces paragraph (b) (printed Art. 190).")
    PART("192", lambda ls: setp(ls, "a", paras(L, 187, 191)), "Sec. 20 replaces paragraph (a) (printed Art. 191).")
    P("194", L, 193, 196, "Death", note="Sec. 21 prints Art. 193.")
    P("217", L, 198, 205, "Jurisdiction of Labor Arbiters and the Commission", note="Sec. 22 prints Art. 216.")
    P("224", L, 207, 209, "Execution of decisions, orders or awards", note="Sec. 23 prints Art. 223.")
    b.emit(b.repeal("223-a", "Execution of Awards: replaced by Art. 224."))
    P("225", L, 211, 211, "Contempt powers of the Secretary of Labor", after="224", note="Sec. 24 prints Art. 224.")
    P("228", L, 213, 215, "Indorsement of cases to Labor Arbiters", note="Sec. 25 prints Art. 227.")
    P("231", L, 217, 220, "Union registration and collective agreement certification", note="Sec. 26 prints Art. 230.")
    PART("239", lambda ls: setp(ls, "h", paras(L, 222)), "Sec. 27 replaces paragraph (h).")
    PART("241", lambda ls: setp(ls, "o", paras(L, 224)), "Sec. 28 replaces paragraph (o).")
    P("260", L, 226, 226, "Grievance machinery", note="Sec. 29 prints Art. 261.")
    b.emit(b.repeal("259-b", "Grievance Machinery: replaced by Art. 260."))
    P("261", L, 228, 231, "Voluntary arbitration", after="260", note="Sec. 30 prints Art. 262.")
    P("275", L, 233, 235, "Tripartism and tripartite conferences", note="Sec. 31 prints Art. 265.")
    P("277", L, 237, 241, "Miscellaneous provisions", note="Sec. 32 prints Art. 267.")
    P("278", L, 243, 243, "Coverage", note="Sec. 33 prints Art. 268.")
    P("279", L, 244, 244, "Security of Tenure", note="Sec. 33 prints Art. 269.")
    P("280", L, 245, 246, "Regular and Casual Employment", note="Sec. 33 prints Art. 270.")
    P("281", L, 247, 247, "Probationary Employment", note="Sec. 33 prints Art. 271.")
    P("293", L, 249, 249, "Application of law enacted prior to this Code", note="Sec. 34 prints Art. 283.")
    P("299", L, 250, 251, "Disposition of pending cases", note="Sec. 34 prints Art. 289.")
    b.finish()

    # ---- PD 865-A, 1975-12-31: first paragraph of Art. 286 (id 296)
    b.start("pd865a")
    first = paras("pd865a", 31)[0]
    h = "Termination of the workmen's compensation program"
    first = strip_head(re.sub(r"^ART\. 826\.", "ART. 286.", first), h)
    rest = b.lines_of("296")[1:]
    b.emit(b.replace("296", h + ".", [first] + rest, "Sec. 1 replaces the first paragraph; the page prints the number as 826."))
    b.finish()

    # ---- PD 891, 1976-02-09
    L = "pd891"
    b.start("pd891")

    def pd891_167(ls):
        ls = setp(ls, "y", paras(L, 12))
        ls = setp(ls, "z", paras(L, 13, 14))
        return addp(ls, "aa", paras(L, 15))

    PART("167", pd891_167, "Sec. 1 replaces paragraphs (y) and (z) and adds (ab) (printed Art. 166).")
    PART("191", lambda ls: setp(ls, "a", paras(L, 17)), "Sec. 2 replaces paragraph (a) (printed Art. 190).")
    PART("192", lambda ls: setp(ls, "a", paras(L, 19, 23)), "Sec. 3 replaces paragraph (a) (printed Art. 191).")
    P("194", L, 25, 26, "Death", note="Sec. 4 prints Art. 193.")
    b.finish()

    # ---- PD 1367, 1978-05-01
    L = "pd1367"
    b.start("pd1367")
    PART("217", lambda ls: setp(ls, "a", paras(L, 8, 11)), "Sec. 1 replaces paragraph (a).")
    b.emit(b.replace("223", None, b.lines_of("223")[:-2] + paras(L, 13, 14), "Sec. 2 replaces the last two paragraphs."))
    P("243", L, 16, 17, "Coverage and employee's right to self-organization", note="Sec. 3 prints Art. 244.")
    b.finish()

    # ---- PD 1368, 1978-05-01
    L = "pd1368"
    b.start("pd1368")

    def pd1368_167(ls):
        ls = setp(ls, "k", paras(L, 10))
        ls = setp(ls, "l", paras(L, 11))
        ls = setp(ls, "y", paras(L, 12))
        return addp(ls, "ab", paras(L, 13, 19))

    PART("167", pd1368_167, "Sec. 1 replaces paragraphs (k), (l) and (y) and adds (cc), (dd) and (ee).")

    def pd1368_176(ls):
        ls = setp(ls, "b", paras(L, 21))
        return addp(ls, "c", paras(L, 22))

    PART("176", pd1368_176, "Sec. 2 replaces paragraph (b) and adds (d).")
    PART("177", lambda ls: setp(ls, "d", paras(L, 25)), "Sec. 3 replaces paragraph (d).")
    P("179", L, 27, 27, "Investment of funds", note="Sec. 4.")
    PART("191", lambda ls: setp(ls, "a", [strip_head(paras(L, 29)[0], "Temporary total disability")]), "Sec. 5 replaces paragraph (a).")

    def pd1368_192(ls):
        ls = setp(ls, "a", [strip_head(paras(L, 31)[0], "Permanent total disability")])
        return setp(ls, "b", paras(L, 32))

    PART("192", pd1368_192, "Sec. 6 replaces paragraphs (a) and (b).")

    def pd1368_193(ls):
        ls = setp(ls, "b", paras(L, 35, 52))
        ls = setp(ls, "c", paras(L, 53))
        return addp(ls, "e", paras(L, 54, 55))

    PART("193", pd1368_193, "Sec. 7 replaces paragraphs (b) and (c) and adds (f) and (g).")
    first = "(a) " + strip_head(paras(L, 57)[0], "Death")
    b.emit(b.replace("194", None, [first] + paras(L, 58, 59), "Sec. 8. The page prints the first paragraph without the label (a); it is labelled here as in PD 1641, PD 1692 and PD 1921."))
    P("208-A", L, 61, 61, "Repeal of laws", after="208", note="Sec. 9 adds this article after Art. 208.")
    b.finish()

    # ---- PD 1412, 1978-06-09
    L = "pd1412"
    b.start("pd1412")
    PART("12", lambda ls: setp(ls, "f", paras(L, 10)), "Sec. 1 replaces paragraph (f).")

    def pd1412_13(ls):
        for k, label in enumerate("cdef"):
            ls = setp(ls, label, paras(L, 12 + k))
        return ls

    PART("13", pd1412_13, "Sec. 1 replaces paragraphs (c) to (f).")
    P("15", L, 16, 27, "Bureau of Employment Services")
    P("16", L, 28, 28, "Private Recruitment")
    P("17", L, 29, 37, "Overseas Employment Development Board")
    P("18", L, 38, 38, "Ban on Direct Hiring")
    P("19", L, 39, 46, "Office of Emigrant Affairs")

    def pd1412_23(ls):
        ls = setp(ls, "a", paras(L, 48))
        ls = setp(ls, "b", paras(L, 49))
        return addp(ls, "b", paras(L, 50))

    PART("23", pd1412_23, "Sec. 1 replaces paragraphs (a) and (b) and adds a paragraph on allowances; paragraphs (c) and (d) stay.")
    P("25", L, 51, 51, "Private Sector Participation in the Recruitment and Placement of Workers")
    P("27", L, 52, 52, "Citizenship Requirement")
    P("30", L, 53, 53, "Registration Fees")
    P("31", L, 54, 54, "Bonds")
    P("32", L, 55, 55, "Fees to be Paid by Workers")
    P("38", L, 56, 58, "Illegal Recruitment")
    P("41", L, 59, 62, "Prohibition and Penal Sanctions", note="The quoted block prints this article although the clause does not name it.")
    b.finish()

    # ---- BP 32, 1979-06-06
    L = "bp32"
    b.start("bp32", [("9", "Fo - the purpose", "For the purpose")])
    P("9", L, 4, 7, "Determination of land value")
    P("10", L, 8, 9, "Conditions of ownership")
    b.finish()

    # ---- PD 1641, 1980-01-01
    L = "pd1641"
    b.start("pd1641")

    def pd1641_167(ls):
        ls = setp(ls, "cc", paras(L, 8))
        ls = setp(ls, "dd", paras(L, 9))
        return setp(ls, "ee", paras(L, 11, 14))

    PART("167", pd1641_167, "Secs. 1 and 2 replace paragraphs (cc), (dd) and (ee).")
    PART("177", lambda ls: setp(ls, "e", paras(L, 16)), "Sec. 3 replaces paragraph (e).")
    PART("191", lambda ls: setp(ls, "a", [strip_head(paras(L, 18)[0], "Temporary total disability")]), "Sec. 4 replaces paragraph (a).")
    PART("192", lambda ls: setp(ls, "b", paras(L, 20)), "Sec. 5 replaces paragraph (b).")

    def pd1641_194(ls):
        ls = setp(ls, "b", paras(L, 22))
        return addp(ls, "c", paras(L, 23))

    PART("194", pd1641_194, "Sec. 6 replaces paragraph (b) and adds (d).")
    P("208-A", L, 25, 25, "Repeal of Laws", note="Sec. 7; the page prints the number as 108-A.")
    b.finish()

    # ---- BP 70, 1980-05-01
    L = "bp70"
    b.start("bp70", [("288", "sentence.1âwphi1", "sentence.")])
    P("243", L, 4, 4, "Coverage and employees' right to self-organization", note="Sec. 1 prints Art. 244; the exemption paragraph of PD 1367 is not in the new text.")
    P("246", L, 5, 5, "Non-abridgment of right to self-organization", note="Sec. 1 prints Art. 247.")
    P("247", L, 9, 13, "Concept of unfair labor practice and procedure for prosecution thereof", after="246", note="Sec. 2 prints Art. 248. The base holds the concept article as 249-a.")
    b.emit(b.repeal("249-a", "Concept of Unfair Labor Practice: moved to Art. 247."))
    P("248", L, 15, 26, "Unfair labor practices of employers", note="Sec. 2 prints Art. 249.")
    P("249", L, 28, 36, "Unfair labor practices of labor organizations", note="Sec. 2 prints Art. 250.")
    P("288", L, 38, 40, "Penalties", note="Sec. 3 prints Art. 289.")
    b.finish()

    # ---- PD 1691, 1980-05-01
    L = "pd1691"
    b.start("pd1691")
    P("15", L, 9, 18, "Bureau of Employment Services")
    P("17", L, 19, 23, "Overseas Employment Development Board")
    P("20", L, 24, 28, "National Seamen Board")
    P("35", L, 29, 29, "Suspension and/or Cancellation of License or Authority")
    PART("128", lambda ls: setp(ls, "b", paras(L, 31)), "Sec. 2 replaces paragraph (b).")
    t = paras(L, 33, 39)
    t[0] = t[0].replace('(c) "', "", 1) if t[0].startswith('(c) "') else t[0]
    h = "Jurisdiction of Labor Arbiters and the Commission"
    t[0] = strip_head(t[0], h)
    b.emit(b.put("217", h + ".", t, None, "Sec. 3."))
    P("222", L, 40, 43, "Appearances and Fees")
    P("260", L, 44, 44, "Grievance Machinery", note="Sec. 3 prints Art. 262.")
    b.finish()

    # ---- PD 1692 and PD 1693, 1980-05-01
    b.start("pd1692")

    def pd1692_194(ls):
        ls = setp(ls, "a", ["(a) " + strip_head(paras("pd1692", 10)[0], "Death").removeprefix("(a) ")])
        return setp(ls, "b", paras("pd1692", 11))

    PART("194", pd1692_194, "Sec. 1 replaces paragraphs (a) and (b); (c) and (d) stay.")
    b.finish()
    b.start("pd1693")
    P("38", "pd1693", 9, 16, "Illegal Recruitment")
    b.finish()

    # ---- BP 130, 1981-08-21
    L = "bp130"
    b.start("bp130", [
        ("248", "agreement.1âwphi1", "agreement."),
        ("264", "Ministry.1âwphi1", "Ministry."),
    ])
    P("214", L, 4, 4, "Headquarters and branches")

    def bp130_217(ls):
        ls = [paras(L, 6)[0] if x.startswith("(2) ") else x for x in ls]
        return setp(ls, "b", paras(L, 7))

    PART("217", bp130_217, "Sec. 2 replaces sub-paragraph (2) of paragraph (a) and paragraph (b).")
    P("231", L, 9, 12, "Registry of unions and file of collective agreements")
    P("232", L, 14, 14, "Prohibition on certification election")
    P("234", L, 16, 21, "Requirements of registration")
    P("248", L, 23, 33, "Unfair labor practices of employers", note="Sec. 6 prints Art. 249.")
    P("249", L, 35, 42, "Unfair labor practices of labor organizations", note="Sec. 7 prints Art. 250.")
    b.emit(b.replace("250", None, delp(b.lines_of("250"), "f"), "Sec. 16 repeals paragraph (f) of the bargaining procedure article (printed Art. 251)."))
    P("256", L, 44, 45, "Procedure governing representation issues", note="Sec. 8 prints Art. 257.")
    P("260", L, 47, 47, "Grievance machinery", note="Sec. 9 prints Art. 262.")
    P("261", L, 49, 51, "Voluntary arbitration", note="Sec. 10 prints Art. 263.")
    P("263", L, 53, 62, "Strikes, picketing, and lockouts", after="261", note="Sec. 11 prints Art. 264. The base has no article on strikes.")
    P("264", L, 64, 66, "Prohibited activities", after="263", note="Sec. 12 prints Art. 265.")

    def bp130_277(ls):
        ls = setp(ls, "a", paras(L, 68))
        ls = setp(ls, "b", paras(L, 69, 70))
        return addp(ls, "d", paras(L, 72, 75))

    PART("277", bp130_277, "Secs. 13 and 14 replace paragraphs (a) and (b) and add (e) to (h) (printed Art. 278).")
    P("282", L, 77, 82, "Termination by employer", note="Sec. 15 prints Art. 283.")
    P("283", L, 83, 83, "Closure of establishment and reduction of personnel", note="Sec. 15 prints Art. 284.")
    b.emit(b.repeal("220", "Sec. 16."))
    b.emit(b.repeal("228", "Sec. 16."))
    b.finish()

    # ---- BP 227, 1982-06-01
    L = "bp227"
    b.start("bp227", [
        ("264", "full back wages.1avvphi1", "full back wages."),
        ("264", "strike-breaker.1âwphi1", "strike-breaker."),
        ("272", "Article 265 of this five hundred pesos", "Article 265 of this Code shall be punished by a fine of not exceeding five hundred pesos", "sc-elibrary-bp227"),
    ])
    PART("212", lambda ls: addp(ls, "n", paras(L, 4, 5)), "Sec. 1 adds paragraphs (o) and (p).")
    P("217", L, 7, 13, "Jurisdiction of Labor Arbiters and the Commission")
    PART("218", lambda ls: setp(ls, "e", paras(L, 15)), "Sec. 3 replaces paragraph (e).")
    P("254", L, 17, 17, "Injunction prohibited", note="Sec. 4 prints Art. 255.")
    PART("263", lambda ls: setp(ls, "g", paras(L, 19, 20)), "Sec. 5 replaces paragraph (g) (printed Art. 264).")
    P("264", L, 22, 29, "Prohibited activities", note="Sec. 6 prints Art. 265.")
    P("272", L, 31, 33, "Penalties", after="264", note="Sec. 7 prints Art. 273.")
    b.finish()

    # ---- PD 1920, 1984-05-01
    b.start("pd1920")
    h, t = art("pd1920", 30, 30, "Illegal Recruitment")
    t = [x for x in re.split(r" (?=\(b\) )", t[0])]
    b.emit(b.put("38", h, t, None))
    b.finish()

    # ---- PD 1921, 1984-06-01
    L = "pd1921"
    b.start("pd1921", [("167", "Injuny", "Injury"), ("201", "year3", "years"), ("177", "GS'IS", "GSIS")])
    ee = paras(L, 36, 39)
    ee[-1] = ee[-1].split(" Sec. 2.")[0]

    def pd1921_167(ls):
        ls = setp(ls, "i", paras(L, 33))
        ls = setp(ls, "j", paras(L, 34))
        ls = setp(ls, "k", paras(L, 35))
        return setp(ls, "ee", ee)

    PART("167", pd1921_167, "Sec. 1 replaces paragraphs (i), (j), (k) and (ee).")
    P("173", L, 40, 40, "Extent of liability", note="Sec. 2.")
    PART("177", lambda ls: setp(ls, "g", paras(L, 43)), "Sec. 3 replaces paragraph (g).")

    def pd1921_194(ls):
        ls = setp(ls, "a", ["(a) " + strip_head(paras(L, 45)[0], "Death").lstrip("—-. ")])
        ls = setp(ls, "b", paras(L, 46))
        return setp(ls, "d", paras(L, 47))

    PART("194", pd1921_194, "Sec. 4 replaces paragraphs (a), (b) and (d). The page prints (a) without its label.")
    P("201", L, 49, 49, "Prescriptive Period", note="Sec. 5.")
    b.finish()

    # ---- PD 2018, 1986-01-26
    b.start("pd2018", [("39", "lawphi1.net", "")])
    P("38", "pd2018", 9, 12, "Illegal Recruitment")
    P("39", "pd2018", 13, 17, "Penalties")
    b.finish()

    b.write()
    return b


if __name__ == "__main__":
    main()
