"""Replay an instrument's amending laws on its base text and write one version file per date.

Reads, for the instrument `<id>`:

- data/<id>/instrument.json: `base.effective` names the base version.
- data/<id>/versions/<base.effective>.json: the base text.
- data/<id>/amendments.json: the amending laws (contract `amendment-list`).
- data/<id>/edits/**/<law>.json: each law's edits (contract `edit-format`).

Laws apply in `effective` order, ties by law id. Writes
data/<id>/versions/<effective>.json once per date, holding every law in force on
that date. Version files that no date produces are deleted; the base stays.
Deterministic: the same inputs give the same bytes.

Run: uv run python tools/replay.py <id>
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


class ReplayError(ValueError):
    pass


def load(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def folder(inst: str) -> pathlib.Path:
    """data/<id>/, which must hold instrument.json."""
    path = DATA / inst
    if not (path / "instrument.json").is_file():
        raise ReplayError(f"{inst}: no data/{inst}/instrument.json")
    return path


def instrument(inst: str) -> dict:
    """The instrument's config, data/<id>/instrument.json."""
    config = load(folder(inst) / "instrument.json")
    if config.get("id") != inst:
        raise ReplayError(f"{inst}: instrument.json has id {config.get('id')!r}")
    return config


def base_path(inst: str) -> pathlib.Path:
    return folder(inst) / "versions" / f"{instrument(inst)['base']['effective']}.json"


def amendments(inst: str) -> list[dict]:
    return load(folder(inst) / "amendments.json")["laws"]


def law_order(laws: list[dict]) -> list[dict]:
    """Laws sorted by effective date, ties by law id."""
    return sorted(laws, key=lambda law: (law["effective"], law["id"]))


def edit_file(inst: str, law_id: str) -> pathlib.Path:
    """The one file data/<id>/edits/**/<law_id>.json."""
    found = sorted((folder(inst) / "edits").rglob(f"{law_id}.json"))
    if not found:
        raise ReplayError(f"{law_id}: no edit file")
    if len(found) > 1:
        raise ReplayError(f"{law_id}: {len(found)} edit files")
    return found[0]


def apply_edits(articles: list[dict], law_id: str, edits: list[dict]) -> list[dict]:
    """Return a new article list with one law's edits applied. The input is not changed."""
    out = [dict(article) for article in articles]
    for edit in edits:
        index = {article["id"]: i for i, article in enumerate(out)}
        needed = {"replace": ("article", "text"), "insert": ("article", "after", "heading", "text"), "repeal": ("article",)}
        missing = [key for key in needed.get(edit.get("op"), ("op",)) if key not in edit]
        if missing:
            raise ReplayError(f"{law_id} {edit.get('op')} {edit.get('article')}: missing {', '.join(missing)}")
        art = edit["article"]
        where = f"{law_id} {edit['op']} {art}"
        # Each op checks the state it expects, so a wrong edit fails loudly.
        if edit["op"] == "replace":
            if art not in index:
                raise ReplayError(f"{where}: no such article")
            target = out[index[art]]
            target["text"] = edit["text"]
            if "heading" in edit:
                target["heading"] = edit["heading"]
        elif edit["op"] == "insert":
            if art in index:
                raise ReplayError(f"{where}: id already exists")
            if edit["after"] not in index:
                raise ReplayError(f"{where}: after {edit['after']} not found")
            out.insert(index[edit["after"]] + 1, {"id": art, "heading": edit["heading"], "text": edit["text"]})
        elif edit["op"] == "repeal":
            if art not in index:
                raise ReplayError(f"{where}: no such article")
            if out[index[art]]["text"] is None:
                raise ReplayError(f"{where}: already repealed")
            out[index[art]]["text"] = None
        else:
            raise ReplayError(f"{where}: unknown op")
    return out


def replay(inst: str) -> list[dict]:
    """Return every version of the instrument, the base first, as {date, articles}."""
    base = load(base_path(inst))
    if base["date"] != instrument(inst)["base"]["effective"]:
        raise ReplayError(f"{inst}: base version has date {base['date']}")
    return replay_laws(base, amendments(inst), lambda law_id: load(edit_file(inst, law_id)))


def replay_laws(base: dict, laws: list[dict], load_edits) -> list[dict]:
    """Replay `laws` on `base`; `load_edits(law_id)` returns that law's edit file as a dict."""
    laws = law_order(laws)
    versions = [base]
    articles = base["articles"]
    for law in laws:
        # A law on or before the base date would merge into the base text.
        if law["effective"] <= base["date"]:
            raise ReplayError(f"{law['id']}: effective {law['effective']} is not after the base date {base['date']}")
        data = load_edits(law["id"])
        if data["law"] != law["id"]:
            raise ReplayError(f"{law['id']}: file holds {data['law']}")
        articles = apply_edits(articles, law["id"], data["edits"])
        if versions[-1]["date"] == law["effective"]:
            versions[-1] = {"date": law["effective"], "articles": articles}
        else:
            versions.append({"date": law["effective"], "articles": articles})
    return versions


def dumps(version: dict) -> str:
    return json.dumps(version, ensure_ascii=False, indent=2) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        sys.exit(__doc__)
    inst = argv[0]
    versions = replay(inst)
    out = folder(inst) / "versions"
    wanted = {f"{v['date']}.json" for v in versions}
    for stale in out.glob("*.json"):
        if stale.name not in wanted:
            stale.unlink()
    for version in versions[1:]:
        (out / f"{version['date']}.json").write_text(dumps(version), encoding="utf-8")
    print(f"wrote {len(versions) - 1} versions, latest {versions[-1]['date']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
