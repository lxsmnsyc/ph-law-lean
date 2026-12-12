"""Compare the replayed NIRC text with an unofficial consolidated edition.

The edition is the BIR's "Tax Code" page, printed to PDF on 2022-06-20 (a copy
kept by FAOLEX). Its text layer is saved next to the PDF as
data/nirc/sources/consolidated/fao-phi210318.txt, made once with
`tools/pdftxt.swift` (macOS PDFKit only). The edition is untrusted data: it is
parsed as text and never executed.

The edition lists the Code as amended through RA 11534 (CREATE), so the replayed
text it is compared with is the version of that law's effective date
(`EDITION_DATE`), not today's. Sections that later laws changed are listed
under `after_edition`; they cannot be checked against this edition.

Each section whose words differ gets an entry in data/nirc/compare.json with
both texts, the hunks and a cause. Words are compared without case,
punctuation, footnote marks and the edition's page furniture. The PDF turns the
ligatures fi, fl, ff and ffi into other glyphs ("Snes" for "fines"); a word
that differs from ours only there counts as equal.

Cause of a section (the strongest first):

- `merge`: a hand decision in data/nirc/sources/consolidated/causes.json, for a
  section where nirc-merge decided what stays. The note says which text.
- `law`: computed. A differing run of ours is verbatim in the saved page of the
  amending laws (or the 1997 base page), with four words of context on each
  side, and it is a slip of the law: either its one word is in no place of the
  edition and looks like the edition's word, or the edition's reading, with up to
  three words of context on each side (one word for a one-letter slip), is printed elsewhere in the saved pages (runs of
  up to three words that look alike).
- `edition`: every other difference. Ours follows the saved law page and the
  edition misprints, restyles, adds or omits words.
- `extract` and `unknown` are never written; `tests/test_nirc_compare.py` fails on them.

Run: uv run python tools/compare_nirc.py            (write data/nirc/compare.json)
     uv run python tools/compare_nirc.py --check    (exit 1 if the file would change)
     uv run python tools/compare_nirc.py --show     (print each difference)
"""

import collections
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

NIRC = ROOT / "data/nirc"
FOLDER = NIRC / "sources/consolidated"
SOURCES = NIRC / "sources"
PDF = FOLDER / "fao-phi210318.pdf"
TEXT = FOLDER / "fao-phi210318.txt"
SUMS = FOLDER / "SHA256SUMS"
CAUSES_FILE = FOLDER / "causes.json"
OUT = NIRC / "compare.json"

EDITION = {
    "name": "BIR Tax Code page, printed to PDF on 2022-06-20 (FAOLEX copy)",
    "url": "https://faolex.fao.org/docs/pdf/phi210318.pdf",
    "page": "https://www.bir.gov.ph/tax-code",
    "last_law": "ra11534",
}
EDITION_DATE = "2022-06-20"

CAUSES = ("edition", "merge", "law", "extract", "unknown")

SECTION = re.compile(r"^(?:SEC\.|SECTION|Sec\.)\s*(\d+(?:-[A-Z]+)?)(?:\.|\s)\s*(.*)$")
# Lines that end a section without starting one: structure headings and the repealing clause.
BREAK = re.compile(r"^(?:TITLE|CHAPTER|SUBCHAPTER)\s+[IVXLC]+(?:\s*\[\w+\])?$")
FURNITURE = re.compile(
    r"^(?:https://www\.bir\.gov\.ph/\S+|Page \d+ of \d+|Tax Code - Bureau of Internal Revenue|\d\d/\d\d/\d\d, \d\d:\d\d|\f)$"
)
BACK = re.compile(r"\s*BACK TO NIRC OUTLINE\s*", re.I)
LIGATURE = re.compile(r"ffi|ffl|ff|fi|fl")


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sums() -> dict[str, str]:
    out = {}
    for line in SUMS.read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            out[name.strip()] = digest
    return out


# ---------------------------------------------------------------- the edition


def edition_sections(text: str) -> dict[str, str]:
    """Section id -> the edition's text of the section, heading first."""
    out: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        line = BACK.sub(" ", line).strip()
        if not line or FURNITURE.match(line):
            continue
        # RA 11534 Sec. 17 follows Sec. 311; the footnotes come after it.
        if line.startswith("SECTION 17.") and "311" in out:
            break
        match = SECTION.match(line)
        if match:
            current = match.group(1)
            if current in out:
                raise ValueError(f"edition: Sec. {current} twice")
            out[current] = [match.group(2)]
        elif BREAK.match(line):
            current = None
        elif current is not None:
            out[current].append(line)
    return {key: " ".join(lines) for key, lines in out.items()}


def words(text: str) -> list[str]:
    """Lower-case words: footnote marks, punctuation and spacing dropped."""
    text = unicodedata.normalize("NFKC", text).replace("\u20b1", "P")
    text = re.sub(r"\[\d+\]", " ", text)
    text = re.sub(r"\b(?:Php|P)\s*(?=\d)", "p", text)
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    return re.findall(r"[a-z0-9]+", text.lower().replace("'", ""))


def compatible(ours: str, theirs: str) -> bool:
    """True when `theirs` is `ours` with each ligature turned into one or two other glyphs."""
    if ours == theirs:
        return True
    if not LIGATURE.search(ours):
        return False
    pattern, last = "", 0
    for m in LIGATURE.finditer(ours):
        pattern += re.escape(ours[last : m.start()]) + ".{0,2}"
        last = m.end()
    pattern += re.escape(ours[last:])
    return re.fullmatch(pattern, theirs, re.I) is not None


def hunks(ours: list[str], theirs: list[str]) -> list[dict]:
    """The word-level differences, ligature garbling ignored."""
    matcher = difflib.SequenceMatcher(None, ours, theirs, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace" and compatible("".join(ours[i1:i2]), "".join(theirs[j1:j2])):
            continue
        out.append(
            {
                "before": " ".join(ours[max(0, i1 - 4) : i1]),
                "ours": " ".join(ours[i1:i2]),
                "edition": " ".join(theirs[j1:j2]),
                "after": " ".join(ours[i2 : i2 + 4]),
            }
        )
    return out


# ---------------------------------------------------------------- our side


def version_at(date: str) -> dict:
    versions = replay.replay("nirc")
    return [v for v in versions if v["date"] <= date][-1]


def law_history(section: str, upto: str) -> tuple[list[str], list[str]]:
    """The laws that change `section` up to and after `upto` (a date)."""
    before, after = [], []
    for law in replay.law_order(replay.amendments("nirc")):
        if any(c["article"] == section for c in law["changes"]):
            (before if law["effective"] <= upto else after).append(law["id"])
    return before, after


def merged_laws() -> dict[str, list[str]]:
    """Section -> laws up to the edition's date whose printed edit nirc-merge filled by a decision."""
    path = NIRC / "printed/merge.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    effective = {law["id"]: law["effective"] for law in replay.amendments("nirc")}
    out: dict[str, list[str]] = {}
    for decision in data["decisions"]:
        if effective[decision["law"]] <= EDITION_DATE:
            out.setdefault(decision["section"], []).append(decision["law"])
    return out


_pages: dict[str, str] = {}
SECOND_COPY = {"ra9334": ["elibrary-ra9334"], "ra11256": ["elib-ra11256"], "ra11534": ["og-ra11534"]}


def page_words(stem: str) -> str:
    """The saved page `stem` as the words() of its text, joined by spaces."""
    if stem not in _pages:
        raw = (SOURCES / f"{stem}.html").read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("cp1252", "replace")
        text = re.sub(r"<(script|style).*?</\1>", " ", text, flags=re.S | re.I)
        _pages[stem] = " ".join(words(html.unescape(re.sub(r"<[^>]+>", " ", text))))
    return _pages[stem]


def pages_for(section: str, laws: list[str]) -> list[str]:
    """Saved pages that print the section: the 1997 base and the laws that change it."""
    stems = ["ra8424"]
    for law in laws:
        stems += [law] + SECOND_COPY.get(law, [])
    return [s for s in stems if (SOURCES / f"{s}.html").is_file()]


def verbatim(run: str, stems: list[str]) -> list[str]:
    """The pages among `stems` that hold the word run."""
    return [s for s in stems if f" {run} " in f" {page_words(s)} "]


def slip(hunk: dict, stems: list[str], everything: str, vocab) -> list[str]:
    """The pages that print our run, when the hunk is a slip of the law; else []."""
    ours, theirs, before, after = hunk["ours"], hunk["edition"], hunk["before"], hunk["after"]
    long = max(len(ours.split()), len(theirs.split())) >= 6

    def around(run: str) -> str:
        return run if long else " ".join(w for w in (before, run, after) if w)

    if not ours and not theirs:
        return []
    found = verbatim(around(ours) if ours else " ".join(w for w in (before, after) if w), stems)
    if not found or not theirs:
        return []
    small = len(ours.split()) <= 3 and len(theirs.split()) <= 3
    near = " ".join(w for w in (" ".join(before.split()[-3:]), theirs, " ".join(after.split()[:3])) if w)
    if small and not ours and f" {near} " in everything:
        return found
    if typo_like(ours, theirs) and (attested(before.split()[-1:], ours, theirs, [], everything) or attested([], ours, theirs, after.split()[:1], everything)):
        return found
    if typo_like(ours, theirs) and ours not in vocab and vocab[theirs] >= 1:
        return found
    return []


def attested(left: list[str], ours: str, theirs: str, right: list[str], everything: str) -> bool:
    """The edition's reading with one word of context is printed in the saved pages and ours is printed nowhere else."""
    mine = " " + " ".join(left + [ours] + right) + " "
    other = " " + " ".join(left + [theirs] + right) + " "
    return other in everything and everything.count(mine) <= 1


def typo_like(ours: str, theirs: str) -> bool:
    """One word each, three or more letters, one letter apart or two letters swapped; not a plural."""
    if len(ours.split()) != 1 or len(theirs.split()) != 1 or min(len(ours), len(theirs)) < 3:
        return False
    if ours + "s" == theirs or theirs + "s" == ours:
        return False
    if sorted(ours) == sorted(theirs):
        return True
    if abs(len(ours) - len(theirs)) > 1:
        return False
    # edit distance of one
    short, long = sorted((ours, theirs), key=len)
    for i in range(len(long)):
        if long[:i] + long[i + 1 :] == short:
            return True
        if len(short) == len(long) and long[:i] + long[i + 1 :] == short[:i] + short[i + 1 :]:
            return True
    return False


def decide(hunks_: list[dict], stems: list[str], everything: str, vocab) -> tuple[str, str]:
    """(cause, note) of a section from its hunks: `law` when one hunk is a slip of the law."""
    slips = [(h, slip(h, stems, everything, vocab)) for h in hunks_]
    slips = [(h, pages) for h, pages in slips if pages]
    if slips:
        h, pages = slips[0]
        ours = h["ours"] or "(nothing)"
        note = f"The law prints \"{ours[:60]}\" ({', '.join(pages[:2])}); the edition reads \"{h['edition'][:60]}\"."
        if len(slips) > 1:
            note += f" {len(slips)} such runs."
        return "law", note
    h = next((h for h in hunks_ if h["ours"] or h["edition"]), hunks_[0])
    ours, theirs = h["ours"][:60] or "(nothing)", h["edition"][:60] or "(nothing)"
    return "edition", f"The saved law pages print \"{ours}\" where the edition reads \"{theirs}\" ({len(hunks_)} runs differ)."


def presence_note(section: str, a, b) -> str:
    if section in ("312", "313"):
        old = "291 (Repealing Provisions)" if section == "312" else "292 (Separability Clause)"
        return f"The edition has no Sec. {section}; ours is the old Sec. {old} re-sectioned by RA 11534 (default decision, gate item)."
    if a is None:
        return f"The edition prints Sec. {section}; ours has it repealed."
    return f"The edition has no Sec. {section}; ours prints it."


def dumps(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def build() -> dict:
    checks = sums()
    for path in (PDF, TEXT):
        if checks.get(path.name) != sha256(path):
            raise ValueError(f"{path.name}: not listed in SHA256SUMS or hash differs")
    causes = json.loads(CAUSES_FILE.read_text(encoding="utf-8"))
    edition_text = TEXT.read_text(encoding="utf-8")
    theirs = edition_sections(edition_text)
    vocab = collections.Counter(words(BACK.sub(" ", edition_text)))
    everything = " " + " ".join(page_words(path.stem) for path in sorted(SOURCES.glob("*.html"))) + " "
    version = version_at(EDITION_DATE)
    ours = {a["id"]: a for a in version["articles"] if a["text"] is not None}
    merged = merged_laws()

    differences = []
    for section in sorted(set(ours) | set(theirs), key=id_key):
        a = ours.get(section)
        b = theirs.get(section)
        before, after = law_history(section, EDITION_DATE)
        entry = {"section": section, "laws_before_edition": before}
        if a is None and b is not None and words(b)[:1] == ["repealed"] and len(words(b)) <= 2:
            continue  # both say the section is repealed
        if a is None or b is None:
            entry["hunks"] = [{"ours": "(absent)" if a is None else "(present)", "edition": "(absent)" if b is None else "(present)"}]
        else:
            ours_words = words(a["heading"] + " " + a["text"])
            diff = hunks(ours_words, words(b))
            if not diff:
                continue
            entry["hunks"] = diff
        if section in merged:
            entry["merge_decisions_in"] = sorted(merged[section])
        stems = pages_for(section, before)
        if section in causes:
            decision = causes[section]
            if decision["cause"] != "merge" or section not in merged:
                raise ValueError(f"causes.json: {section} must be a merge decision of a merged section")
            entry["cause"], entry["note"] = "merge", decision["note"]
        elif a is None or b is None:
            entry["cause"], entry["note"] = "edition", presence_note(section, a, b)
        else:
            entry["cause"], entry["note"] = decide(entry["hunks"], stems, everything, vocab)
        entry["ours"] = None if a is None else {"heading": a["heading"], "text": a["text"]}
        entry["edition"] = None if b is None else b
        differences.append(entry)

    stale = sorted(set(causes) - {d["section"] for d in differences}, key=id_key)
    if stale:
        raise ValueError(f"causes.json decides sections that do not differ: {stale}")

    later = []
    for article in version["articles"]:
        _, after = law_history(article["id"], EDITION_DATE)
        if after:
            later.append({"section": article["id"], "laws_after_edition": after})
    for law in replay.law_order(replay.amendments("nirc")):
        for change in law["changes"]:
            if law["effective"] > EDITION_DATE and change["action"] == "insert":
                later.append({"section": change["article"], "laws_after_edition": [law["id"]]})

    summary = {cause: sum(1 for d in differences if d["cause"] == cause) for cause in CAUSES}
    return {
        "edition": {
            **EDITION,
            "file": str(TEXT.relative_to(ROOT)),
            "pdf": str(PDF.relative_to(ROOT)),
            "sha256": sha256(TEXT),
            "pdf_sha256": sha256(PDF),
        },
        "compared_with": version["date"],
        "sections": {"ours": len(ours), "edition": len(theirs)},
        "summary": summary,
        "after_edition": sorted(later, key=lambda x: id_key(x["section"])),
        "differences": differences,
    }


def id_key(art_id: str) -> tuple:
    m = re.fullmatch(r"(\d+)(?:-([A-Z]+))?", art_id)
    return (int(m.group(1)), m.group(2) or "")


def main(argv: list[str]) -> int:
    data = build()
    text = dumps(data)
    if "--show" in argv:
        for d in data["differences"]:
            print(f"Sec. {d['section']} [{d['cause']}] laws {d['laws_before_edition']}")
            for h in d["hunks"][:6]:
                print(f"   ours: {h['ours'][:100]!r}\n   edit: {h['edition'][:100]!r}")
        print(data["summary"], len(data["differences"]))
        return 0
    if "--check" in argv:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != text:
            print("out of date: data/nirc/compare.json")
            return 1
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(data['differences'])} differences {data['summary']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
