"""Node `spl-text`: the six special penal laws as instruments with history.

`ra9165`, `ra10175`, `bp22`, `ra3019`, `pd1612` and `ra9262` each have a base text as enacted
(data/<id>/versions/<base>.json), the edits of every law in data/<id>/amendments.json, the
replayed versions and generated Lean. Parser: tools/parse_spl.py.
"""

import json
import re
import subprocess
import sys
import unicodedata

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import parse_spl  # noqa: E402
import replay  # noqa: E402

IDS = ["ra9165", "ra10175", "bp22", "ra3019", "pd1612", "ra9262"]
BASE = {
    "ra9165": ("2002-07-04", 102),
    "ra10175": ("2012-10-03", 31),
    "bp22": ("1979-04-24", 7),
    "ra3019": ("1960-08-17", 16),
    "pd1612": ("1979-03-02", 8),
    "ra9262": ("2004-03-27", 50),
}
# The dates of every version (the base first) and the law that makes each one.
VERSIONS = {
    "ra9165": [("2002-07-04", "ra9165"), ("2014-08-07", "ra10640")],
    "ra10175": [("2012-10-03", "ra10175"), ("2022-08-23", "ra11930")],
    "bp22": [("1979-04-24", "bp22")],
    "ra3019": [
        ("1960-08-17", "ra3019"), ("1961-06-17", "ra3047"), ("1976-01-01", "pd677"),
        ("1978-01-24", "pd1288"), ("1982-03-16", "bp195"), ("2016-08-16", "ra10910"),
    ],
    "pd1612": [("1979-03-02", "pd1612")],
    "ra9262": [("2004-03-27", "ra9262")],
}
# Sentences the printed laws carry, by section.
KNOWN = {
    "ra9165": [
        ("1", "Comprehensive Dangerous Drugs Act of 2002"),
        ("2", "safeguard the integrity of its territory and the well-being of its citizenry"),
        ("3", "(kk) Use. - Any act of injecting, intravenously or intramuscularly"),
        ("5", "The penalty of life imprisonment to death and a fine ranging from Five hundred thousand pesos"),
        ("11", "or less than three hundred (300) grams of marijuana."),
        ("15", "A person apprehended or arrested, who is found to be positive for use of any dangerous drug"),
        ("102", "This Act shall take effect fifteen (15) days upon its publication"),
    ],
    "ra10175": [
        ("1", "Cybercrime Prevention Act of 2012"),
        ("4", "(1) Illegal Access. – The access to the whole or any part of a computer system without right."),
        ("4", "(1) Cybersex. — The willful engagement, maintenance, control, or operation"),
        ("8", "Any person found guilty of any of the punishable acts enumerated in Sections 4(a) and 4(b)"),
        ("21", "The Regional Trial Court shall have jurisdiction over any violation of the provisions of this Act."),
        ("31", "This Act shall take effect fifteen (15) days after the completion of its publication"),
    ],
    "bp22": [
        ("1", "Any person who makes or draws and issues any check to apply on account or for value"),
        ("2", "shall be prima facie evidence of knowledge of such insufficiency of funds or credit"),
        ("4", 'The word "credit" as used herein shall be construed to mean an arrangement or understanding with the bank'),
        ("7", "This Act shall take effect fifteen days after publication in the Official Gazette."),
    ],
    "ra3019": [
        ("1", "a public office is a public trust"),
        ("3", "(e) Causing any undue injury to any party, including the Government"),
        ("7", "may file their first statements in the following months of January."),
        ("9", "imprisonment for not less than one year nor more than ten years"),
        ("10", "within the original jurisdiction of the proper Court of First Instance"),
        ("11", "All offenses punishable under this Act shall prescribe in ten years."),
        ("16", "This Act shall take effect on its approval"),
    ],
    "pd1612": [
        ("1", "This decree shall be known as the Anti-Fencing Law."),
        ("3", "Any person guilty of fencing shall be punished as hereunder indicated:"),
        ("5", "Mere possession of any good, article, item, object, or anything of value"),
        ("8", "This Decree shall take effect upon approval."),
    ],
    "ra9262": [
        ("1", "Anti-Violence Against Women and Their Children Act of 2004"),
        ("3", "(a) \"Violence against women and their children\" refers to any act or a series of acts"),
        ("5", "(a) Causing physical harm to the woman or her child;"),
        ("6", "The crime of violence against women and their children, under Section 5 hereof shall be punished"),
        ("50", "This Act shall take effect fifteen (15) days from the date of its complete publication"),
    ],
}
# Headings that show the page's own shape: Sec. 26 of RA 9165 and Sec. 6 of RA 10175 print none.
NO_HEADING = {"ra9165": ["26"], "ra10175": ["6"]}


def words(text):
    text = unicodedata.normalize("NFC", text).replace("\xad", "")
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def page_text(inst, stem):
    lines = parse_spl.page_lines(DATA / inst / "sources" / f"{stem}.html")
    return words(" ".join(parse_spl.plain(line) for line in lines))


def base(inst):
    return load_json(DATA / inst / "versions" / f"{BASE[inst][0]}.json")


def sections(inst):
    return {a["id"]: a for a in base(inst)["articles"]}


def edits(inst, law):
    return load_json(replay.edit_file(inst, law))


# ---- base text -------------------------------------------------------------------------------


@pytest.mark.parametrize("inst", IDS)
def test_base_has_every_section_in_order(inst):
    date, count = BASE[inst]
    articles = base(inst)["articles"]
    assert base(inst)["date"] == date
    assert [a["id"] for a in articles] == [str(n) for n in range(1, count + 1)]
    config = load_json(DATA / inst / "instrument.json")
    assert config["unit"] == "Section" and config["base"]["effective"] == date
    assert config["base"]["law"] == inst and config["base"]["source"] == f"sources/sc-elibrary-{inst}.html"


@pytest.mark.parametrize("inst", IDS)
def test_headings_and_text(inst):
    for art in base(inst)["articles"]:
        assert art["text"] and art["text"] == art["text"].strip()
        assert unicodedata.is_normalized("NFC", art["text"])
        assert "\n\n" not in art["text"] and "\x01" not in art["text"] and "\x02" not in art["text"]
        assert not re.search(r"&\w+;?", art["text"].replace("&c", ""))  # no unconverted entity
        if art["id"] in NO_HEADING.get(inst, []):
            assert art["heading"] == ""
        else:
            assert re.fullmatch(r"[A-Z0-9(][^\n]*\.", art["heading"]), (inst, art["id"], art["heading"])


def test_headings_as_printed():
    heads = {inst: {a["id"]: a["heading"] for a in base(inst)["articles"]} for inst in IDS}
    assert heads["bp22"] == {
        "1": "Checks without sufficient funds.", "2": "Evidence of knowledge of insufficient funds.",
        "3": "Duty of drawee; rules of evidence.", "4": "Credit construed.",
        "5": "Liability under the Revised Penal Code.", "6": "Separability clause.", "7": "Effectivity.",
    }
    assert heads["ra3019"]["3"] == "Corrupt practices of public officers."
    assert heads["ra3019"]["7"] == "Statement of assets and liabilities."
    assert heads["ra9165"]["21"].startswith("Custody and Disposition of Confiscated, Seized")
    assert heads["ra10175"]["4"] == "Cybercrime Offenses."
    assert heads["pd1612"]["1"] == "Title."
    assert heads["ra9262"]["24"] == "Prescriptive Period."  # E-Library prints "Prescription Period."


@pytest.mark.parametrize("inst", IDS)
def test_known_sentences(inst):
    for number, sentence in KNOWN[inst]:
        assert sentence in sections(inst)[number]["text"], (inst, number, sentence)


@pytest.mark.parametrize("inst", IDS)
def test_base_is_what_the_parser_writes(inst):
    parsed, _, parsed_edits = parse_spl.build(inst)
    assert parsed == base(inst)["articles"]
    for law, data in parsed_edits.items():
        assert load_json(replay.edit_file(inst, law)) == data


@pytest.mark.parametrize("inst", IDS)
def test_every_base_section_is_printed_on_the_page(inst):
    page = page_text(inst, f"sc-elibrary-{inst}")
    fixes = [c for c in parse_spl.corrections(inst)]
    for art in base(inst)["articles"]:
        for line in art["text"].split("\n"):
            # A corrected word is printed in its old form on the page.
            for fix in reversed(fixes):
                if fix["article"] == art["id"] and fix.get("field", "text") == "text":
                    line = line.replace(fix["to"], fix["from"])
            line = re.sub(r"^\(\w{1,3}\)\s*", "", line)  # a label the page leaves to its list
            assert words(line) in page, (inst, art["id"], line[:80])


def test_headings_follow_the_page_label_rule():
    # The parser gives an unlabelled list item the label its list type implies: (a), (A) or (1).
    s = sections("ra9262")["3"]["text"].split("\n")
    assert s[1].startswith('(a) "Violence against women')
    assert s[2].startswith('(A) "Physical Violence"') and s[3].startswith('(B) "Sexual violence"')
    assert s[4].startswith("(a) rape, sexual harassment")
    assert sections("ra3019")["3"]["text"].split("\n")[1].startswith("(a) Persuading")
    # E-Library puts the support relief of RA 9262 Sec. 8 inside the custody item; Lawphil prints (a) to (k).
    relief = [l[:3] for l in sections("ra9262")["8"]["text"].split("\n") if re.match(r"\([a-z]\) ", l)]
    assert relief == [f"({c})" for c in "abcdefghijk"]
    assert sections("ra9262")["8"]["text"].count("\n(g) Directing the respondent to provide support") == 1


# ---- groups ----------------------------------------------------------------------------------


@pytest.mark.parametrize("inst", IDS)
def test_groups_cover_every_section_once(inst):
    config = load_json(DATA / inst / "instrument.json")
    covered = []
    for group in config["groups"]:
        covered += [str(n) for n in range(int(group["from"]), int(group["to"]) + 1)]
    assert covered == [str(n) for n in range(1, BASE[inst][1] + 1)]


def test_groups_follow_articles_and_chapters():
    art = load_json(DATA / "ra9165/instrument.json")["groups"]
    assert [g["module"] for g in art] == [f"Art{n:02d}" for n in range(1, 14)]
    assert (art[0]["from"], art[0]["to"], art[1]["from"]) == ("1", "3", "4")
    assert art[1]["title"].startswith("Article II: Unlawful Acts and Penalties")
    chap = load_json(DATA / "ra10175/instrument.json")["groups"]
    assert [g["module"] for g in chap] == [f"Ch{n:02d}" for n in range(1, 9)]
    assert (chap[1]["from"], chap[1]["to"]) == ("4", "7")


# ---- history ---------------------------------------------------------------------------------


@pytest.mark.parametrize("inst", IDS)
def test_versions_dates_and_laws(inst):
    versions = replay.replay(inst)
    assert [(v["date"]) for v in versions] == [d for d, _ in VERSIONS[inst]]
    laws = [law["id"] for law in replay.law_order(replay.amendments(inst))]
    assert laws == [law for _, law in VERSIONS[inst]][1:]
    for version in versions:
        assert [a["id"] for a in version["articles"]] == [a["id"] for a in base(inst)["articles"]]
        assert all(a["text"] for a in version["articles"])  # nothing is repealed whole


def test_amendment_dates_match_versions():
    for inst in IDS:
        dates = {law["effective"] for law in replay.amendments(inst)}
        written = {p.stem for p in (DATA / inst / "versions").glob("*.json")} - {BASE[inst][0]}
        assert dates == written, inst
        for law in replay.amendments(inst):
            assert law["effective"] > BASE[inst][0]


def test_laws_that_amend_nothing_have_one_version():
    for inst in ("bp22", "pd1612", "ra9262"):
        assert load_json(DATA / inst / "amendments.json") == {"laws": []}
        assert [p.name for p in (DATA / inst / "versions").glob("*.json")] == [f"{BASE[inst][0]}.json"]


def test_only_the_listed_sections_change():
    for inst in IDS:
        versions = replay.replay(inst)
        laws = replay.law_order(replay.amendments(inst))
        for before, after, law in zip(versions, versions[1:], laws):
            listed = {c["article"] for c in law["changes"]}
            changed = {a["id"] for a, b in zip(before["articles"], after["articles"]) if a != b}
            assert changed == listed, (inst, law["id"])


# ---- each edit is printed in its amending law --------------------------------------------------


def amending_lines(inst, law):
    return [parse_spl.plain(l) for l in parse_spl.page_lines(parse_spl.amending_page(inst, law))]


def undo(inst, law, article, line):
    """The line as the page prints it: a corrected word goes back to its printed form."""
    for fix in parse_spl.corrections(inst, law):
        if fix["article"] == article:
            line = line.replace(fix["to"], fix["from"])
    return line


@pytest.mark.parametrize("inst", IDS)
def test_every_edit_is_printed_in_the_amending_law(inst):
    old = {a["id"]: a for a in base(inst)["articles"]}
    for law in replay.law_order(replay.amendments(inst)):
        data = edits(inst, law["id"])
        assert data["law"] == law["id"]
        if law["id"] == "ra11930":
            continue  # a partial repeal, see test_ra11930
        page = words(" ".join(amending_lines(inst, law["id"])))
        for edit in data["edits"]:
            assert edit["op"] == "replace" and set(edit) <= {"op", "article", "heading", "text"}
            number = edit["article"]
            for line in edit["text"].split("\n"):
                if words(undo(inst, law["id"], number, line)) in page:
                    continue
                # a part the law leaves out with `x x x`: the line is the section as it stood
                assert line in old[number]["text"].split("\n"), (law["id"], number, line[:80])
            if "heading" in edit:
                assert words(edit["heading"]) in page
            old[number] = {"id": number, "heading": edit.get("heading", old[number]["heading"]), "text": edit["text"]}


def test_ra10640_prints_x_x_x_and_the_edit_fills_it_from_the_base():
    page = amending_lines("ra9165", "ra10640")
    assert sum(1 for line in page if line.startswith("“x x x")) == 2
    new = edits("ra9165", "ra10640")["edits"][0]["text"].split("\n")
    old = sections("ra9165")["21"]["text"].split("\n")
    assert len(new) == len(old) == 9
    # (1) and (3) are the law's words, the rest is the old text, in order
    assert [new[i] == old[i] for i in range(9)] == [True, False, True, False, True, True, True, True, True]
    assert "noncompliance of these requirements under justifiable grounds" in new[1]
    assert "Provided, finally" in new[1] and "Provided, finally" not in old[1]
    assert "immediately upon the receipt" in new[3] and "under oath" not in new[3]


def test_ra11930():
    # Sec. 44 repeals only paragraph (c)(1) of Sec. 4; the edit holds Sec. 4 without it.
    page = " ".join(amending_lines("ra10175", "ra11930"))
    assert "Section 4 (c) (1) of Republic Act No. 10175" in page and "are hereby repealed" in page
    amendment = load_json(DATA / "ra10175/amendments.json")["laws"][0]
    assert amendment["id"] == "ra11930" and amendment["changes"] == [{"article": "4", "action": "amend"}]
    assert "paragraph (c)(1)" in amendment["evidence"]
    old = sections("ra10175")["4"]["text"].split("\n")
    new = edits("ra10175", "ra11930")["edits"][0]["text"].split("\n")
    gone = [line for line in old if line not in new]
    assert len(gone) == 1 and gone[0].startswith("(1) Cybersex. — The willful engagement")
    assert new == [line for line in old if line != gone[0]]
    assert "(c) Content-related Offenses:" in new and new[new.index("(c) Content-related Offenses:") + 1].startswith("(2) Child Pornography.")
    # Sec. 8 still cites 4(c)(1): it is left as printed (spl-refs makes it a finding)
    now = {a["id"]: a for a in replay.replay("ra10175")[-1]["articles"]}
    assert "Section 4(c)(1)" in now["8"]["text"] and "Cybersex" not in now["4"]["text"]
    assert "Cybersex" in sections("ra10175")["4"]["text"]
    assert edits("ra10175", "ra11930")["edits"][0]["op"] == "replace"


def test_ra3019_edit_headings_and_sections():
    changed = {law["id"]: [c["article"] for c in law["changes"]] for law in replay.amendments("ra3019")}
    assert changed == {
        "ra3047": ["7"], "pd677": ["7"], "pd1288": ["7"], "bp195": ["8", "9", "10", "11", "13"], "ra10910": ["11"],
    }
    latest = {a["id"]: a for a in replay.replay("ra3019")[-1]["articles"]}
    assert "prescribe in twenty years" in latest["11"]["text"]
    assert "Sandiganbayan" in latest["10"]["text"]
    assert latest["8"]["heading"] == "Prima facie evidence of and dismissal due to unexplained wealth."
    assert "fifteenth day of April" in latest["7"]["text"]
    assert latest["9"]["text"].count("\n") == 3


# ---- corrections -----------------------------------------------------------------------------


@pytest.mark.parametrize("inst", IDS)
def test_corrections_are_confirmed_by_two_other_copies(inst):
    data = load_json(DATA / inst / "corrections.json")
    assert data["source"] == f"sc-elibrary-{inst}"
    raw_sections, _ = parse_spl.base_sections(inst)
    for fix in data["corrections"]:
        assert set(fix) - {"law", "field"} == {"article", "from", "to", "source", "copies", "context"}
        assert len(set(fix["copies"])) == 2 and fix["source"] not in fix["copies"]
        law = fix.get("law")
        printed = page_text(inst, fix["source"])
        assert words(fix["from"]) in printed
        assert words(fix["from"]) not in words(fix["context"])
        assert words(fix["to"]) in words(fix["context"])
        for copy in fix["copies"]:
            assert words(fix["context"]) in page_text(inst, copy), (copy, fix["context"])
        if law is None:
            hit = [s for s in raw_sections if s["id"] == fix["article"]]
            assert hit[0]["text"].count(fix["from"]) + hit[0]["heading"].count(fix["from"]) == 1
            assert fix["from"] not in sections(inst)[fix["article"]][fix.get("field", "text")]
        else:
            file = edits(inst, law)
            assert {"article": fix["article"], "from": fix["from"], "to": fix["to"]} in file["corrections"]
            text = [e for e in file["edits"] if e["article"] == fix["article"]][0]["text"]
            assert fix["from"] not in text and fix["to"] in text


def test_corrections_made():
    """Every word of the base that the E-Library page prints wrongly and two other copies print right."""
    made = {
        inst: [(c.get("law"), c["article"], c["from"], c["to"]) for c in load_json(DATA / inst / "corrections.json")["corrections"]]
        for inst in IDS
    }
    assert made["ra3019"] == [
        ("bp195", "13", "he snail lose", "he shall lose"),
        ("bp195", "13", "bur if he is acquitted", "but if he is acquitted"),
        (None, "3", "or haying any", "or having any"),
        (None, "3", "during the tendency thereof", "during the pendency thereof"),
    ]
    assert made["ra9262"] == [
        (None, "3", "rap, sexual harassment", "rape, sexual harassment"),
        (None, "3", "coercion, harrasment or arbitrary", "coercion, harassment or arbitrary"),
        (None, "5", "personal belongingness", "personal belongings"),
        (None, "8", "personal belongingness", "personal belongings"),
        (None, "24", "Prescription Period.", "Prescriptive Period."),
        (None, "26", "do not incure any", "do not incur any"),
    ]
    assert made["ra9165"] == [
        (None, "21", "Provider, further", "Provided, further"),
        (None, "97", "from the effectively of this Act", "from the effectivity of this Act"),
    ]
    assert [m[1:] for m in made["pd1612"]] == [
        ("3", "prision correctional in its medium", "prision correccional in its medium"),
        ("3", "prision correctional in its minimum and", "prision correccional in its minimum and"),
        ("3", "to prision correctional in its minimum period", "to prision correccional in its minimum period"),
    ]
    for inst in ("ra10175", "bp22"):
        assert made[inst] == []


# ---- dates -----------------------------------------------------------------------------------


def test_base_dates_are_in_the_dates_check():
    report = load_json(DATA / "dates-check.json")
    rows = {(d["instrument"], d["law"]): d for d in report["differences"]}
    assert rows[("ra9165", "ra9165")]["kind"] == "theirs-wrong" and rows[("ra9165", "ra9165")]["ours"] == "2002-07-04"
    assert rows[("ra10175", "ra10175")]["kind"] == "reading" and rows[("ra10175", "ra10175")]["theirs"] == "2012-11-13"
    assert rows[("pd1612", "pd1612")]["kind"] == "theirs-wrong" and rows[("pd1612", "pd1612")]["theirs"] == "1979-06-15"
    for inst in ("bp22", "ra3019", "ra9262"):
        assert (inst, inst) not in rows


# ---- Lean --------------------------------------------------------------------------------------


@pytest.mark.parametrize("inst", IDS)
def test_gen_lean_is_current(inst):
    result = subprocess.run(["uv", "run", "python", "tools/gen_lean.py", inst, "--check"], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("inst,day", [(inst, d) for inst in IDS for d, _ in VERSIONS[inst]])
def test_lean_dump_equals_version(inst, day):
    result = subprocess.run(["lake", "exe", "dump", inst, "--at", day], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    data = load_json(DATA / inst / "versions" / f"{day}.json")
    assert result.stdout == json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
