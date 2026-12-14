"""Parse the Labor Code (PD 442) as it stood on 1974-11-01 into data/labor/versions/1974-11-01.json.

Also writes the `groups` of data/labor/instrument.json from the Books, Titles and Chapters.
Run `uv run python tools/parse_labor.py` (add `--raw` to skip data/labor/corrections.json).

The base text is PD 442 as promulgated on 1974-05-01 with PD 570-A applied. PD 570-A took
effect on 1974-11-01, the day the Code itself did (Art. 2: six months after promulgation), so
the Code was in force with PD 570-A's wording from its first day. The parser reads:

- data/labor/sources/sc-elibrary-pd442.html: the Supreme Court E-Library copy of PD 442 as
  promulgated (341 articles, numbered 1 to 341, the last one the repealing clause). Unlike
  Lawphil's page, it is not the consolidated text.
- data/labor/sources/sc-elibrary-pd570a.html: PD 570-A (E-Library). Every one of its 71
  sections is applied by `apply_570a` below: full replacements, renumberings, paragraph
  replacements and additions, one insertion, one repeal and the transfers into a new Chapter III
  of Book V Title II.
- data/labor/sources/pd442.html: Lawphil's consolidated PD 442, which gives the pre-2015 number
  of each article (see `IDS`) and serves as a second copy for the articles no law changed.
- data/labor/sources/legaldex-pd442.html and phlaws-pd442.html (copies of the promulgated text) and
  chanrobles-pd570a.html and pd570a.html (copies of PD 570-A): only used to confirm the fixes in
  data/labor/corrections.json. phlaws-pd442.html has the same words as the E-Library page, so it
  confirms nothing.

Article ids are the pre-2015 numbers (contracts amendment-list v4), mapped by article heading.
"""

import html
import json
import pathlib
import re
import sys
import unicodedata
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data/labor/sources"
SOURCE = SOURCES / "sc-elibrary-pd442.html"
PD570A = SOURCES / "sc-elibrary-pd570a.html"
CORRECTIONS = ROOT / "data/labor/corrections.json"
INSTRUMENT = ROOT / "data/labor/instrument.json"
VERSIONS = ROOT / "data/labor/versions"

ITALIC_OPEN, ITALIC_CLOSE = "\x01", "\x02"


class Walker(HTMLParser):
    """Turns a page into lines. A line is (text, centered). Italic text is wrapped in
    ITALIC_OPEN and ITALIC_CLOSE. A list item with no printed label gets one: `(a)` in a list of
    type "a" (`start` says where it begins), `(1)` in a plain list. A table row is one line, its
    cells joined by " | ". A centered line is a Book, Title or Chapter heading."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines: list[tuple[str, bool]] = []
        self.buf: list[str] = []
        self.lists: list[list] = []
        self.center = 0
        self.table = 0
        self.cells: list[str] = []
        self.pending = False
        self.stack: list[str | None] = []

    def flush(self) -> None:
        text = " ".join("".join(self.buf).replace("\xa0", " ").split())
        self.buf = []
        if text.replace(ITALIC_OPEN, "").replace(ITALIC_CLOSE, "").strip():
            self.lines.append((text, self.center > 0 and self.table == 0))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table":
            self.flush()
            self.table += 1
        elif tag == "tr":
            self.cells = []
        elif tag == "td":
            self.buf = []
        elif tag in ("i", "em"):
            self.buf.append(ITALIC_OPEN)
        elif tag == "ol":
            self.flush()
            start = a.get("start")
            self.lists.append([a.get("type"), int(start) if start and start.isdigit() else 1])
        elif tag == "li":
            self.flush()
            self.pending = True
        elif tag == "br":
            if self.table == 0:
                self.buf.append(" ")
        elif tag in ("p", "blockquote", "h1", "h2", "h3"):
            self.flush()
            centered = a.get("align") == "center"
            self.center += centered
            self.stack.append(tag if centered else None)
        elif tag == "center":
            self.flush()
            self.center += 1
        elif tag == "div" and self.table == 0:
            self.flush()
            centered = a.get("align") == "center"
            self.center += centered
            self.stack.append("div" if centered else None)

    def handle_endtag(self, tag):
        if tag == "table":
            self.table -= 1
        elif tag == "td":
            self.cells.append(" ".join("".join(self.buf).replace("\xa0", " ").split()))
            self.buf = []
        elif tag == "tr":
            cells = [c for c in self.cells if c]
            if cells:
                self.lines.append((" | ".join(cells), False))
            self.cells = []
        elif tag in ("i", "em"):
            self.buf.append(ITALIC_CLOSE)
        elif tag == "ol":
            self.flush()
            self.lists.pop()
        elif tag == "li":
            self.flush()
        elif tag in ("p", "blockquote", "h1", "h2", "h3") or (tag == "div" and self.table == 0):
            self.flush()
            if self.stack and self.stack.pop():
                self.center -= 1
        elif tag == "center":
            self.flush()
            self.center -= 1

    def handle_data(self, data):
        if self.pending and data.strip():
            self.pending = False
            if self.lists:
                kind, n = self.lists[-1]
                self.lists[-1][1] += 1
                if not re.match(r"\s*\(?\w{1,3}\)", data):
                    self.buf.append("(%s) " % (chr(96 + n) if kind == "a" else n))
        self.buf.append(data)


def page_lines(raw: bytes, start: str, end: str) -> list[tuple[str, bool]]:
    page = raw.decode("utf-8", errors="replace")
    walker = Walker()
    first = page.index(start)
    first = page.rindex("<p", 0, first) if page.rfind("<p", 0, first) > first - 300 else first
    walker.feed(page[first : page.index(end)])
    walker.flush()
    return walker.lines


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def plain(text: str) -> str:
    return text.replace(ITALIC_OPEN, "").replace(ITALIC_CLOSE, "")


def split_head(rest: str) -> tuple[str, str]:
    """`Heading. — text` (the heading may be in italics) -> (heading, text)."""
    rest = rest.lstrip(", ")
    m = re.match(rf"^{ITALIC_OPEN}(.*?){ITALIC_CLOSE}\s*\.?\s*[—–-]*\s*(.*)$", rest)
    if m and m.group(1).strip():
        head, text = m.group(1), m.group(2)
    else:
        m = re.match(r"^(.*?)\.?\s*[—–]+\s*(.*)$", plain(rest)) or re.match(r"^(.*?)\.\s+[-]\s+(.*)$", plain(rest))
        if not m:
            raise ValueError(f"no heading: {rest[:80]}")
        head, text = m.group(1), m.group(2)
    head = " ".join(plain(head).split()).strip(" .—-")
    return head + ".", plain(text).strip()


# ---------------------------------------------------------------------------------------------
# PD 442 as promulgated
# ---------------------------------------------------------------------------------------------


def enacted(raw: bytes) -> tuple[list[dict], list[dict]]:
    """The promulgated articles (n = number as promulgated, heading, text with paragraphs joined by
    \\n) and the structure lines: {"label", "index"} with the index of the next article."""
    articles: list[dict] = []
    structure: list[dict] = []
    current = None
    expected = 1
    pending: list[str] = []
    for text, centered in page_lines(raw, "PRELIMINARY TITLE", "Done in the City of Manila"):
        marker = re.match(r"^ART(?:ICLE)?\.?\s*(\d+)\b\.?\s*(.*)$", text, re.I) if not centered else None
        if marker:
            if int(marker.group(1)) != expected:
                raise ValueError(f"expected Art. {expected}, found {text[:50]}")
            head, body = split_head(marker.group(2))
            current = {"n": expected, "heading": head, "text": body}
            articles.append(current)
            expected += 1
        elif centered:
            pending.append(plain(text))
            structure.append({"label": plain(text), "index": len(articles)})
            current = None
        elif current is not None:
            current["text"] += "\n" + plain(text)
        else:
            raise ValueError(f"paragraph outside an article: {text[:80]}")
    for article in articles:
        article["text"] = nfc("\n".join(line for line in article["text"].split("\n") if line))
    return articles, structure


# ---------------------------------------------------------------------------------------------
# PD 570-A
# ---------------------------------------------------------------------------------------------


def pd570a_sections(raw: bytes) -> dict[int, list[str]]:
    """The 71 sections of PD 570-A: number -> the section's paragraphs. The first paragraph is the
    instruction ("Article 6 ... is hereby amended to read as follows:"); the rest are the quoted
    text. A section whose quoted text starts on the instruction's line is split at "as follows:"."""
    out: dict[int, list[str]] = {}
    current = None
    for text, _ in page_lines(raw, "NOW, THEREFORE", "DONE in the City"):
        m = re.match(r"^SECTIONS?\s+(\d+)\.\s*(.*)$", text)
        if m:
            current = out.setdefault(int(m.group(1)), [])
            text = m.group(2)
            cut = re.match(r"^(.*?as follows:)\s*(\S.*)$", text)
            if cut:
                current.append(plain(cut.group(1)))
                text = cut.group(2)
        if current is None:
            continue
        current.append(plain(text).strip())
    if sorted(out) != list(range(1, 72)):
        raise ValueError(f"PD 570-A has sections 1 to 71, found {sorted(out)}")
    return out


def quoted(paragraphs: list[str]) -> list[str]:
    """The paragraphs of a quoted block without the opening and closing quotation marks."""
    out = [p for p in paragraphs if p]
    out[0] = out[0].lstrip('"“ ')
    out[-1] = out[-1].rstrip(' "”\'')
    return out


# Sections that replace a whole article: section -> (number before, number after).
FULL = {
    1: (6, 6), 2: (12, 12), 3: (15, 15), 4: (17, 17), 6: (20, 21), 7: (21, 22), 8: (22, 23), 10: (24, 25),
    11: (25, 26), 13: (37, 38), 14: (38, 39), 19: (83, 83), 20: (91, 91), 21: (97, 97), 22: (104, 104),
    23: (111, 111), 24: (127, 127), 25: (139, 139), 26: (155, 155), 27: (163, 163), 30: (259, 260),
    33: (261, 262), 34: (263, 264), 35: (264, 265), 36: (265, 266), 40: (269, 269), 42: (302, 272),
    45: (272, 275), 48: (289, 292), 49: (290, 293), 51: (292, 295), 56: (307, 309), 58: (310, 312),
    60: (315, 317), 62: (327, 328), 63: (328, 329), 65: (330, 331), 66: (331, 332), 68: (338, 339),
    70: (341, 342),
}
# Sections that only renumber one article, and the sections that renumber a list of them.
RENUMBER = {9: (23, 24), 29: (258, 259), 39: (267, 268), 43: (268, 273), 44: (316, 274), 50: (291, 294),
            52: (293, 296), 64: (329, 330)}
RENUMBER_LISTS = (12, 15, 17, 46, 54, 55, 57, 59, 61, 67, 69)
# Old Art. 262 (Headquarters and Regional Branches) is not named by any section. Sections 33 and 34
# move Arts. 261 and 263 to 262 and 264, which leaves 263 free, and the Code still has the article
# (the consolidated text keeps it between the NLRC's creation and its appointments). It is read as
# renumbered to 263.
IMPLIED = {262: 263}


def article_block(paragraphs: list[str]) -> tuple[str, str, list[str]]:
    """`Art. 6. Applicability.—text` and the paragraphs after it -> (heading, first paragraph, rest)."""
    first = re.sub(r"^\s*Art(?:icle)?\.?\s*(?:\d[\d ]*|III)\.?\s*", "", paragraphs[0])
    heading, text = split_head(first)
    return heading, text, paragraphs[1:]


def renumbered(paragraphs: list[str]) -> dict[int, int]:
    """`Article 26, as Article 27 Article 27, as Article 28 ...` -> {26: 27, 27: 28, ...}."""
    pairs = re.findall(r"Article\s+([\d ]+?),\s+as\s+Article\s+([\d ]+?)(?=\s+Article|\W*$)", " ".join(paragraphs))
    return {int(a.replace(" ", "")): int(b.replace(" ", "")) for a, b in pairs}


def replace_labels(lines: list[str], new: list[str], labels: list[str]) -> list[str]:
    """Replace the paragraphs that start with `(x)` for each label by the new ones, in place."""
    lines = list(lines)
    for label, text in zip(labels, new):
        hit = [i for i, line in enumerate(lines) if line.startswith(f"({label}) ")]
        if len(hit) != 1:
            raise ValueError(f"paragraph ({label}) not found once")
        lines[hit[0]] = text
    return lines


def apply_570a(articles: list[dict], sections: dict[int, list[str]]) -> list[dict]:
    """The Code with PD 570-A applied: dicts with `n` (number after PD 570-A), `was` (number as
    promulgated, None for an article PD 570-A adds), heading and text, in the new order."""
    old = {a["n"]: dict(a) for a in articles}
    fate: dict[int, dict] = {n: {"n": n, "was": n, "heading": a["heading"], "text": a["text"]} for n, a in old.items()}
    for n, target in IMPLIED.items():
        fate[n]["n"] = target
    added: list[dict] = []

    def block(sec: int) -> tuple[str, str, list[str]]:
        return article_block(quoted(sections[sec][1:]))

    for sec, (before, after) in FULL.items():
        heading, text, rest = block(sec)
        fate[before].update(n=after, heading=heading, text="\n".join(p for p in [text] + rest if p))
    for sec, (before, after) in RENUMBER.items():
        fate[before]["n"] = after
    for sec in RENUMBER_LISTS:
        for before, after in renumbered(sections[sec][1:]).items():
            fate[before]["n"] = after
    # The partial sections print the article's number and heading, then only the paragraphs they
    # change. The paragraphs they leave alone stay as promulgated.
    # Section 16: the first paragraph of Art. 52 is replaced.
    heading, text, rest = block(16)
    assert not rest
    fate[52].update(n=53, heading=heading, text="\n".join([text] + fate[52]["text"].split("\n")[1:]))
    # Section 31: paragraphs (e), (g), (i), (j), (l) and (m) of Art. 260 are replaced; section 32
    # adds (o) as the last paragraph.
    heading, text, rest = block(31)
    assert text == ""
    lines = replace_labels(fate[260]["text"].split("\n"), rest, ["e", "g", "i", "j", "l", "m"])
    lines += quoted(sections[32][1:])
    fate[260].update(n=261, heading=heading, text="\n".join(lines))
    # Section 37: paragraph (d) of Art. 266 and the paragraphs after it are replaced; section 38
    # adds (e) as the last paragraph.
    heading, text, rest = block(37)
    assert text == ""
    lines = fate[266]["text"].split("\n")
    start = [i for i, line in enumerate(lines) if line.startswith("(d) ")]
    assert len(start) == 1
    lines = lines[: start[0]] + rest + quoted(sections[38][1:])
    fate[266].update(n=267, heading=heading, text="\n".join(lines))
    # Section 47: paragraph (p) of Art. 288 and the paragraphs up to "Any violation" are replaced.
    heading, text, rest = block(47)
    assert text.startswith("The following are")
    lines = fate[288]["text"].split("\n")
    start = [i for i, line in enumerate(lines) if line.startswith("(p) ")]
    stop = [i for i, line in enumerate(lines) if line.startswith("Any violation ")]
    assert len(start) == 1 and len(stop) == 1
    lines = lines[: start[0]] + rest + lines[stop[0] + 1 :]
    fate[288].update(n=291, heading=heading, text="\n".join(lines))
    # Section 53: paragraph (e) of Art. 294 is replaced.
    heading, text, rest = block(53)
    lines = replace_labels(fate[294]["text"].split("\n"), rest, ["e"])
    fate[294].update(n=297, heading=heading, text="\n".join(lines))
    # Section 18 repeals old Art. 81; sections 5 and 28 add Arts. 20 and 258.
    del fate[81]
    for sec, number in ((5, 20), (28, 258)):
        heading, text, rest = block(sec)
        added.append({"n": number, "was": None, "heading": heading, "text": "\n".join(p for p in [text] + rest if p)})
    result = sorted(list(fate.values()) + added, key=lambda a: a["n"])
    numbers = [a["n"] for a in result]
    if numbers != sorted(set(numbers)) or numbers != list(range(1, 343)):
        raise ValueError("PD 570-A numbering has a gap or a duplicate")
    return result


# ---------------------------------------------------------------------------------------------
# Ids
# ---------------------------------------------------------------------------------------------

# Article number after PD 570-A -> article id. The ids are the pre-2015 numbers of the Lawphil
# consolidated text (what data/labor/amendments.json uses), found by heading:
#
# 1. An article whose heading matches a consolidated heading (token overlap of at least 0.6,
#    increasing in order) is an anchor and takes that article's number.
# 2. Between two anchors, the articles left over are paired with the left-over consolidated
#    numbers in order. This is a label by position, not a claim that the two are one article:
#    the Code was rewritten after 1974 (Book IV Title II and III by PD 626, most of Book V by
#    RA 6715), so most of the old articles have no later counterpart.
# 3. An article with no number left is a "legacy" article. Its id is the number of the article
#    before it and a lower-case letter: `209-a`, `209-b`. No amending law inserts a lower-case id.
#
# The table was made once from the two lists and is kept as data. `check_ids` tests its shape.
IDS_TEXT = """
1:1 2:2 3:3 4:4 5:5 6:6 7:7 8:8 9:9 10:10 11:11 12:12 13:13 14:14 15:15 16:17 17:18 18:19
19:19-a 20:19-b 21:20 22:23 23:23-a 24:24 25:25 26:26 27:27 28:28 29:29 30:30 31:31 32:32 33:33
34:34 35:35 36:35-a 37:36 38:37 39:39 40:40 41:41 42:42 43:43 44:44 45:45 46:46 47:47 48:48
49:49 50:50 51:51 52:52 53:53 54:54 55:55 56:56 57:57 58:58 59:59 60:60 61:61 62:62 63:63 64:64
65:65 66:66 67:67 68:68 69:69 70:70 71:71 72:72 73:73 74:74 75:75 76:76 77:77 78:78 79:79 80:80
81:81 82:82 83:83 84:84 85:85 86:87 87:87-a 88:88 89:89 90:90 91:91 92:91-a 93:92 94:93 95:97
96:98 97:99 98:100 99:101 100:102 101:103 102:104 103:105 104:106 105:107 106:108 107:109
108:110 109:111 110:112 111:113 112:114 113:115 114:116 115:117 116:118 117:119 118:120 119:121
120:123 121:124 122:124-a 123:125 124:126 125:127 126:128 127:129 128:130 129:131 130:132
131:133 132:134 133:135 134:136 135:137 136:138 137:139 138:140 139:141 140:142 141:143 142:144
143:145 144:146 145:147 146:148 147:149 148:150 149:151 150:152 151:153 152:154 153:155 154:156
155:157 156:158 157:159 158:160 159:161 160:162 161:163 162:164 163:165 164:166 165:167
166:167-a 167:167-b 168:168 169:168-a 170:168-b 171:169 172:171 173:173 174:174 175:175
176:175-a 177:176 178:177 179:181 180:182 181:183 182:184 183:185 184:186 185:187 186:187-a
187:187-b 188:187-c 189:187-d 190:187-e 191:188 192:189 193:189-a 194:190 195:190-a 196:190-b
197:190-c 198:190-d 199:191 200:192 201:193 202:194 203:194-a 204:194-b 205:194-c 206:194-d
207:194-e 208:194-f 209:194-g 210:195 211:196 212:197 213:202 214:203 215:204 216:205 217:205-a
218:205-b 219:206 220:207 221:208 222:208-a 223:208-b 224:208-c 225:208-d 226:208-e 227:208-f
228:208-g 229:208-h 230:208-i 231:208-j 232:208-k 233:209 234:209-a 235:209-b 236:209-c
237:209-d 238:209-e 239:209-f 240:209-g 241:209-h 242:209-i 243:209-j 244:209-k 245:209-l
246:209-m 247:209-n 248:209-o 249:209-p 250:209-q 251:209-r 252:209-s 253:209-t 254:209-u
255:209-v 256:209-w 257:209-x 258:209-y 259:210 260:211 261:212 262:213 263:214 264:215 265:216
266:217 267:218 268:219 269:220 270:221 271:222 272:223 273:223-a 274:224 275:226 276:227
277:228 278:229 279:230 280:231 281:232 282:233 283:234 284:235 285:236 286:237 287:237-a
288:238 289:239 290:240 291:241 292:242 293:243 294:244 295:245 296:246 297:248 298:249
299:249-a 300:250 301:251 302:252 303:253 304:254 305:255 306:256 307:257 308:258 309:259
310:259-a 311:259-b 312:260 313:273 314:274 315:275 316:276 317:277 318:278 319:279 320:280
321:281 322:282 323:283 324:284 325:285 326:286 327:287 328:288 329:289 330:290 331:291 332:292
333:293 334:294 335:295 336:296 337:297 338:298 339:299 340:300 341:301 342:302
"""
IDS = {int(k): v for k, v in (pair.split(":") for pair in IDS_TEXT.split())}


def number_of(article_id: str) -> int:
    return int(re.match(r"\d+", article_id).group(0))


def check_ids(ids: dict[int, str]) -> None:
    """Every article has an id; ids are unique and never go down in number; an id with a letter is a
    lower-case legacy id."""
    if sorted(ids) != list(range(1, 343)):
        raise ValueError("IDS must cover Arts. 1 to 342")
    if len(set(ids.values())) != len(ids):
        raise ValueError("duplicate ids")
    last = 0
    for n in sorted(ids):
        if number_of(ids[n]) < last:
            raise ValueError(f"id {ids[n]} goes down at Art. {n}")
        last = number_of(ids[n])


# ---------------------------------------------------------------------------------------------
# The base text
# ---------------------------------------------------------------------------------------------


def book_keys(articles: list[dict], structure: list[dict], promulgated: list[dict]) -> dict[int, str]:
    """Number after PD 570-A -> the group key: the Preliminary Title with the Chapter on tenants,
    a Book, or a Title of Book IV."""
    marks = []  # (index of the next promulgated article, key)
    book = "Preliminary"
    for s in structure:
        label = s["label"].strip()
        m = re.match(r"^BOOK ([IVX]+)\b", label)
        if m:
            book = f"Book{roman(m.group(1)):02d}"
            marks.append((s["index"], book))
        elif re.match(r"^Title [IVXL]+$", label) and book == "Book04":
            # Title IV (Other Benefits) is one article, so it joins Title III's module.
            marks.append((s["index"], f"Book04/Title{min(roman(label.split()[1]), 3):02d}"))
    keys: dict[int, str] = {}
    last = "Preliminary"
    for article in articles:
        if article["was"] is not None:
            key = "Preliminary"
            for index, mark in marks:
                if article["was"] - 1 >= index:
                    key = mark
            last = key
        keys[article["n"]] = last
    return keys


def roman(text: str) -> int:
    values = {"I": 1, "V": 5, "X": 10, "L": 50}
    total = 0
    for i, ch in enumerate(text):
        if i + 1 < len(text) and values[text[i + 1]] > values[ch]:
            total -= values[ch]
        else:
            total += values[ch]
    return total


TITLES = {
    "Preliminary": "Preliminary Title and Emancipation of Tenants",
    "Book01": "Book I: Pre-Employment",
    "Book02": "Book II: Human Resources Development",
    "Book03": "Book III: Conditions of Employment",
    "Book04/Title01": "Book IV, Title I: Medical, Dental and Occupational Safety",
    "Book04/Title02": "Book IV, Title II: Employees Compensation and State Insurance Fund",
    "Book04/Title03": "Book IV, Titles III and IV: Medicare and Other Benefits",
    "Book05": "Book V: Labor Relations",
    "Book06": "Book VI: Post Employment",
    "Book07": "Book VII: Penal Provisions, Prescriptions, Transitory and Final Provisions",
}


def groups(articles: list[dict], keys: dict[int, str]) -> list[dict]:
    """One module per Book, Book IV by Title. A module starts where the key changes and the number
    of the id goes up; a change inside a run of ids with one number (a legacy id after its anchor)
    does not start a module."""
    runs: list[list[dict]] = []
    last_key = None
    for article in articles:
        key = keys[article["n"]]
        new_number = not runs or number_of(article["id"]) > number_of(runs[-1][-1]["id"])
        if key != last_key and new_number:
            runs.append([])
            runs[-1].append(dict(article, key=key))
        else:
            runs[-1].append(dict(article, key=runs[-1][0]["key"] if runs else key))
        last_key = key if key != last_key and new_number else last_key
    out = []
    for run in runs:
        key = run[0]["key"]
        out.append({"module": key, "from": run[0]["id"], "to": run[-1]["id"], "title": TITLES[key]})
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


def build(raw_corrections: bool = False) -> tuple[list[dict], dict[int, str]]:
    """The base text: the promulgated Code with PD 570-A applied, ids assigned and the corrections made."""
    check_ids(IDS)
    promulgated, structure = enacted(SOURCE.read_bytes())
    after = apply_570a(promulgated, pd570a_sections(PD570A.read_bytes()))
    keys = book_keys(after, structure, promulgated)
    articles = [{"id": IDS[a["n"]], "heading": a["heading"], "text": a["text"], "n": a["n"]} for a in after]
    if not raw_corrections and CORRECTIONS.exists():
        apply_corrections(articles, json.loads(CORRECTIONS.read_text(encoding="utf-8"))["corrections"])
    for article in articles:
        article["heading"] = nfc(article["heading"])
        article["text"] = nfc(article["text"])
    return articles, keys


def main() -> None:
    articles, keys = build("--raw" in sys.argv)
    config = json.loads(INSTRUMENT.read_text(encoding="utf-8"))
    out = {"date": config["base"]["effective"], "articles": [{k: a[k] for k in ("id", "heading", "text")} for a in articles]}
    VERSIONS.mkdir(parents=True, exist_ok=True)
    (VERSIONS / f"{out['date']}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    config["groups"] = groups(articles, keys)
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
