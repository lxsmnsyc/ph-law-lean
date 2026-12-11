"""Contract `finding-format` v1: data/findings/*.json.

Schema, unique ids across all files, and `file` exists. Zero tests when the folder is empty.
"""

import re
from datetime import date

import pytest

from conftest import DATA, ROOT, files_in, load_json

FINDING_FILES = files_in(DATA / "findings")

CATEGORIES = {"contradiction", "reference", "typo", "fossil", "model", "history"}
PROOFS = {"lean", "read"}
FIELDS = {"id", "instrument", "category", "proof", "statement", "articles", "names", "file", "quotes"}
QUOTE_FIELDS = {"article", "at", "text"}
LEAN_NAME = re.compile(r"^[A-Za-z_][\w']*(\.[A-Za-z_][\w']*)+$")


def string_list(value):
    return isinstance(value, list) and value and all(isinstance(v, str) and v for v in value)


def all_findings():
    for path in FINDING_FILES:
        data = load_json(path)
        assert set(data) == {"findings"}, f"{path.name}: top level must be {{findings}}"
        for finding in data["findings"]:
            yield path, finding


@pytest.mark.parametrize("path", FINDING_FILES, ids=lambda p: p.name)
def test_finding_schema(path):
    data = load_json(path)
    assert set(data) == {"findings"}
    for f in data["findings"]:
        where = f"{path.name} {f.get('id')!r}"
        assert set(f) == FIELDS, f"{where}: fields {set(f) ^ FIELDS}"
        assert isinstance(f["id"], str) and re.match(r"^[a-z0-9][a-z0-9-]*$", f["id"]), where
        assert string_list(f["instrument"]), where
        assert f["category"] in CATEGORIES, where
        assert f["proof"] in PROOFS, where
        assert isinstance(f["statement"], str) and f["statement"].strip(), where
        assert string_list(f["articles"]), where
        assert string_list(f["names"]), where
        for name in f["names"]:
            assert LEAN_NAME.match(name), f"{where}: bad Lean name {name!r}"
        assert isinstance(f["quotes"], list), where
        for quote in f["quotes"]:
            assert set(quote) <= QUOTE_FIELDS and {"article", "text"} <= set(quote), where
            assert isinstance(quote["text"], str) and quote["text"], where
            if "at" in quote:
                date.fromisoformat(quote["at"])


def test_finding_ids_unique():
    seen = {}
    for path, f in all_findings():
        assert f["id"] not in seen, f"{f['id']!r} in {path.name} and {seen[f['id']]}"
        seen[f["id"]] = path.name


def test_finding_files_exist():
    for path, f in all_findings():
        assert (ROOT / f["file"]).is_file(), f"{path.name} {f['id']!r}: missing file {f['file']}"
