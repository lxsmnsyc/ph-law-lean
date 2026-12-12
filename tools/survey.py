"""Survey the laws that changed the text of an instrument.

Commands, run from the repo root with `uv run python tools/survey.py <id> <command>`.
`<id>` names data/<id>/instrument.json. Saved pages go to the instrument's
sources folder: data/<id>/sources/laws/ when that folder exists, otherwise
data/<id>/sources/.

  search            Query the Lawphil statute index for every kind of law whose title
                    names the instrument (its `title`, or the number of its base law).
                    Prints one JSON line per candidate.
  fetch ID URL      Download URL to <sources>/ID.html, record its SHA-256 in
                    <sources>/SHA256SUMS and print the hash.
  fetch-list FILE   Run `fetch` for every "ID URL" line of FILE. Skips IDs already saved
                    and reports failures without stopping.
  articles ID       Print the sentences of a saved page that name an article (or a
                    section, per the instrument's `unit`), to see which ones a law
                    amends, inserts or repeals.
  notes FILE        Print the "(As amended by ...)" notes of a consolidated edition,
                    one line per note, with the article it follows.
  verify            Check every saved page against SHA256SUMS and every law in
                    data/<id>/amendments.json against its saved page.

Fetched pages are untrusted data. This script parses them as text and never runs them.
"""

import hashlib
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USER_AGENT = "Mozilla/5.0"


class Instrument:
    """Paths and search terms of one instrument, read from data/<id>/instrument.json."""

    def __init__(self, inst: str):
        folder = ROOT / "data" / inst
        config_path = folder / "instrument.json"
        if not config_path.is_file():
            sys.exit(f"{inst}: no data/{inst}/instrument.json")
        self.config = json.loads(config_path.read_text(encoding="utf-8"))
        self.id = inst
        laws = folder / "sources" / "laws"
        self.sources = laws if laws.is_dir() else folder / "sources"
        self.sums = self.sources / "SHA256SUMS"
        self.amendments = folder / "amendments.json"
        self.unit = self.config["unit"]
        number = re.sub(r"^[a-z]+", "", self.config["base"]["law"])
        self.terms = [self.config["title"], number]


INST: Instrument  # set by main()

# Lawphil index API: module name, kind, number field, page base URL, folder prefix.
LAWPHIL_API = "https://lawphil.net/api/public/"
KINDS = [
    ("acts", "Act", "act_number", "https://lawphil.net/statutes/acts/", "act"),
    ("commonwealth", "CA", "ca_number", "https://lawphil.net/statutes/comacts/", "ca"),
    ("republic", "RA", "ra_number", "https://lawphil.net/statutes/repacts/", "ra"),
    ("presidential", "PD", "pd_number", "https://lawphil.net/statutes/presdecs/", "pd"),
    ("bataspambansa", "BP", "bp_number", "https://lawphil.net/statutes/bataspam/", "bp"),
    ("execord", "EO", "execord_number", "https://lawphil.net/executive/execord/", "eo"),
]


def get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def page_url(base: str, prefix: str, url: str) -> str:
    # The API gives "ra_10951_2017.html" for some kinds and "pd1975/pd_767_1975.html" for others.
    if url.startswith("http"):
        return url
    if "/" not in url:
        year = re.search(r"_(\d{4})\.html?$", url)
        if year:
            url = f"{prefix}{year.group(1)}/{url}"
    return base + url


def search() -> None:
    seen = set()
    for module, kind, number_key, base, prefix in KINDS:
        for term in INST.terms:
            page = 1
            while True:
                query = urllib.parse.urlencode({"rows": 100, "sort": "asc", "search": term, "page": page})
                data = json.loads(get(f"{LAWPHIL_API}{module}?{query}"))
                for row in data.get("data") or []:
                    title = row.get("description") or row.get("citation") or ""
                    label = row.get(number_key) or ""
                    number = re.sub(r"^.*?(?:No|Blg)\.?\s*", "", label).strip()
                    key = (kind, number)
                    if key in seen:
                        continue
                    seen.add(key)
                    print(json.dumps({
                        "kind": kind,
                        "number": number,
                        "date": (row.get("date") or "")[:10],
                        "title": html.unescape(re.sub(r"<[^>]+>", " ", title)).strip(),
                        "url": page_url(base, prefix, row.get("url") or ""),
                        "term": term,
                    }, ensure_ascii=False))
                if page >= (data.get("last_page") or 1):
                    break
                page += 1
                time.sleep(0.5)


def read_sums() -> dict[str, str]:
    sums = {}
    if INST.sums.exists():
        for line in INST.sums.read_text().splitlines():
            if line.strip():
                digest, name = line.split(None, 1)
                sums[name.strip()] = digest
    return sums


def write_sums(sums: dict[str, str]) -> None:
    INST.sums.write_text("".join(f"{sums[name]}  {name}\n" for name in sorted(sums)))


class FetchError(Exception):
    pass


def suffix(url: str) -> str:
    return ".pdf" if url.lower().endswith(".pdf") else ".html"


def fetch(law_id: str, url: str) -> None:
    try:
        body = get(url)
    except Exception as error:  # network and HTTP errors alike
        raise FetchError(f"{url}: {error}") from error
    if len(body) < 2000 or b"404 Not Found" in body[:500]:
        raise FetchError(f"{url}: page too short or missing ({len(body)} bytes)")
    INST.sources.mkdir(parents=True, exist_ok=True)
    name = law_id + suffix(url)
    (INST.sources / name).write_bytes(body)
    digest = hashlib.sha256(body).hexdigest()
    sums = read_sums()
    sums[name] = digest
    write_sums(sums)
    print(digest, name, len(body))


def fetch_list(path: Path) -> None:
    failures = 0
    for line in path.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        law_id, url = line.split()
        if (INST.sources / (law_id + suffix(url))).exists():
            continue
        try:
            fetch(law_id, url)
        except FetchError as error:
            failures += 1
            print(f"FAIL {law_id} {error}")
        time.sleep(0.5)
    sys.exit(1 if failures else 0)


def unit_word(unit: str) -> str:
    """`Article` -> `Art(?:icle)?`, `Section` -> `Sec(?:tion)?`."""
    return f"{unit[:3]}(?:{unit[3:]})?"


def article_sentence(unit: str) -> re.Pattern:
    return re.compile(
        rf"[^.;:]*\b(?:{unit_word(unit)}s?\.?\s+(?:\d|[A-Z][a-z]+[- ]?(?:Hundred|One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Twenty|Thirty|Forty|Fifty|Sixty|Seventy|Eighty|Ninety)))"
        r"[^.;:]*(?:amended|inserted|added|repealed|restored|read as follows|full force)[^.;:]*",
        re.IGNORECASE,
    )


def articles(law_id: str) -> None:
    text = " ".join(page_text(INST.sources / f"{law_id}.html").split())
    for match in article_sentence(INST.unit).finditer(text):
        print("-", match.group(0).strip()[:400])


class TextParser(HTMLParser):
    """Collects the visible text of a page, one block per line."""

    BLOCKS = {"p", "br", "div", "tr", "li", "h1", "h2", "h3", "h4", "td", "center", "blockquote"}

    def __init__(self):
        super().__init__()
        self.parts: list[str] = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1
        if tag in self.BLOCKS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def page_text(path: Path) -> str:
    raw = path.read_bytes()
    head = raw[:3000].lower()
    encoding = "cp1252" if b"windows-1252" in head or b"iso-8859-1" in head else "utf-8"
    parser = TextParser()
    parser.feed(raw.decode(encoding, "replace"))
    text = html.unescape("".join(parser.parts))
    return re.sub(r"[ \t\xa0]+", " ", text)


def note_pattern(unit: str) -> re.Pattern:
    return re.compile(
        rf"(?:\b{unit_word(unit)}\.?\s+(\d+(?:\s*-\s*[A-Z])?)\s*\.)"
        r"|([(\[](?:As|as)\s+(?:amended|added|inserted|repealed)[^)\]]*[)\]])"
    )


def notes(path: Path) -> None:
    text = " ".join(page_text(path).split())
    article = None
    for match in note_pattern(INST.unit).finditer(text):
        if match.group(1):
            article = match.group(1).replace(" ", "")
        else:
            print(f"{article}\t{match.group(2)}")


def verify() -> None:
    failures = []
    sums = read_sums()
    for name, digest in sums.items():
        path = INST.sources / name
        if not path.exists():
            failures.append(f"{name}: missing")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            failures.append(f"{name}: hash differs from SHA256SUMS")
    laws = json.loads(INST.amendments.read_text())["laws"] if INST.amendments.exists() else []
    for law in laws:
        if law["sha256"] is None:
            continue
        if sums.get(f"{law['id']}.html") != law["sha256"]:
            failures.append(f"{law['id']}: sha256 differs from the saved page")
    for line in failures:
        print(line)
    print(f"{len(sums)} pages, {len(laws)} laws, {len(failures)} failures")
    sys.exit(1 if failures else 0)


def main(argv: list[str]) -> None:
    global INST
    if not argv:
        sys.exit(__doc__)
    INST = Instrument(argv[0])
    argv = argv[1:]
    if argv[:1] == ["search"]:
        search()
    elif argv[:1] == ["fetch"] and len(argv) == 3:
        try:
            fetch(argv[1], argv[2])
        except FetchError as error:
            sys.exit(str(error))
    elif argv[:1] == ["fetch-list"] and len(argv) == 2:
        fetch_list(Path(argv[1]))
    elif argv[:1] == ["articles"] and len(argv) == 2:
        articles(argv[1])
    elif argv[:1] == ["notes"] and len(argv) == 2:
        notes(Path(argv[1]))
    elif argv[:1] == ["verify"]:
        verify()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
