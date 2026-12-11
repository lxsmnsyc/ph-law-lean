"""Contract `edit-format` v1: data/rpc/versions/*.json and data/rpc/edits/{pre,post}/*.json.

Every test is parametrized over the files found, so an empty folder gives zero tests.
"""

import re
import unicodedata
from datetime import date

import pytest

from conftest import DATA, files_in, load_json

VERSIONS = files_in(DATA / "rpc" / "versions")
EDITS = files_in(DATA / "rpc" / "edits")

ARTICLE_ID = re.compile(r"^\d+(-([A-Z]|[a-z]+))*$")
OPS = {"replace", "insert", "repeal"}


def check_text(value, where):
    assert isinstance(value, str), f"{where}: text must be a string"
    assert unicodedata.is_normalized("NFC", value), f"{where}: text is not NFC"
    assert "\r" not in value, f"{where}: text has a carriage return"


def check_id(value, where):
    assert isinstance(value, str) and ARTICLE_ID.match(value), f"{where}: bad article id {value!r}"


@pytest.mark.parametrize("path", VERSIONS, ids=lambda p: p.name)
def test_version_file(path):
    data = load_json(path)
    assert set(data) == {"date", "articles"}
    date.fromisoformat(data["date"])
    assert path.stem == data["date"], "file name must be the version date"
    seen = set()
    for article in data["articles"]:
        where = f"{path.name} article {article.get('id')!r}"
        assert set(article) == {"id", "heading", "text"}, where
        check_id(article["id"], where)
        assert article["id"] not in seen, f"{where}: duplicate id"
        seen.add(article["id"])
        assert isinstance(article["heading"], str), where
        assert unicodedata.is_normalized("NFC", article["heading"]), where
        if article["text"] is not None:
            check_text(article["text"], where)


@pytest.mark.parametrize("path", EDITS, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_edit_file(path):
    assert path.parent.name in {"pre", "post"}, "edit files live in edits/pre or edits/post"
    data = load_json(path)
    assert set(data) <= {"law", "edits", "corrections", "source"}
    assert {"law", "edits"} <= set(data)
    if "source" in data:
        assert isinstance(data["source"], str) and data["source"], "top-level source must be a non-empty string"
    assert data["law"] == path.stem, "law id must equal the file name"
    assert data["edits"], "a law with no edits has no file"
    for edit in data["edits"]:
        where = f"{path.name} edit {edit.get('article')!r}"
        op = edit.get("op")
        assert op in OPS, f"{where}: bad op {op!r}"
        check_id(edit.get("article"), where)
        if op == "repeal":
            assert set(edit) == {"op", "article"}, where
            continue
        allowed = {"op", "article", "heading", "text"} | ({"after"} if op == "insert" else set())
        assert set(edit) <= allowed, f"{where}: unknown keys {set(edit) - allowed}"
        check_text(edit.get("text"), where)
        if "heading" in edit:
            assert isinstance(edit["heading"], str), where
        if op == "insert":
            check_id(edit.get("after"), where)
            assert "heading" in edit, f"{where}: insert needs a heading"
    for fix in data.get("corrections", []):
        where = f"{path.name} correction {fix.get('article')!r}"
        assert {"article", "from", "to"} <= set(fix) <= {"article", "from", "to", "field", "source"}, where
        assert fix.get("field", "text") in {"text", "heading"}, where
        if "source" in fix:
            assert isinstance(fix["source"], str) and fix["source"], where
        check_id(fix["article"], where)
        assert fix["from"] and fix["from"] != fix["to"], where
