"""Rewrite `changes` in data/labor/amendments.json for the laws that have edits, so the list names exactly what the edits do.

Drops pd570a (the base holds it). A change keeps its place in the law's order; moves are a repeal and an insert.
Run after build_edits.py: python3 -I docs/roadmaps/v1/nodes/labor-edits-a/update_amendments.py
"""

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[5]
path = ROOT / "data/labor/amendments.json"
data = json.loads(path.read_text(encoding="utf-8"))
ACTION = {"replace": "amend", "insert": "insert", "repeal": "repeal"}
NOTES = {
    "pd626": "labor-edits-a: Sec. 1 and Sec. 2 replace Titles II and III as a whole, so the old articles with lower-case ids (167-a to 209-x) are repealed here; 167-b is the base id of Art. 172, repealed and re-inserted as 172.",
    "pd850": "labor-edits-a: new Arts. 16, 21, 22, 38, 86, 94, 95, 96, 225 and 261 are inserts; 35-a (Art. 21), 209-y (Art. 94), 19-b, 19-a, 23-a, 87-a, 91-a, 223-a and 259-b are repealed because the new article takes over their subject.",
    "pd1368": "labor-edits-a: Art. 208-A is an insert.",
    "pd1412": "labor-edits-a: Art. 28 is named by the clause but not printed, and the consolidated Art. 28 equals PD 850's text, so it is dropped.",
    "bp70": "labor-edits-a: 249-a is the base id of the concept article, repealed and re-inserted as 247.",
    "bp130": "labor-edits-a: the strike articles 263 and 264 are inserts (the base holds none). The repeal of 265 (improved offer balloting) is dropped, because no listed law creates that article before; 272 (Art. 273(b)) is dropped for the same reason and BP 227 inserts Art. 273. Sec. 16's repeal of paragraph (f) of Art. 251 is an amend of 250.",
    "bp227": "labor-edits-a: Art. 273 (id 272) is an insert.",
}
laws = []
for law in data["laws"]:
    if law["id"] == "pd570a":
        continue
    f = ROOT / "data/labor/edits" / f"{law['id']}.json"
    if f.exists():
        edits = json.loads(f.read_text(encoding="utf-8"))["edits"]
        law["changes"] = [{"article": e["article"], "action": ACTION[e["op"]]} for e in edits]
        if law["id"] in NOTES:
            law["evidence"] = law["evidence"].rstrip() + " " + NOTES[law["id"]]
    laws.append(law)
data["laws"] = laws
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(len(laws), "laws")
