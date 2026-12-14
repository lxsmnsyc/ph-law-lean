"""Compare our effective dates with lexifina's in-force dates.

Reads data/lexifina/laws.csv (public-domain data from lexifina/philippines-law at
the commit in data/lexifina/SOURCE.md). The file is parsed as text with `csv` and
never executed.

Ours: `effective` of every law in data/*/amendments.json and `base.effective` in
data/*/instrument.json. Theirs: `in_force_days` of the row for the same law. A
row can list more than one day, separated by ";". A date matches when it is one
of them.

Row keys: `act-N`, `ra-N`, `pd-N`, `bp-N`, `ca-N`, and `eo-N-YEAR` (the year the
order was signed). A law with no row is `missing`.

Run: uv run python tools/dates_check.py     (print every difference)
"""

import csv
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CSV = DATA / "lexifina" / "laws.csv"


def load_rows() -> dict[str, dict]:
    with CSV.open(encoding="utf-8", newline="") as handle:
        return {row["key"]: row for row in csv.DictReader(handle)}


def row_key(law: str, approved: str) -> str:
    """The lexifina key for a law id such as `ra6268` or `eo209`."""
    match = re.fullmatch(r"([a-z]+)(\d+[a-z]?)", law)
    if not match:
        raise ValueError(f"cannot read law id {law!r}")
    kind, number = match.groups()
    if kind == "eo":
        return f"eo-{number}-{approved[:4]}"
    return f"{kind}-{number}"


def our_dates() -> list[dict]:
    """Every date we hold: {instrument, law, role, ours, approved}."""
    out = []
    for path in sorted(DATA.glob("*/instrument.json")):
        inst = path.parent.name
        config = json.loads(path.read_text(encoding="utf-8"))
        base = config["base"]
        out.append({"instrument": inst, "law": base["law"], "role": "base", "ours": base["effective"], "approved": None})
    for path in sorted(DATA.glob("*/amendments.json")):
        inst = path.parent.name
        for law in json.loads(path.read_text(encoding="utf-8"))["laws"]:
            out.append({"instrument": inst, "law": law["id"], "role": "amending", "ours": law["effective"], "approved": law["approved"]})
    return out


# Base laws are signed in these years when the id alone is not enough (the eo key
# carries the year).
BASE_YEAR = {"eo209": "1987"}


def compare() -> list[dict]:
    """One entry per date: ours, theirs (a list), and status match, differ or missing."""
    rows = load_rows()
    out = []
    for item in our_dates():
        approved = item["approved"] or (BASE_YEAR.get(item["law"], "") + "-")
        key = row_key(item["law"], approved)
        row = rows.get(key)
        entry = dict(item, key=key)
        if row is None:
            entry.update(theirs=[], status="missing")
        else:
            theirs = row["in_force_days"].split(";")
            entry.update(theirs=theirs, status="match" if item["ours"] in theirs else "differ")
        out.append(entry)
    return out


def main() -> None:
    entries = compare()
    counts: dict[str, int] = {}
    for entry in entries:
        counts[entry["status"]] = counts.get(entry["status"], 0) + 1
        if entry["status"] != "match":
            print(entry["instrument"], entry["law"], entry["status"], "ours", entry["ours"], "theirs", ";".join(entry["theirs"]))
    print(len(entries), "dates", counts)


if __name__ == "__main__":
    main()
