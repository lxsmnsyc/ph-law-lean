"""Contract `instrument-layout`: data/<id>/instrument.json and the pipeline that reads it."""

import importlib.util
import json
import re
import subprocess
import sys

import pytest

from conftest import DATA, ROOT, load_json

sys.path.insert(0, str(ROOT / "tools"))
import replay  # noqa: E402

CONFIGS = sorted(DATA.glob("*/instrument.json"))
IDS = [path.parent.name for path in CONFIGS]
ACT4103_DATES = ["1933-12-05", "1935-08-08", "1965-06-19"]


def load_tool(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"tools/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def number(art_id):
    return int(re.match(r"\d+", art_id).group(0))


def skip_if_edits_pending(inst):
    """An instrument whose base text and law list are in but whose edits are not (family, until
    `family-edits`; lgc, until `lgc-edits`) cannot be replayed yet. Skip as soon as one listed law has no edit file."""
    if inst not in ("family", "lgc"):  # any other instrument with a listed law and no edit file must still fail; TEMPORARY for lgc: `lgc-edits` removes it
        return
    for law in replay.amendments(inst):
        if not list((DATA / inst / "edits").rglob(f"{law['id']}.json")):
            pytest.skip(f"{inst}: edits pending ({law['id']})")


def test_instruments_found():
    assert "rpc" in IDS and "act4103" in IDS


@pytest.mark.parametrize("inst", IDS)
def test_config_validates(inst):
    config = load_json(DATA / inst / "instrument.json")
    assert set(config) == {"id", "title", "unit", "base", "groups"}
    assert config["id"] == inst
    assert re.fullmatch(r"[a-z]+[0-9]*", inst)
    assert config["title"].strip() == config["title"] != ""
    assert config["unit"] in ("Article", "Section")
    base = config["base"]
    assert set(base) == {"law", "effective", "source"}
    assert re.fullmatch(r"(act|ca|ra|pd|bp|eo)\d+", base["law"])
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", base["effective"])
    assert (DATA / inst / base["source"]).is_file()
    assert (DATA / inst / "versions" / f"{base['effective']}.json").is_file()
    assert (DATA / inst / "amendments.json").is_file()
    groups = config["groups"]
    assert groups
    last = -1
    modules = set()
    for group in groups:
        assert set(group) <= {"module", "from", "to", "title"} and {"module", "from", "to"} <= set(group)
        assert re.fullmatch(r"[A-Z][A-Za-z0-9]*(/[A-Z][A-Za-z0-9]*)*", group["module"])
        assert group["module"] != "Edits"
        assert group["module"] not in modules
        modules.add(group["module"])
        assert last < number(group["from"]) <= number(group["to"])
        last = number(group["to"])


@pytest.mark.parametrize("inst", IDS)
def test_every_article_is_in_a_group(inst):
    skip_if_edits_pending(inst)
    config = load_json(DATA / inst / "instrument.json")
    latest = replay.replay(inst)[-1]
    for art in latest["articles"]:
        n = number(art["id"])
        assert any(number(g["from"]) <= n <= number(g["to"]) for g in config["groups"]), art["id"]


@pytest.mark.parametrize("inst", IDS)
def test_gen_lean_check_passes(inst):
    skip_if_edits_pending(inst)
    result = subprocess.run(
        ["uv", "run", "python", "tools/gen_lean.py", inst, "--check"], cwd=ROOT, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("inst", IDS)
def test_committed_versions_equal_replay(inst):
    skip_if_edits_pending(inst)
    versions = replay.replay(inst)
    folder = DATA / inst / "versions"
    assert sorted(p.name for p in folder.glob("*.json")) == sorted(f"{v['date']}.json" for v in versions)
    for version in versions[1:]:
        assert (folder / f"{version['date']}.json").read_text(encoding="utf-8") == replay.dumps(version)


@pytest.mark.parametrize("inst", IDS)
def test_every_listed_change_is_edited(inst):
    skip_if_edits_pending(inst)
    kinds = {"amend": "replace", "restore": "replace", "insert": "insert", "repeal": "repeal"}
    for law in replay.amendments(inst):
        edits = load_json(replay.edit_file(inst, law["id"]))["edits"]
        listed = sorted((c["article"], kinds[c["action"]]) for c in law["changes"])
        assert sorted((e["article"], e["op"]) for e in edits) == listed, law["id"]


def test_tools_name_no_instrument():
    for name in ("survey", "replay", "gen_lean"):
        text = (ROOT / f"tools/{name}.py").read_text(encoding="utf-8")
        assert not re.search(r"rpc|3815", text, re.IGNORECASE), name


def test_act4103_dates():
    assert [v["date"] for v in replay.replay("act4103")] == ACT4103_DATES
    laws = replay.amendments("act4103")
    assert [(law["id"], law["effective"]) for law in laws] == [("act4225", "1935-08-08"), ("ra4203", "1965-06-19")]
    assert load_json(DATA / "act4103/instrument.json")["base"]["effective"] == ACT4103_DATES[0]


def test_act4103_latest_equals_text_json():
    latest = replay.replay("act4103")[-1]["articles"]
    text = load_json(DATA / "act4103/text.json")["articles"]
    assert [{"id": "sec" + a["id"], "heading": a["heading"], "text": a["text"]} for a in latest] == text


def test_act4103_older_versions_differ_only_where_amended():
    versions = replay.replay("act4103")
    laws = replay.law_order(replay.amendments("act4103"))
    latest = {a["id"]: a["text"] for a in versions[-1]["articles"]}
    for version in versions[:-1]:
        later = {c["article"] for law in laws if law["effective"] > version["date"] for c in law["changes"]}
        for art in version["articles"]:
            if art["id"] not in later:
                assert art["text"] == latest[art["id"]], (version["date"], art["id"])
        assert later, version["date"]


def test_act4103_history_is_rebuilt_from_sources():
    statutes = load_tool("statutes")
    for rel, text in statutes.build_history().items():
        assert (DATA / "act4103" / rel).read_text(encoding="utf-8") == text, rel


@pytest.mark.parametrize("day", ACT4103_DATES)
def test_act4103_history_dumps_each_version(day):
    result = subprocess.run(
        ["lake", "exe", "dump", "act4103.history", "--at", day], cwd=ROOT, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    data = load_json(DATA / "act4103/versions" / f"{day}.json")
    assert result.stdout == json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def test_act4103_provisions_keep_their_names():
    # Isl.lean and the findings cite act4103.sec<n> as Provisions; the history is apart.
    assert "def sec1 : Provision" in (ROOT / "PhLaw/Statutes/Act4103.lean").read_text(encoding="utf-8")
    main = (ROOT / "PhLaw/Act4103/Main.lean").read_text(encoding="utf-8")
    assert "namespace PhLaw.act4103.history" in main
    assert 'register_instrument "act4103.history"' in main
