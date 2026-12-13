"""Node `civil-edits`: the Civil Code edits, the replayed history and the comparison
with a second copy of the Code.

The comparison copy is The Corpus Juris page of RA 386, saved as
data/civil/sources/corpusjuris-ra386.html. It is not a consolidated edition: it
prints the Code as enacted, except Art. 1146, which it prints as amended by
PD 1755. No consolidated edition could be fetched (see the node outcome). Every
difference between that copy and our latest version is listed in DIFFERENCES
with its cause, and the test fails on any difference not listed there.

Words are compared without case and punctuation, as tools/compare_nirc.py does.
"""

import difflib
import json
import re
import sys
import unicodedata

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import replay  # noqa: E402
import survey  # noqa: E402

CIVIL = DATA / "civil"
SOURCES = CIVIL / "sources"
EDITION = SOURCES / "corpusjuris-ra386.html"
EDITION_URL = "https://thecorpusjuris.com/legislative/republic-acts/ra-no-386.php"
LATEST = "2018-08-17"

# Article -> cause, for every article whose words differ from the comparison copy,
# other than the articles our replay repealed (cause `repealed`, checked below).
#   amendment:  the copy lacks an amending law that our text carries.
#   law:        our text follows the amending law as printed; the copy keeps the 1950 word.
#   correction: our text carries a fix from data/civil/corrections.json; the copy repeats the slip.
#   edition:    the copy misprints, restyles or drops words; our text reads right.
#   unclear:    either reading makes sense; our text matches the Lawphil page; a lead for civil-refs.
# Lawphil slips that this copy settles (Arts. 21, 32, 1433) are fixed in data/civil/corrections.json
# with `"source": "corpusjuris-ra386"`, so they no longer differ.
DIFFERENCES = {
    "2": "amendment",  # EO 200: "either ... or in a newspaper of general circulation in the Philippines"
    "16": "edition",  # "situated", copy "stipulated"
    "27": "edition",  # "against the latter", copy "he latter"
    "32": "edition",  # "may be proved", copy "mat"; the Lawphil "to be a free" is corrected from the copy
    "41": "edition",  # "foetus", copy "fetus"
    "394": "edition",  # "coheirs", copy "co-heirs"
    "416": "edition",  # "personalty", copy "personal property"
    "438": "edition",  # "science or the arts", copy "of"
    "493": "edition",  # "allotted", copy "alloted"
    "534": "unclear",  # "from the date of death", copy "of the death"
    "551": "edition",  # "inure", copy "insure"
    "574": "unclear",  # "return the same quantity", copy "return at the same quantity"
    "599": "edition",  # "has not been able", copy drops "not"
    "611": "edition",  # "until the death", copy drops "the"
    "627": "edition",  # "servient estate", copy "state"
    "664": "edition",  # "doing so", copy drops "so"
    "712": "edition",  # "testate and intestate", copy "estate"
    "717": "unclear",  # "some article or fraud", copy "article of fraud" (both may misprint "artifice")
    "739": "edition",  # "descendants", copy "descedants"
    "750": "edition",  # "The donation", copy "donations"
    "784": "edition",  # "to the discretion", copy "of"
    "790": "edition",  # copy drops "the will was drawn solely by the testator and that"
    "820": "edition",  # "blind", copy "bind"
    "831": "edition",  # "later wills", copy "latter"
    "844": "edition",  # "use of other proof", copy "of the other"
    "867": "edition",  # "the whole or part", copy drops "or"
    "877": "edition",  # "happen", copy "happens"
    "948": "edition",  # "devise", copy "device"
    "1008": "unclear",  # "for brothers and sisters", copy "for the brothers"
    "1146": "law",  # PD 1755 prints "(1) Upon injury"; the copy keeps the 1950 "Upon an injury"
    "1358": "edition",  # "are governed", copy "a governed"
    "1387": "edition",  # copy drops "rendered in any instance or some writ of attachment has been"
    "1403": "edition",  # "agreement for the leasing", copy "of"
    "1416": "edition",  # "designed", copy "designated"
    "1426": "edition",  # "the fact that he", copy "the fact the he"
    "1460": "edition",  # "all others", copy "other"
    "1464": "edition",  # copy drops a line
    "1479": "edition",  # "promisor", copy "promissor"
    "1486": "edition",  # "the two preceding articles", copy drops "the"
    "1490": "edition",  # "separation of property", copy "or"
    "1491": "edition",  # "intrusted", copy "entrusted"
    "1502": "edition",  # "on delivery", copy "of delivery"
    "1508": "edition",  # "indorsee", copy "endorsee"
    "1509": "edition",  # "indorsement", copy "endorsement"
    "1511": "edition",  # "indorsement", copy "endorsement"
    "1512": "edition",  # "thereof", copy "therefor"
    "1514": "edition",  # "from the transferor", copy "transfer"
    "1515": "edition",  # "indorse", copy "endorse"
    "1516": "edition",  # "indorsement", copy "endorsement"
    "1517": "edition",  # "indorser", copy "endorser"
    "1523": "edition",  # "cases", copy "case"
    "1532": "edition",  # "shall not be obliged", copy drops "be"
    "1546": "edition",  # "purchases", copy "purchase"
    "1583": "edition",  # "instalments", copy "installments"; copy drops "or"
    "1599": "edition",  # "secure the payment", copy drops "the"
    "1613": "edition",  # "repurchase", copy "purchase"
    "1625": "edition",  # "third persons", copy "person"
    "1636": "edition",  # "indorsement", copy "endorsement"
    "1652": "edition",  # "extra-judicial", copy "extrajudicial"
    "1679": "correction",  # "provisions of article 1251"; the copy has the Lawphil slip "or"
    "1695": "edition",  # "helpers", copy "helper"
    "1712": "edition",  # "intentional or malicious", copy drops "or"
    "1734": "edition",  # "act or omission", copy "of"
    "1768": "edition",  # "juridical", copy "judicial"
    "1779": "edition",  # "belonged", copy "belongs"
    "1783": "unclear",  # "or a specific undertaking", copy drops "a"
    "1822": "edition",  # "his co-partners", copy drops "his"
    "1834": "edition",  # "carrying on business", copy drops "on"
    "1854": "edition",  # "any partnership property", copy "and"
    "1859": "edition",  # "articles 1847 and 1858", copy "1848"
    "1863": "edition",  # "settling", copy "setting"
    "1935": "edition",  # "acquires the use", copy "used"
    "1942": "edition",  # "exempting", copy "exemption"
    "1998": "unclear",  # "made by travellers", copy "by the travellers"
    "2079": "edition",  # "extension", copy "extention"
    "2084": "edition",  # "debtor or of the surety", copy drops "or"
    "2089": "edition",  # "excepted", copy "expected"
    "2174": "edition",  # "majority", copy "nationality"
    "2184": "edition",  # "guilty of reckless driving", copy "or"
    "2213": "edition",  # "reasonable certainty", copy "reasonably"
    "2238": "edition",  # "conjugal partnership or absolute community", copy "of"
    "2266": "edition",  # "compromises", copy "compromise"
}

# Heading lines in the copy: everything from one of these on belongs to the next group.
HEAD = re.compile(
    r"^(BOOK|Book|TITLE|Title|CHAPTER|Chapter|SECTION|Section|SUBSECTION|Subsection|PRELIMINARY|Preliminary"
    r"|Provisions Common|Transitional Provisions|Repealing Clause)\b"
)
# A source note ending a paragraph: (1a), (n), (As amended by ...).
NOTE = re.compile(r"\s*\((?:As amended[^)]*|[^()]{0,40})\)\s*$")
# The Lawphil watermark inside a statute page.
WATERMARK = re.compile(r"1\S{0,4}phi1")


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def flat(text):
    return " ".join(text.split())


def law_page(law_id):
    return flat(WATERMARK.sub("", survey.page_text(SOURCES / f"{law_id}.html")))


def edition_articles():
    """Article id -> text of the comparison copy, notes and headings cut."""
    text = survey.page_text(EDITION).replace("\r", "")
    text = text[text.index("Article 1. This Act") : text.index("Approved: June 18, 1949.")]
    out = {}
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        match = re.match(r"Article (\d+)\.\s*(.*)$", line)
        if match:
            out[match.group(1)] = [match.group(2)]
        else:
            out[list(out)[-1]].append(line)
    for art_id, lines in out.items():
        for i, line in enumerate(lines):
            if i and HEAD.match(line):
                lines = lines[:i]
                break
        prefix = f"Art. {art_id}. "  # the copy repeats the number in a few articles
        if lines[0].startswith(prefix):
            lines[0] = lines[0][len(prefix) :]
        out[art_id] = " ".join(NOTE.sub("", line) for line in lines)
    return out


def compare():
    """Article id -> (cause, hunks) for every article that differs from the copy."""
    copy = edition_articles()
    latest = load_json(CIVIL / "versions" / f"{LATEST}.json")["articles"]
    out = {}
    for art in latest:
        ours = art["text"]
        if ours is None:
            out[art["id"]] = ("repealed", [])
            continue
        a, b = words(ours), words(copy[art["id"]])
        if a == b:
            continue
        matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
        hunks = [
            (" ".join(a[i1:i2]), " ".join(b[j1:j2])) for op, i1, i2, j1, j2 in matcher.get_opcodes() if op != "equal"
        ]
        out[art["id"]] = (DIFFERENCES.get(art["id"], "unlisted"), hunks)
    return out


@pytest.fixture(scope="module")
def laws():
    return replay.amendments("civil")


@pytest.fixture(scope="module")
def versions():
    return replay.replay("civil")


def test_one_edit_file_per_law(laws):
    files = sorted(p.stem for p in (CIVIL / "edits").rglob("*.json"))
    assert files == sorted(law["id"] for law in laws)


def test_edits_follow_the_contract(laws):
    for law in laws:
        data = load_json(replay.edit_file("civil", law["id"]))
        assert set(data) == {"law", "edits"}
        assert data["law"] == law["id"]
        for edit in data["edits"]:
            assert edit["op"] in ("replace", "repeal")
            keys = {"op", "article", "note"} | ({"text"} if edit["op"] == "replace" else set())
            assert {"op", "article"} <= set(edit) <= keys, edit
            assert "partial" not in edit and "heading" not in edit
            if edit["op"] == "replace":
                assert unicodedata.is_normalized("NFC", edit["text"])
                assert "\r" not in edit["text"] and "\t" not in edit["text"]
                assert "phi1" not in edit["text"]


def test_one_version_per_date(laws, versions):
    dates = [v["date"] for v in versions]
    assert dates == ["1950-08-30"] + sorted({law["effective"] for law in laws})
    assert dates[-1] == LATEST


def test_ra6268_takes_effect_before_approval(laws):
    law = next(law for law in laws if law["id"] == "ra6268")
    assert law["effective"] == "1969-06-18" < law["approved"] == "1971-06-19"


def test_replaced_text_is_printed_in_the_law(versions):
    """Each paragraph of a replaced article is in the amending law's page, or kept from the 1950 text.

    EO 200 prints no text for Art. 2; test_eo200_decision checks it.
    """
    base = {a["id"]: a["text"] for a in versions[0]["articles"]}
    for law_id in ("ra6268", "ra6514", "pd1755"):
        page = law_page(law_id)
        for edit in load_json(CIVIL / "edits" / f"{law_id}.json")["edits"]:
            for para in edit["text"].split("\n"):
                assert para in page or para in base[edit["article"]].split("\n"), (law_id, para[:60])


def test_ra6268_keeps_the_first_paragraph(versions):
    base = {a["id"]: a["text"] for a in versions[0]["articles"]}
    new = load_json(CIVIL / "edits" / "ra6268.json")["edits"][0]["text"].split("\n")
    assert new[0] == base["78"].split("\n")[0]
    assert new[1].startswith("However, thirty years after the approval of this Code")


def test_pd1755_text():
    edit = load_json(CIVIL / "edits" / "pd1755.json")["edits"][0]
    assert edit["text"].split("\n") == [
        "The following actions must be instituted within four years:",
        "(1) Upon injury to the rights of the plaintiff;",
        "(2) Upon a quasi-delict;",
        "However, when the action arises from or out of any act, activity, or conduct of any public officer"
        " involving the exercise of powers or authority arising from Martial Law including the arrest, detention"
        " and/or trial of the plaintiff, the same must be brought within one (1) year.",
    ]


def test_eo200_decision(versions):
    """Art. 2: Sec. 1 of EO 200 word for word, then the 1950 second sentence, kept."""
    edit = load_json(CIVIL / "edits" / "eo200.json")["edits"][0]
    first, second = edit["text"].split(". ", 1)
    assert first + "." in law_page("eo200").split("Sec. 1. ", 1)[1]
    assert second == "This Code shall take effect one year after such publication."
    assert "accordingly" in edit["note"] and "kept" in edit["note"]


def test_edition_is_saved():
    sums = (SOURCES / "SHA256SUMS").read_text()
    assert "  corpusjuris-ra386.html\n" in sums
    assert EDITION_URL.split("//")[1].split("/")[0] in EDITION.read_text(encoding="utf-8", errors="replace")


def test_every_difference_from_the_edition_has_a_cause():
    found = compare()
    unlisted = {k: v for k, v in found.items() if v[0] == "unlisted"}
    assert not unlisted, unlisted
    repealed = sorted((k for k, v in found.items() if v[0] == "repealed"), key=int)
    assert len(repealed) == 302
    listed = {k for k, v in found.items() if v[0] != "repealed"}
    assert listed == set(DIFFERENCES), set(DIFFERENCES) ^ listed


def test_difference_counts():
    causes = [v[0] for v in compare().values()]
    counts = {c: causes.count(c) for c in set(causes)}
    assert counts == {
        "repealed": 302,
        "amendment": 1,
        "law": 1,
        "correction": 1,
        "edition": 73,
        "unclear": 6,
    }


def test_corrections_from_the_copy_match_it():
    """A correction whose source is the comparison copy puts the copy's words in our text."""
    copy = edition_articles()
    for fix in load_json(CIVIL / "corrections.json")["corrections"]:
        if fix.get("source") == "corpusjuris-ra386":
            assert " ".join(words(fix["to"])) in " ".join(words(copy[fix["article"]])), fix["article"]
