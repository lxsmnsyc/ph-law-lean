"""Replay the amending laws on the 1930 text and write one version file per date.

Reads data/rpc/versions/1932-01-01.json, data/rpc/amendments.json and
data/rpc/edits/{pre,post}/<law>.json. Laws apply in `effective` order, ties by
law id. Writes data/rpc/versions/<effective>.json once per date, holding every
law in force on that date. Deterministic: the same inputs give the same bytes.

Run: uv run python tools/replay.py
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RPC = ROOT / "data/rpc"
BASE = RPC / "versions/1932-01-01.json"


class ReplayError(ValueError):
    pass


def load(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def law_order(laws: list[dict]) -> list[dict]:
    """Laws sorted by effective date, ties by law id."""
    return sorted(laws, key=lambda law: (law["effective"], law["id"]))


def edit_file(law_id: str) -> pathlib.Path:
    for folder in ("pre", "post"):
        path = RPC / "edits" / folder / f"{law_id}.json"
        if path.exists():
            return path
    raise ReplayError(f"{law_id}: no edit file")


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


def replay() -> list[dict]:
    """Return every version, the base first, as {date, articles}."""
    return replay_laws(load(BASE), load(RPC / "amendments.json")["laws"], lambda law_id: load(edit_file(law_id)))


def replay_laws(base: dict, laws: list[dict], load_edits) -> list[dict]:
    """Replay `laws` on `base`; `load_edits(law_id)` returns that law's edit file as a dict."""
    laws = law_order(laws)
    versions = [base]
    articles = base["articles"]
    for law in laws:
        # A law on or before the base date would merge into the 1930 text.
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


def main() -> int:
    versions = replay()
    folder = RPC / "versions"
    wanted = {f"{v['date']}.json" for v in versions}
    for stale in folder.glob("*.json"):
        if stale.name not in wanted:
            stale.unlink()
    for version in versions[1:]:
        (folder / f"{version['date']}.json").write_text(dumps(version), encoding="utf-8")
    print(f"wrote {len(versions) - 1} versions, latest {versions[-1]['date']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
