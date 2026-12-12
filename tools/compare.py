"""Compare the replayed text with an unofficial consolidated edition.

The edition is a saved page under data/rpc/sources/consolidated/. It is untrusted
data: it is parsed as text and never executed. Writes data/rpc/compare.json with
one entry per article whose words differ, each with both texts and a cause.

Run: uv run python tools/compare.py
"""

import difflib
import hashlib
import html
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import replay  # noqa: E402

RPC = ROOT / "data/rpc"
EDITION = RPC / "sources/consolidated/corpusjuris-act3815.html"
EDITION_URL = "https://thecorpusjuris.com/legislative/acts/act-no-3815.php"
# Witnesses break ties between our text and the edition. The E-Library page is an
# independent copy of the 1930 text, used for words that no law changed. The UMN page
# is a consolidated text (about 2004), used for amended words. It shares errors with
# the edition, so it only counts when it sides with our text.
WITNESSES = {
    "elib-act3815": (
        "Supreme Court E-Library, Act No. 3815 (1930 text)",
        "https://elibrary.judiciary.gov.ph/thebookshelf/showdocs/28/20426",
    ),
    "umn-rpc": (
        "University of Minnesota Human Rights Library, Revised Penal Code (unofficial consolidated text, about 2004)",
        "https://hrlibrary.umn.edu/research/Philippines/Revised-Penal-Code.html",
    ),
}
OUT = RPC / "compare.json"

CAUSES = {"missing-law", "extraction", "ocr", "consolidated"}

ARTICLE = re.compile(r'^<strong class="s">\s*Art(?:icle|\.)\s*(\d+(?:-[A-Za-z]+)?)\.?\s*</strong>\s*')
# The heading ends at the first </em> that follows a period or a dash; it may hold a nested <em>.
HEADING = re.compile(r'^<em class="st">(.*?[.—–-]\s*(?:<sup>.*?</sup>)?)</em>\s*', re.S)
# Editorial insertions of the edition, not statute text.
INSERTS = re.compile(
    r"\s*\((?:(?:Reinstated|Restored) by E\.\s?O\. No\. 187|Added by R\.\s?A\. No\. \d+|Congress(?: of the Philippines)?)\)\.?"
    r"|\s*\[[^\]]*\]"
    r"|\s+Section (?:One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten)\.\s.*$"
)
# Editorial notes the edition appends to a paragraph, such as "(As amended by R.A. No. 7659.)".
NOTE = re.compile(
    r"\s*\((?:<em>)?\s*(?:As amended by|R\.\s?A\. No|P\.\s?D\. No|E\.\s?O\. No|B\.\s?P\. Blg|C\.\s?A\. No|Act No)"
    r"[^()]*(?:\([^()]*\)[^()]*)*\)\.?$"
)


def plain(fragment: str) -> str:
    fragment = re.sub(r"<sup>.*?</sup>", "", fragment, flags=re.S)
    fragment = re.sub(r"<[^>]+>", "", fragment)
    fragment = html.unescape(fragment).replace("\xa0", " ")
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", fragment).strip())


def blocks(page: str) -> list[tuple[str, str]]:
    """Return (kind, inner html) for each paragraph, table row and division heading of the body."""
    body = page[page.index('itemprop="articleBody"'):]
    notes = body.find('<a id="fn001"')
    if notes != -1:
        body = body[: body.rfind("<p", 0, notes)]
    out = []
    for match in re.finditer(r"<(p|h[1-6]|tr)\b[^>]*>(.*?)</\1>", body, re.S):
        tag, inner = match.groups()
        if tag == "tr":
            cells = [plain(c) for c in re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", inner, re.S)]
            out.append(("row", " | ".join(cells)))
        else:
            out.append(("p" if tag == "p" else "division", inner.strip()))
    return out


def parse_edition(path: pathlib.Path = EDITION) -> dict[str, dict]:
    """Return {article id: {heading, text}} from the saved edition."""
    articles: dict[str, dict] = {}
    current = None
    for kind, inner in blocks(path.read_text(encoding="utf-8")):
        if kind == "division":
            current = None
            continue
        if kind == "p":
            art_id = None
            match = ARTICLE.match(inner)
            if match:
                art_id = match.group(1)
                rest = inner[match.end():]
            elif inner.startswith('<em class="st">Preliminary Article.'):
                art_id, rest = "0", inner
            if art_id is not None:
                head = HEADING.match(rest)
                heading = plain(head.group(1)) if head else ""
                rest = rest[head.end():] if head else rest
                heading = re.sub(r"\s*[-–—]+$", "", heading)
                current = articles.setdefault(art_id, {"heading": heading, "lines": []})
                line = plain(rest)
                if line:
                    current["lines"].append(line)
                continue
        if current is None:
            continue
        line = plain(inner)
        if line:
            current["lines"].append(line)
    result = {}
    for art_id, item in articles.items():
        lines = [INSERTS.sub("", NOTE.sub("", line)) for line in item["lines"]]
        result[art_id] = {"heading": item["heading"], "text": "\n".join(line for line in lines if line)}
    return result


def norm(text: str | None) -> str:
    """Text reduced to its words: no accents, punctuation, peso signs, case or spacing."""
    if text is None:
        return ""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch)).lower()
    text = re.sub(r"[‐‑–—-]+", " ", text)
    text = re.sub(r"[₱]|\bp(?=\d)", "", text)
    text = re.sub(r"(?<=\d)[,.](?=\d)", "", text)
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def words(text: str | None) -> list[str]:
    return norm(text).split()


def ratio(a: str | None, b: str | None) -> float:
    return difflib.SequenceMatcher(None, words(a), words(b), autojunk=False).ratio()


def parse_witness(path: pathlib.Path, order: list[str]) -> dict[str, str]:
    """Split a second edition into articles, accepting only ids in our order, so a cross reference is not a split."""
    page = path.read_text(encoding="utf-8", errors="replace")
    page = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", page, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", page)).replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    out: dict[str, str] = {}
    pos = order.index("1")
    starts = []
    for match in re.finditer(r"(?<![\w.])Art(?:icle|\.)\s*(\d+(?:-?[A-Za-z]+)?)\s*\.", text, re.I):
        art = match.group(1).replace("-", "").upper()
        # The next few ids in our order; an id further ahead is a cross reference.
        for step, want in enumerate(order[pos:pos + 8]):
            if want.replace("-", "").upper() == art:
                starts.append((want, match.start()))
                pos += step + 1
                break
    for (art, begin), nxt in zip(starts, starts[1:] + [(None, len(text))]):
        out[art] = text[begin:nxt[1]]
    return out


UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate("_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()) if w != "_"}
SPELLING = {"art": "article", "correctional": "correccional", "correcional": "correccional", "falsificacion": "falsification", "2d": "2nd", "3d": "3rd"}


def numerals(tokens: list[str]) -> list[str]:
    """Number words to digits ('two hundred fifty' to '250'), for spotting a style difference."""
    out: list[str] = []
    total = current = None
    for token in tokens + ["<end>"]:
        if token in UNITS or token in TENS:
            current = (current or 0) + UNITS.get(token, 0) + TENS.get(token, 0)
            continue
        if token in ("hundred", "thousand", "million") and current is not None:
            current *= {"hundred": 100, "thousand": 1000, "million": 1000000}[token]
            if token != "hundred":
                total, current = (total or 0) + current, None
            continue
        if total is not None or current is not None:
            out.append(str((total or 0) + (current or 0)))
            total = current = None
        if token != "<end>":
            out.append(SPELLING.get(token, token))
    return out


def is_style(ours: list[str], edition: list[str]) -> bool:
    """True when two word runs differ only in spelling style: numerals, spacing, 'Art.' for 'Article'."""
    a, b = numerals(ours), numerals(edition)
    return a == b or "".join(a) == "".join(b)


def judge_hunks(base: str | None, theirs: str | None, witness: str | None, limit: int = 40) -> list[dict]:
    """Word differences between our text and the edition, each with what the witness edition prints."""
    a, b = words(base), words(theirs)
    table = {(True, False): "ours", (False, True): "edition", (True, True): "both", (False, False): "neither"}
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        if is_style(a[i1:i2], b[j1:j2]):
            verdict = "style"
        elif witness is None:
            verdict = "none"
        else:
            # First with every word; then without item numbers, which the E-Library page drops.
            for keep in (lambda t: True, lambda t: not t.isdigit()):
                w = " " + " ".join(t for t in words(witness) if keep(t)) + " "
                ours = " " + " ".join([t for t in a[max(0, i1 - 3):i1] if keep(t)] + a[i1:i2] + [t for t in a[i2:i2 + 3] if keep(t)]) + " "
                edition = " " + " ".join([t for t in b[max(0, j1 - 3):j1] if keep(t)] + b[j1:j2] + [t for t in b[j2:j2 + 3] if keep(t)]) + " "
                verdict = table[(ours in w, edition in w)]
                if verdict in ("ours", "edition"):
                    break
        out.append({"ours": " ".join(a[i1:i2]), "edition": " ".join(b[j1:j2]), "witness": verdict})
    return out


def hunk_digest(hunks: list[dict]) -> str:
    """Short hash of the word differences, so a judgment is tied to the exact words it judged."""
    data = json.dumps([[h["ours"], h["edition"]] for h in hunks], ensure_ascii=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()[:12]


def history(versions: list[dict]) -> dict[str, list[tuple[str, str | None]]]:
    """{article id: [(date, text)]} for each date the text changed."""
    out: dict[str, list] = {}
    for version in versions:
        for article in version["articles"]:
            seen = out.setdefault(article["id"], [])
            if not seen or seen[-1][1] != article["text"]:
                seen.append((version["date"], article["text"]))
    return out


def laws_after(date: str, article: str) -> list[str]:
    laws = replay.law_order(json.loads((RPC / "amendments.json").read_text(encoding="utf-8"))["laws"])
    return [law["id"] for law in laws if law["effective"] > date and any(c["article"] == article for c in law["changes"])]


def compare(versions: list[dict], edition: dict[str, dict], witnesses: dict[str, dict[str, str]], judged: dict[str, tuple[str, str]]) -> list[dict]:
    latest = {a["id"]: a for a in versions[-1]["articles"]}
    past = history(versions)
    order = list(latest) + [i for i in edition if i not in latest]
    out = []
    for art in order:
        ours = latest.get(art)
        theirs = edition.get(art)
        our_text = ours["text"] if ours else None
        their_text = theirs["text"] if theirs else None
        if words(our_text) == words(their_text):
            continue
        entry = {"article": art}
        # The edition may hold a text in force earlier: it predates a later law.
        dates = past.get(art, [("", None)])
        base_date, base = max(reversed(dates), key=lambda dt: ratio(dt[1], their_text))
        stale = laws_after(base_date, art) if base_date and base_date != dates[-1][0] else []
        name = "elib-act3815" if base_date == versions[0]["date"] else "umn-rpc"
        hunks = judge_hunks(base, their_text, witnesses[name].get(art)) if words(base) != words(their_text) else []
        entry["edition_closest"] = base_date
        if hunks:
            entry["witness"] = name
        if art in judged and judged[art][2] != hunk_digest(hunks):
            # The words changed since the judgment was written: judge again.
            entry["cause"] = "unclassified"
            entry["note"] = f"Judged differences changed; expected digest {judged[art][2]}, got {hunk_digest(hunks)}."
        elif art in judged:
            entry["cause"], entry["note"] = judged[art][:2]
            if stale:
                entry["note"] += f" The edition also lacks {', '.join(stale)}."
        elif not hunks and stale:
            entry["cause"] = "consolidated"
            entry["note"] = f"Edition holds the text in force from {base_date}. It lacks {', '.join(stale)}."
        elif hunks and all(h["witness"] in ("ours", "style") for h in hunks) and theirs is not None:
            entry["cause"] = "consolidated"
            entry["note"] = "Edition misprints or restyles words; the witness edition prints our words."
            if stale:
                entry["note"] += f" It also lacks {', '.join(stale)}."
        else:
            entry["cause"], entry["note"] = "unclassified", ""
        if art in DECIDE:
            entry["decide"] = DECIDE[art]
        if hunks:
            entry["hunks"] = hunks
        entry["ours"] = {"heading": ours["heading"], "text": our_text} if ours else None
        entry["edition"] = theirs
        out.append(entry)
    return out


# Per-article judgments for differences that the witness check does not settle.
# Each value is (cause, note, digest of the judged hunks). Causes: missing-law, extraction, ocr, consolidated.
JUDGED: dict[str, tuple[str, str, str]] = {
    '14': (
        'consolidated',
        "Edition drops items 18 and 19 text and misprints words. Our text is the 1930 text (E-Library agrees) with RA 5438's item 20.",
        'be35ee22471b',
    ),
    '27': (
        'consolidated',
        "RA 7659 prints 'in which case, it shall be' for prision mayor; the edition keeps the 1930 'its duration'. Our text follows RA 7659 as printed. User decision 2026-12-11: keep our text; the edition reading is an edition error.",
        '68892166a6e4',
    ),
    '29': (
        'consolidated',
        'Edition drops or misprints words. Our text follows EO 214 as printed; the edition and the UMN witness share these errors.',
        '0a3136010984',
    ),
    '39': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 5465 as printed; the edition and the UMN witness share these errors.',
        '6b7fb0bed6c0',
    ),
    '47': (
        'consolidated',
        "Edition drops the number words 'twenty' and 'ten' and reads 'after' for 'from'. Our text follows RA 7659 as printed.",
        'e4cab32a6525',
    ),
    '61': (
        'consolidated',
        'Edition repeats a phrase in rule 3 and misprints words. Our text follows CA 217 as printed; the 1930 E-Library text agrees on rule 3.',
        'b0067b9222f0',
    ),
    '62': (
        'consolidated',
        "RA 7659 prints 'committed by any group who belongs to an organized/syndicated crime group'; the edition reads 'any person'. Our text follows RA 7659 as printed. User decision 2026-12-11: keep our text; the edition reading is an edition error.",
        '3cab03479660',
    ),
    '70': (
        'consolidated',
        'Edition numbers the scale 1 to 11 and misprints words. Our text follows CA 217 as printed.',
        'f3ead035b474',
    ),
    '71': (
        'consolidated',
        'Edition drops or misprints words. Our text follows CA 217 as printed; the edition and the UMN witness share these errors.',
        '11af2ea12eb8',
    ),
    '80': (
        'consolidated',
        'Repealed by PD 1179 (our data, text null). The edition still prints the CA 99 and RA 47 text with a note that PD 603 repealed it.',
        '94b5ec3c4d2f',
    ),
    '81': (
        'consolidated',
        "Edition drops 'the' twice and repeats a phrase. Our text follows RA 8177 as printed. RA 9346 bars the death penalty without changing this text, so the article keeps the lethal injection text.",
        'b852ff4a359d',
    ),
    '88-a': (
        'consolidated',
        'Inserted by RA 11362 (2019). The edition predates it.',
        '0322e908f1b6',
    ),
    '90': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 4661 as printed; the edition and the UMN witness share these errors.',
        'ed97efdf2133',
    ),
    '114': (
        'consolidated',
        "RA 7659 prints 'within the Philippines'; the edition keeps the older 'Philippine'. Our text follows RA 7659 as printed.",
        '4caaa28d6349',
    ),
    '134-A': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 6968 as printed; the edition and the UMN witness share these errors.',
        '32d7d5865a34',
    ),
    '135': (
        'consolidated',
        'The edition swaps two penalties: prision mayor (maximum) for a coup participant in government service, reclusion temporal (maximum) for one not in government service. RA 6968 on Lawphil, on the Supreme Court E-Library (elib-ra6968) and on the ChanRobles RA 6968 page reads the other way, as our text does. The saved ChanRobles consolidated page (chanrobles-book2) swaps them like the edition. No signed scan was found.',
        'fd9002f5bf88',
    ),
    '136': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 6968 as printed; the edition and the UMN witness share these errors.',
        '3786afc2df80',
    ),
    '142': (
        'consolidated',
        "Edition reads 'cabal and meet' for 'cabal or meet' in the text EO 187 restored (CA 202). Our text follows CA 202 as printed.",
        'e3002260b0ef',
    ),
    '144': (
        'consolidated',
        'Edition drops or misprints words. Our text follows CA 264 as printed; the edition and the UMN witness share these errors.',
        'd87753d4eb56',
    ),
    '152': (
        'consolidated',
        'Edition drops or misprints words. Our text follows PD 299 as printed; the edition and the UMN witness share these errors.',
        '0fb2d4fe6cff',
    ),
    '177': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 379 as printed; the edition and the UMN witness share these errors.',
        '189fe5d70493',
    ),
    '186': (
        'consolidated',
        'Repealed by RA 10667 (2015). The edition prints the RA 1956 text with errors.',
        '3cb5d770b575',
    ),
    '188': (
        'consolidated',
        'Repealed by RA 8293 (1998). The edition prints the RA 172 text with errors.',
        '40e59866b002',
    ),
    '189': (
        'consolidated',
        'Repealed by RA 8293 (1998). The edition prints the RA 172 text with errors.',
        'e9bddfca3f23',
    ),
    '190': (
        'consolidated',
        'Repealed by RA 6425 (1972). The edition prints the RA 2060 text with errors.',
        'c3a300109b6a',
    ),
    '195': (
        'consolidated',
        "Edition reads 'arresto mayor' for 'arresto menor' in (a) and misprints other words. Our text follows CA 235 as printed; the 1930 E-Library text agrees on 'arresto menor'.",
        'b82354f4aaa7',
    ),
    '199': (
        'consolidated',
        "Edition stops after 'imposed upon' and drops the list of acts. Our text is the 1930 text.",
        '81430d3190ff',
    ),
    '201': (
        'consolidated',
        'Edition drops or misprints words. Our text follows PD 969 as printed; the edition and the UMN witness share these errors.',
        '1ebf4a14d3e3',
    ),
    '210': (
        'consolidated',
        "Edition cites BP 872 and ends paragraph 3 at 'prision correccional in its maximum period'. BP 872 amends an energy law; BP 871 amends Arts. 210 and 211 and reads 'prision correccional in its maximum period to prision mayor in its minimum period'. Our text follows BP 871 as printed. User decision 2026-12-11: keep our text; the edition reading is an edition error.",
        'd1079b83604f',
    ),
    '211': (
        'consolidated',
        "Edition drops 'suspension' from the BP 871 penalty. Our text follows BP 871 as printed.",
        '2d526647e23e',
    ),
    '217': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 1060 as printed; the edition and the UMN witness share these errors.',
        '7155803256b5',
    ),
    '235': (
        'consolidated',
        'Edition holds the EO 62 text with misprints. It lacks RA 10951.',
        'fe029826c62b',
    ),
    '252': (
        'consolidated',
        "Edition reads 'arresto mayor from five to fifteen days'. The 1930 text (Lawphil and E-Library) reads 'arresto from five to fifteen days'.",
        'a32d0c864844',
    ),
    '266-B': (
        'consolidated',
        'Edition drops two paragraphs (attempted rape with homicide; rape with homicide) and moves others. Our text follows RA 8353 as printed.',
        'b496d6b3a77c',
    ),
    '268': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 18 as printed; the edition and the UMN witness share these errors.',
        '2f48a504dee4',
    ),
    '271': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 18 as printed; the edition and the UMN witness share these errors.',
        'bb0dc62352a9',
    ),
    '286': (
        'consolidated',
        'Edition holds the RA 7890 text. It lacks RA 10951.',
        '749faa8f20a8',
    ),
    '294': (
        'consolidated',
        "Edition misprints 'subdivision 1 of Article 263' as '23'. Our text follows RA 7659.",
        '98506d046345',
    ),
    '295': (
        'consolidated',
        "RA 373 quotes only the first paragraph; the RA 12 sentence on the leader of the band stays (user decision 2026-12-11). Edition drops 'street' and misprints 'passengers'.",
        '0de06a8b3838',
    ),
    '296': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 12 as printed; the edition and the UMN witness share these errors.',
        '3d21f147234d',
    ),
    '299': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 18 as printed; the edition and the UMN witness share these errors.',
        '623a5fc8dd71',
    ),
    '302': (
        'consolidated',
        "Edition reads 'prision correccional if' and drops 'in its medium and maximum periods, provided that'. Our text follows CA 417 as printed; the 1930 E-Library text agrees.",
        '9025c51f2bf6',
    ),
    '306': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 12 as printed; the edition and the UMN witness share these errors.',
        'd901c6dd0ec7',
    ),
    '310': (
        'consolidated',
        'Edition drops or misprints words. Our text follows BP 71 as printed; the edition and the UMN witness share these errors.',
        'ef0e34ec0fef',
    ),
    '315': (
        'consolidated',
        "Edition reads 'under the provisions' for 'and for the purpose of the other provisions' in 1st, drops 'medium and' and reads 'period' in 4th, reads 'or' for 'of' in 1(b) and 'of any third person', drops 'a' before 'hotel', and restyles 2d and 3d. Our text is the 1930 text with the CA 157 and RA 4885 splices; the 1930 E-Library text agrees on the 1930 words.",
        'faa49ec7456e',
    ),
    '320': (
        'consolidated',
        "Edition reads 'burnings, or committed' and misprints 'occassions', 'ordinance'. Our text follows RA 7659 as printed.",
        'b413c6c257eb',
    ),
    '321': (
        'consolidated',
        "Edition reads 'punishable by reclusion temporal or reclusion perpetua' and adds a clause to 3(c). Our text follows RA 5467 as printed: 'punished by reclusion temporal to reclusion perpetua'. User decision 2026-12-11: keep our text; the edition reading is an edition error.",
        '678162a14421',
    ),
    '326-B': (
        'consolidated',
        "Edition drops 'electronic contrivance designed to start a fire, or ashes'. Our text follows RA 5467 as printed.",
        'f0411fb196b6',
    ),
    '329': (
        'consolidated',
        "Edition adds 'pesos' after 1,000. Our text follows Act 3999 as printed.",
        '7ab4f85ffc3c',
    ),
    '335': (
        'consolidated',
        'Repealed by RA 8353 (1997). The edition prints the RA 4111 text.',
        '2f48a504dee4',
    ),
    '340': (
        'consolidated',
        'Edition drops or misprints words. Our text follows BP 92 as printed; the edition and the UMN witness share these errors.',
        '3a2ea687cef1',
    ),
    '341': (
        'consolidated',
        'Edition drops or misprints words. Our text follows BP 186 as printed; the edition and the UMN witness share these errors.',
        '562c0c923812',
    ),
    '360': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 4363 as printed; the edition and the UMN witness share these errors.',
        '18ef16b3f5a6',
    ),
    '365': (
        'consolidated',
        'Edition drops or misprints words. Our text follows RA 1790 as printed; the edition and the UMN witness share these errors.',
        '5a0b3c997f71',
    ),
}

# Differences the user rules on at the replay gate.
DECIDE: dict[str, str] = {
    '135': 'Our text follows RA 6968 as printed on Lawphil and the Supreme Court E-Library: reclusion temporal (maximum) for a coup participant in government service, prision mayor (maximum) for others. No signed scan was found. Keep?',
}


def build() -> dict:
    versions = replay.replay("rpc")
    edition = parse_edition()
    order = [a["id"] for a in versions[-1]["articles"]]
    witnesses = {name: parse_witness(RPC / f"sources/consolidated/{name}.html", order) for name in WITNESSES}
    diffs = compare(versions, edition, witnesses, JUDGED)
    summary: dict[str, int] = {}
    for entry in diffs:
        summary[entry["cause"]] = summary.get(entry["cause"], 0) + 1
    return {
        "edition": {
            "name": "The Corpus Juris, Act No. 3815 (unofficial consolidated text)",
            "url": EDITION_URL,
            "file": str(EDITION.relative_to(ROOT)),
            "sha256": hashlib.sha256(EDITION.read_bytes()).hexdigest(),
        },
        "witnesses": {
            name: {
                "name": title,
                "url": url,
                "file": f"data/rpc/sources/consolidated/{name}.html",
                "sha256": hashlib.sha256((RPC / f"sources/consolidated/{name}.html").read_bytes()).hexdigest(),
            }
            for name, (title, url) in WITNESSES.items()
        },
        "compared_with": versions[-1]["date"],
        "articles": {"ours": len(versions[-1]["articles"]), "edition": len(edition)},
        "summary": dict(sorted(summary.items())),
        "differences": diffs,
    }


def main() -> int:
    data = build()
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data["summary"]), len(data["differences"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
