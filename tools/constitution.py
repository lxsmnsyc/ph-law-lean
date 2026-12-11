"""1987 Constitution: fetch, parse and generate Lean modules.

    uv run python tools/constitution.py fetch      # data/const/sources/cons1987.html + hash
    uv run python tools/constitution.py parse      # data/const/text.json, data/const/source.json
    uv run python tools/constitution.py lean       # PhLaw/Const/*.lean and PhLaw/Const.lean
    uv run python tools/constitution.py scan       # dictionary scan for OCR errors

Section ids: `preamble`, `art<N>.sec<M>`, `ordinance.sec<M>`. Article I has one
unnumbered paragraph in the source and gets `art1.sec1`.
"""

import hashlib
import json
import re
import sys
import unicodedata
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "const"
SOURCE_HTML = DATA / "sources" / "cons1987.html"
CORRECTIONS = DATA / "corrections.json"
TEXT_JSON = DATA / "text.json"
SOURCE_JSON = DATA / "source.json"
LEAN_DIR = ROOT / "PhLaw" / "Const"
URL = "https://lawphil.net/consti/cons1987.html"
WIKI_URL = "https://en.wikisource.org/wiki/Constitution_of_the_Philippines_(1987)"
WIKI_HTML = DATA / "sources" / "wikisource1987.html"
SEC_PREFIX_RE = re.compile(r"^(?:Section|SEC\.?) (\d+)\.\s*(.*)$", re.S)

ROMAN = {
    "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9,
    "X": 10, "XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15, "XVI": 16,
    "XVII": 17, "XVIII": 18,
}
SECTION_RE = re.compile(r"^Section (\d+)\.\s*(.*)$", re.S)
ARTICLE_RE = re.compile(r"^ARTICLE ([IVX]+)$")
SUBARTICLE_RE = re.compile(r"^([A-D])\. [A-Z ]+$")
END_OF_TEXT = "The foregoing proposed Constitution"


def fetch() -> None:
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = resp.read()
    SOURCE_HTML.parent.mkdir(parents=True, exist_ok=True)
    SOURCE_HTML.write_bytes(body)
    digest = hashlib.sha256(body).hexdigest()
    (SOURCE_HTML.parent / "cons1987.html.sha256").write_text(
        f"{digest}  cons1987.html\n", encoding="utf-8"
    )
    print(digest)


def load_corrections() -> dict:
    return json.loads(CORRECTIONS.read_text(encoding="utf-8"))


def apply_corrections(text: str, items: list[dict], where: str) -> str:
    for item in items:
        count = text.count(item["from"])
        if count != 1 and not (item.get("all") and count > 1):
            raise SystemExit(f"{where} correction occurs {count} times: {item['from']!r}")
        text = text.replace(item["from"], item["to"])
    return text


class Lines(HTMLParser):
    """Flatten the page into (kind, text) lines. Kinds: `center`, `body`.

    A list item in an `<ol>` gets a `(1)` or `(a)` prefix. Items in a `<ul>`
    get none. Tables (signature lists) are skipped.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.lines: list[tuple[str, str]] = []
        self.buf: list[str] = []
        self.center = 0
        self.table = 0
        self.lists: list[list] = []  # [kind, type, counter]
        self.pending_prefix = ""

    def flush(self) -> None:
        text = re.sub(r"\s+", " ", "".join(self.buf)).strip()
        self.buf = []
        if text and self.pending_prefix:
            text = self.pending_prefix + text
            self.pending_prefix = ""
        if text:
            self.lines.append(("center" if self.center else "body", text))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "table":
            self.flush()
            self.table += 1
        elif tag == "center":
            self.flush()
            self.center += 1
        elif tag == "p":
            self.flush()
            if (attrs.get("align") or "").strip('"') == "center":
                self.center += 1
                self.lists.append(["p-center", None, 0])
        elif tag in ("ol", "ul"):
            self.flush()
            self.lists.append([tag, attrs.get("type"), 0])
        elif tag == "li":
            self.flush()
            for entry in reversed(self.lists):
                if entry[0] in ("ol", "ul"):
                    if entry[0] == "ol":
                        entry[2] += 1
                        n = entry[2]
                        mark = chr(ord("a") + n - 1) if entry[1] == "a" else str(n)
                        self.pending_prefix = f"({mark}) "
                    break
        elif tag == "br":
            self.flush()

    def handle_endtag(self, tag):
        if tag == "table":
            self.flush()
            self.table = max(0, self.table - 1)
        elif tag == "center":
            self.flush()
            self.center = max(0, self.center - 1)
        elif tag == "p":
            self.flush()
            if self.lists and self.lists[-1][0] == "p-center":
                self.lists.pop()
                self.center = max(0, self.center - 1)
        elif tag in ("ol", "ul"):
            self.flush()
            for i in range(len(self.lists) - 1, -1, -1):
                if self.lists[i][0] == tag:
                    del self.lists[i]
                    break
        elif tag == "li":
            self.flush()

    def handle_data(self, data):
        if not self.table:
            self.buf.append(data)


def parse_lines(html: str) -> list[tuple[str, str]]:
    start = html.rindex("<p", 0, html.index("<b>PREAMBLE"))
    html = html[start:]
    # The signature table is never closed and swallows the Ordinance heading.
    cut_from = html.index("<p>Adopted:</p>")
    cut_to = html.index('<p align="center"><b>ORDINANCE')
    html = html[:cut_from] + html[cut_to:]
    parser = Lines()
    parser.feed(html)
    parser.flush()
    return parser.lines


def parse_entries(html: str) -> list[dict]:
    lines = parse_lines(html)
    entries: list[dict] = []
    current: dict | None = None
    scope = "preamble"  # preamble, art<N>, ordinance, done
    in_text = False
    for kind, text in lines:
        sub = SUBARTICLE_RE.match(text)
        if sub and scope.startswith("art9"):
            scope, current = f"art9{sub.group(1)}", None
            continue
        if kind == "center":
            m = ARTICLE_RE.match(text)
            if text == "PREAMBLE":
                scope, current, in_text = "preamble", None, True
                entries.append({"id": "preamble", "heading": "", "text": ""})
                current = entries[-1]
            elif m:
                scope, current = f"art{ROMAN[m.group(1)]}", None
                in_text = False
            elif text.startswith("ORDINANCE"):
                # The Lawphil Ordinance stops at Metro Manila. Wikisource has all of it.
                scope, current, in_text = "done", None, False
            elif text.startswith("MEMBERS OF THE CONSTITUTIONAL"):
                scope, current = "done", None
            elif scope.startswith("art") and current is None and not in_text:
                pass  # article title, kept out of the text
            continue
        if scope == "done":
            continue
        if text.startswith(END_OF_TEXT):
            current = None
            scope = "tail"
            continue
        if scope == "tail":
            continue
        m = SECTION_RE.match(text)
        if m:
            current = {"id": f"{scope}.sec{m.group(1)}", "heading": "", "text": m.group(2)}
            entries.append(current)
            continue
        if current is None:
            if scope.startswith("art"):
                # Article I: one paragraph with no section number.
                current = {"id": f"{scope}.sec1", "heading": "", "text": text}
                entries.append(current)
            continue
        current["text"] = (current["text"] + "\n" + text) if current["text"] else text
    return entries


def parse_ordinance(html: str) -> list[dict]:
    """The Ordinance from the Wikisource page: Sections 1 to 4, in full."""
    start = html.index("<b>ORDINANCE")
    end = html.index("licenseContainer", start)
    parser = Lines()
    parser.feed(html[start:end])
    parser.flush()
    entries: list[dict] = []
    current: dict | None = None
    for _, text in parser.lines:
        m = SEC_PREFIX_RE.match(text)
        if m:
            current = {"id": f"ordinance.sec{m.group(1)}", "heading": "", "text": m.group(2)}
            entries.append(current)
        elif current is not None:
            current["text"] += "\n" + text
    return entries


def parse() -> None:
    corrections = load_corrections()
    html = SOURCE_HTML.read_text(encoding="ascii")
    html = apply_corrections(html, corrections.get("html", []), "html")
    entries = parse_entries(html)
    entries += parse_ordinance(WIKI_HTML.read_text(encoding="utf-8"))
    for entry in entries:
        entry["text"] = unicodedata.normalize("NFC", entry["text"])
    by_id = {e["id"]: e for e in entries}
    for item in corrections.get("text", []):
        target = by_id[item["id"]]
        target["text"] = apply_corrections(target["text"], [item], item["id"])
    ids = [e["id"] for e in entries]
    if len(set(ids)) != len(ids):
        raise SystemExit("duplicate ids")
    TEXT_JSON.write_text(render_json({"articles": entries}), encoding="utf-8")
    text_bytes = TEXT_JSON.read_bytes()
    source = {
        "instrument": "const",
        "url": URL,
        "html_sha256": hashlib.sha256(SOURCE_HTML.read_bytes()).hexdigest(),
        "ordinance_url": WIKI_URL,
        "ordinance_revision": "oldid 15445136, 12 October 2025",
        "ordinance_html_sha256": hashlib.sha256(WIKI_HTML.read_bytes()).hexdigest(),
        "ordinance_note": "Lawphil's Ordinance is truncated (Metropolitan Manila only, one section). The Ordinance comes from Wikisource, which has Sections 1 to 4 in full.",
        "text_sha256": hashlib.sha256(text_bytes).hexdigest(),
        "sections": len(entries),
    }
    SOURCE_JSON.write_text(render_json(source), encoding="utf-8")
    counts = section_counts(entries)
    print(json.dumps(counts))


def render_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def section_counts(entries: list[dict]) -> dict:
    counts: dict[str, int] = {}
    for entry in entries:
        scope = entry["id"].split(".")[0]
        counts[scope] = counts.get(scope, 0) + 1
    return counts


# Lean generation -------------------------------------------------------------


def lean_string(text: str) -> str:
    out = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{out}"'


def module_name(scope: str, index: int) -> str:
    """Modules sort in document order, because `dump` follows import order."""
    if scope == "preamble":
        label = "Preamble"
    elif scope == "ordinance":
        label = "Ordinance"
    else:
        label = "Art" + scope[3:]
    return f"Part{index:02d}{label}"


def scope_names(entries: list[dict]) -> list[tuple[str, str]]:
    return [(scope, module_name(scope, i)) for i, scope in enumerate(scope_order(entries))]


def render_module(scope: str, entries: list[dict]) -> str:
    lines = ["-- Generated by tools/constitution.py. Do not edit by hand.", "import PhLaw.Kernel"]
    if scope == "preamble":
        # `const.preamble` is a single constant, so it lives directly in `PhLaw.const`.
        ns, names = "PhLaw.const", ["preamble"]
        defs = [
            f'def preamble : Provision := provision "preamble" "" (text! {lean_string(entries[0]["text"])})'
        ]
    else:
        ns, names, defs = f"PhLaw.const.{scope}", [], []
        for entry in entries:
            num = entry["id"].split(".")[1]
            names.append(num)
            defs.append(
                f'def {num} : Provision := provision "{entry["id"]}" "" (text! {lean_string(entry["text"])})'
            )
    lines.append(f"namespace {ns}")
    lines.append("open PhLaw")
    lines.extend(defs)
    lines.append('register_instrument "const" [' + ", ".join(names) + "]")
    lines.append(f"end {ns}")
    return "\n".join(lines) + "\n"


def scope_order(entries: list[dict]) -> list[str]:
    seen: list[str] = []
    for entry in entries:
        scope = entry["id"].split(".")[0]
        if scope not in seen:
            seen.append(scope)
    return seen


def lean() -> None:
    entries = json.loads(TEXT_JSON.read_text(encoding="utf-8"))["articles"]
    LEAN_DIR.mkdir(parents=True, exist_ok=True)
    for old in LEAN_DIR.glob("*.lean"):
        old.unlink()
    imports = []
    for scope, name in scope_names(entries):
        group = [e for e in entries if e["id"].split(".")[0] == scope]
        (LEAN_DIR / f"{name}.lean").write_text(render_module(scope, group), encoding="utf-8")
        imports.append(f"import PhLaw.Const.{name}")
    header = "-- Generated by tools/constitution.py. Do not edit by hand.\n"
    (ROOT / "PhLaw" / "Const.lean").write_text(header + "\n".join(imports) + "\n", encoding="utf-8")


# Dictionary scan -------------------------------------------------------------


def scan() -> None:
    words_file = Path("/usr/share/dict/words")
    known = {w.strip().lower() for w in words_file.read_text(encoding="utf-8", errors="ignore").splitlines()}
    entries = json.loads(TEXT_JSON.read_text(encoding="utf-8"))["articles"]
    unknown: dict[str, list[str]] = {}
    for entry in entries:
        for raw in re.findall(r"[A-Za-z0-9'\u2019-]+", entry["text"]):
            word = raw.strip("'-").lower()
            if not word or word in known:
                continue
            if word.endswith("'s") and word[:-2] in known:
                continue
            if any(word.endswith(suf) and word[: -len(suf)] + add in known
                   for suf, add in (("s", ""), ("es", ""), ("ies", "y"), ("ed", ""), ("ed", "e"),
                                    ("ing", ""), ("ing", "e"), ("ers", ""), ("s", "s"))):
                continue
            parts = [p for p in word.split("-") if p]
            if parts and all(p in known for p in parts):
                continue
            unknown.setdefault(word, []).append(entry["id"])
    # Hyphen followed by a space, and two words that join into one dictionary word.
    for entry in entries:
        text = entry["text"]
        for m in re.finditer(r"\w- \w+", text):
            print(f"HYPHEN-SPACE\t{m.group(0)!r}\t{entry['id']}")
        words = re.findall(r"[A-Za-z]+", text)
        for left, right in zip(words, words[1:]):
            joined = (left + right).lower()
            if len(joined) > 5 and joined in known and (
                left.lower() not in known or right.lower() not in known
            ):
                print(f"SPLIT-WORD\t{left} {right}\t{entry['id']}")
    for word in sorted(unknown):
        ids = unknown[word]
        print(f"{word}\t{len(ids)}\t{ids[0]}")


def main() -> int:
    commands = {"fetch": fetch, "parse": parse, "lean": lean, "scan": scan}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        print(__doc__)
        return 2
    commands[sys.argv[1]]()
    return 0


if __name__ == "__main__":
    sys.exit(main())
