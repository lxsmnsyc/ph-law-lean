"""Tests for the parsed 1930 text of Act No. 3815."""

import hashlib
import importlib.util
import json
import unicodedata

import pytest

from conftest import DATA, ROOT

SOURCE = DATA / "rpc/sources/act3815.html"
SHA = DATA / "rpc/sources/act3815.html.sha256"
VERSION = DATA / "rpc/versions/1932-01-01.json"
CORRECTIONS = DATA / "rpc/corrections.json"


def load_parser():
    spec = importlib.util.spec_from_file_location("parse_base", ROOT / "tools/parse_base.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def parser():
    return load_parser()


@pytest.fixture(scope="module")
def raw_articles(parser):
    return parser.parse(SOURCE.read_bytes())


def test_source_hash():
    digest = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert SHA.read_text(encoding="utf-8").split()[0] == digest


def test_all_articles_in_order():
    articles = json.loads(VERSION.read_text(encoding="utf-8"))["articles"]
    assert [a["id"] for a in articles] == [str(i) for i in range(368)]
    assert articles[0]["heading"] == "Preliminary Article."
    for a in articles:
        assert a["heading"] and a["text"], a["id"]


def test_corrections_occur_once(raw_articles):
    fixes = json.loads(CORRECTIONS.read_text(encoding="utf-8"))["corrections"]
    assert fixes
    by_id = {a["id"]: a for a in raw_articles}
    for fix in fixes:
        # `source` names the saved page the fix comes from (edit-format v2.1).
        assert {"article", "field", "from", "to"} <= set(fix) <= {"article", "field", "from", "to", "source"}, fix
        assert fix["field"] in ("heading", "text"), fix
        assert fix["from"] != fix["to"], fix
        assert by_id[fix["article"]][fix["field"]].count(fix["from"]) == 1, fix


def test_version_is_raw_plus_corrections(parser, raw_articles):
    fixes = json.loads(CORRECTIONS.read_text(encoding="utf-8"))["corrections"]
    parser.apply_corrections(raw_articles, fixes)
    expected = json.dumps(
        {"date": "1932-01-01", "articles": raw_articles}, ensure_ascii=False, indent=2
    ) + "\n"
    assert VERSION.read_bytes() == expected.encode("utf-8")


def test_known_ocr_fixes_applied():
    text = VERSION.read_text(encoding="utf-8")
    for bad in ("irresponsbile", "ivithout", "sjhatl", "commisison", "penalites", "phi1", "inj uries"):
        assert bad not in text, bad


def test_parse_is_deterministic(parser):
    assert parser.parse(SOURCE.read_bytes()) == parser.parse(SOURCE.read_bytes())


def test_text_is_nfc():
    for a in json.loads(VERSION.read_text(encoding="utf-8"))["articles"]:
        assert unicodedata.is_normalized("NFC", a["heading"]), a["id"]
        assert unicodedata.is_normalized("NFC", a["text"]), a["id"]


def articles_by_id():
    data = json.loads(VERSION.read_text(encoding="utf-8"))
    return {a["id"]: a for a in data["articles"]}


def test_art_25_keeps_penalty_scale():
    text = articles_by_id()["25"]["text"]
    for needle in ("Reclusion perpetua", "ACCESSORY PENALTIES", "PRINCIPAL PENALTIES", "Payment of costs."):
        assert needle in text, needle


def test_art_76_keeps_duration_table():
    lines = articles_by_id()["76"]["text"].split("\n")
    assert "Arresto menor | From 1 to 30 days. | From 1 to 10 days. | From 11 to 20 days. | From 21 to 30 days." in lines
    assert any(line.startswith("Reclusion temporal | From 12 years and 1 day to 20 years.") for line in lines)
    # Header row plus five penalty rows.
    assert sum(" | " in line for line in lines) == 6


def test_summary_table_and_approval_line_excluded():
    arts = articles_by_id()
    assert "TABULATION" not in arts["61"]["text"]
    assert "Approved, December" not in arts["367"]["text"]
    assert "Act 3247, sections 1, 2, 3, and 5; and" in arts["367"]["text"]
