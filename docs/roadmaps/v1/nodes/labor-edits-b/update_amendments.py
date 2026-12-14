"""Rewrite `changes` in data/labor/amendments.json for the laws of labor-edits-b, so the list names exactly what the edits do.

Adds EO 126 (Sec. 19(c), Art. 176). Run after build_edits.py: python3 -I docs/roadmaps/v1/nodes/labor-edits-b/update_amendments.py
"""

import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[5]
path = ROOT / "data/labor/amendments.json"
data = json.loads(path.read_text(encoding="utf-8"))
ACTION = {"replace": "amend", "insert": "insert", "repeal": "repeal"}
NOTES = {
    "eo111": "labor-edits-b: Sec. 5 is read by subject, as the Lawphil consolidated page marks it: the conditions for registration of federations (237-a) are repealed, and the second paragraphs of 238 (restructuring of registered organizations) and 240 (incumbent affiliates) go. The order prints them as Arts. 258, 239 and 241. The earlier list entries 239 and 241 (amend) are dropped.",
    "ra6715": "labor-edits-b: Sec. 26's new Art. 260 takes over the subject of 259-a (provisions for mutual observance and a grievance machinery), so 259-a is repealed. 269 does not exist before this law (the base has none), so Sec. 29 is an insert after 265; 265 is an insert (BP 130 repealed the old article).",
    "ra6727": "labor-edits-b: Art. 122 is an insert (the base has none). The new Art. 123 carries the effectivity of a Wage Order, so 124-a is repealed. Art. 125 is not printed and stays.",
    "ra10151": "labor-edits-b: the printed Arts. 154 to 161 of the new Chapter V are ids 155-A to 155-H (after 155, Distribution of Homework); Secs. 3 and 5 renumber the other articles, which changes no words.",
    "ra10396": "labor-edits-b: id 228 holds Indorsement of cases to Labor Arbiters, repealed by BP 130; the new article restores it under the new heading.",
    "ra10741": "labor-edits-b: the page prints the 2015 numbers 220 and 222; by heading they are 213 and 215 (Sec. 3 says so).",
    "ra10757": "labor-edits-b: the page prints the 2015 number 302; by heading (Retirement) it is 287.",
    "ra10789": "labor-edits-b: the page prints the 2015 number 302-A; it follows Retirement (287), so the id is 287-A.",
}
laws = [law for law in data["laws"] if law["id"] != "eo126"]
ids = [law["id"] for law in laws]
first = ids.index("eo47")
for law in laws[first:]:
    f = ROOT / "data/labor/edits" / f"{law['id']}.json"
    edits = json.loads(f.read_text(encoding="utf-8"))["edits"]
    changes = []
    for e in edits:
        action = ACTION[e["op"]]
        if law["id"] == "ra10396":
            action = "restore"
        changes.append({"article": e["article"], "action": action})
    law["changes"] = changes
    if law["id"] in NOTES and "labor-edits-b:" not in law["evidence"]:
        law["evidence"] = law["evidence"].rstrip() + " " + NOTES[law["id"]]
page = (ROOT / "data/labor/sources/eo126.html").read_bytes()
eo126 = {
    "id": "eo126",
    "title": "Reorganizing the Ministry of Labor and Employment: Sec. 19(c) adds the ECC Executive Director to the Employees' Compensation Commission (Art. 176)",
    "kind": "EO",
    "number": "126",
    "approved": "1987-01-31",
    "effective": "1987-01-31",
    "changes": [{"article": "176", "action": "amend"}],
    "source": "https://lawphil.net/executive/execord/eo1987/eo_126_1987.html",
    "evidence": "Lawphil page. Sec. 19(c): the Employees' Compensation Commission 'is hereby reorganized to include the Executive Director of the ECC as an ex-oficio member of the Commission'. The order names no article; the Lawphil PD 442 page marks Art. 176 'as amended by Section 19 [c], Executive Order No. 126', so it is an amend of 176 (labor-survey decided this). Sec. 34: 'This Executive Order shall take effect immediately upon its approval'; approved January 31, 1987 (the page heading and its last line). lexifina has 1987-03-30; no publication line is saved, so the approval date stays (see data/dates-check.json).",
    "sha256": hashlib.sha256(page).hexdigest(),
}
laws.insert(ids.index("eo111"), eo126)
data["laws"] = laws
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(len(laws), "laws")
