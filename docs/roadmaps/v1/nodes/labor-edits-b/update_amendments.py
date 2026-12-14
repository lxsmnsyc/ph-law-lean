"""Rewrite `changes` in data/labor/amendments.json for the laws of labor-edits-b, so the list names exactly what the edits do.

Adds PD 823 (Secs. 4 to 9 and 12, Arts. 266 to 272) and EO 126 (Sec. 19(c), Art. 176), and the BP 130 and BP 227 changes that PD 823 makes possible. Run after build_edits.py: python3 -I docs/roadmaps/v1/nodes/labor-edits-b/update_amendments.py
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
    "ra6715": "labor-edits-b: Sec. 26's new Art. 260 takes over the subject of 259-a (provisions for mutual observance and a grievance machinery), so 259-a is repealed. 269 is created by PD 823 (Sec. 7), so Sec. 29 amends it. 265 is an insert (BP 130 repealed the old article, which no listed law creates).",
    "ra6727": "labor-edits-b: Art. 122 is an insert (the base has none). The new Art. 123 carries the effectivity of a Wage Order, so 124-a is repealed. Art. 125 is not printed and stays.",
    "ra10151": "labor-edits-b: the printed Arts. 154 to 161 of the new Chapter V are ids 155-A to 155-H (after 155, Distribution of Homework); Secs. 3 and 5 renumber the other articles, which changes no words.",
    "ra10396": "labor-edits-b: id 228 holds Indorsement of cases to Labor Arbiters, repealed by BP 130; the new article restores it under the new heading.",
    "ra10741": "labor-edits-b: the page prints the 2015 numbers 220 and 222; by heading they are 213 and 215 (Sec. 3 says so).",
    "ra10757": "labor-edits-b: the page prints the 2015 number 302; by heading (Retirement) it is 287.",
    "ra10789": "labor-edits-b: the page prints the 2015 number 302-A; it follows Retirement (287), so the id is 287-A.",
}
laws = [law for law in data["laws"] if law["id"] not in ("eo126", "pd823", "pd835", "pd849")]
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
    "approved": "1987-01-30",
    "effective": "1987-03-30",
    "changes": [{"article": "176", "action": "amend"}],
    "source": "https://lawphil.net/executive/execord/eo1987/eo_126_1987.html",
    "evidence": "Lawphil page. Sec. 19(c): the Employees' Compensation Commission 'is hereby reorganized to include the Executive Director of the ECC as an ex-oficio member of the Commission'. The order names no article; the Lawphil PD 442 page marks Art. 176 'as amended by Section 19 [c], Executive Order No. 126', so it is an amend of 176 (labor-survey decided this). Sec. 34: 'This Executive Order shall take effect immediately upon its approval'. Following the repo rule, 'immediately' runs from publication in the Official Gazette: the E-Library line reads '83 OG No. 13, 1420 (March 30, 1987)' (saved as sc-elibrary-eo126.html), so it takes effect on 1987-03-30; lexifina agrees. The order is dated January 30, 1987 on E-Library and in lexifina; the Lawphil page heading and last line print January 31, and the approval date here follows E-Library.",
    "sha256": hashlib.sha256(page).hexdigest(),
}
laws.insert(ids.index("eo111") + 1, eo126)
pd = json.loads((ROOT / "data/labor/edits/pd823.json").read_text(encoding="utf-8"))["edits"]
page823 = (ROOT / "data/labor/sources/pd823.html").read_bytes()
pd823 = {
    "id": "pd823",
    "title": "Strengthening free collective bargaining and trade unionism; regulating foreign activities in the labor field: Secs. 4 to 9 and 12 become Arts. 266 to 272 of the Labor Code",
    "kind": "PD",
    "number": "823",
    "approved": "1975-11-03",
    "effective": "1975-11-03",
    "changes": [{"article": e["article"], "action": "insert"} for e in pd],
    "source": "https://lawphil.net/statutes/presdecs/pd1975/pd_823_1975.html",
    "evidence": "Lawphil page, found by labor-edits-b: it was left out by labor-survey. Sec. 14: 'This Decree shall form part of the Labor Code of the Philippines.' The decree names no article and prints no heading. It is placed by Sec. 14 and by Lawphil's consolidated text of PD 442, which prints Secs. 4, 5, 6, 7, 8 and 12 as Arts. 266 (Requirement for arrest and detention), 267, 268, 269 (Prohibition against aliens), 270 (Regulation of foreign assistance) and 271 (Applicability to farm tenants and rural workers), and Sec. 9 as paragraph (b) of Art. 272 (Penalties). The ids and headings are the consolidated text's; the words are the decree's own. Art. 272 (Penalties) holds the decree's penalties, Sec. 11, and then Sec. 9 (deportation), which is its paragraph (b) in the consolidated text; Sec. 11 is placed there as the decree's penalty provision (labor-edits-b reading: the consolidated text prints the article whole only from BP 227). PD 835 and PD 849 amend Secs. 8 and 11 and are listed. Secs. 1 to 3, 10, 11, 13 and 15 are not Code text. The decree has no effectivity clause and no Official Gazette line is saved (the E-Library page has none, lexifina has no entry): publication date not found, so the date of the decree, November 3, 1975, is used, as for PD 865-A.",
    "sha256": hashlib.sha256(page823).hexdigest(),
}
def amender(num, date, approved_note, ncl, sec_text, sources):
    f = ROOT / "data/labor/edits" / f"pd{num}.json"
    page = (ROOT / f"data/labor/sources/pd{num}.html").read_bytes()
    edits = json.loads(f.read_text(encoding="utf-8"))["edits"]
    return {
        "id": f"pd{num}",
        "title": sec_text,
        "kind": "PD",
        "number": str(num),
        "approved": date,
        "effective": date,
        "changes": [{"article": e["article"], "action": "amend"} for e in edits],
        "source": f"https://lawphil.net/statutes/presdecs/pd1975/pd_{num}_1975.html",
        "evidence": ncl,
        "sha256": hashlib.sha256(page).hexdigest(),
    }


COMMON = (" It amends sections of PD 823, which is part of the Labor Code (PD 823 Sec. 14; this decree says so too). It names no Code article: the sections are placed by Lawphil's consolidated text of PD 442, which prints PD 823 Sec. 8 as Art. 270 and Sec. 11, with Sec. 9, in Art. 272. "
          "Secs. 1 and 10 of PD 823 are not placed by the consolidated text and are not edited. Sec. 'This Decree shall take effect immediately'; no Official Gazette line is on the E-Library page, so publication date not found: the date of the decree is used (lexifina agrees). Ids are the pre-2015 numbers; the words are the decree's own.")
pd835 = amender(835, "1975-11-27",
    None,
    "Lawphil page, found by labor-edits-b from PD 823 (E-Library: sc-elibrary-pd835.html)." + COMMON.replace("Sec. 'This", "Sec. 6: 'This") + " Sec. 2 replaces Sec. 8 (Art. 270; adds that no Filipino may act as agent of foreign aid). Sec. 3 replaces Sec. 11 (Art. 272, the penalties). Sec. 1 amends PD 823 Sec. 1, which is not placed.",
    "Amending PD 823: foreign assistance to labor organizations (Art. 270) and penalties (Art. 272)", None)
pd849 = amender(849, "1975-12-16",
    None,
    "Lawphil page, found by labor-edits-b from PD 823 (E-Library: sc-elibrary-pd849.html)." + COMMON.replace("Sec. 'This", "Sec. 8: 'This") + " Sec. 2 replaces Sec. 8 again (Art. 270; the Filipino-agent paragraph of PD 835 goes) and Sec. 3 defines trade union activities (also Art. 270, after its first paragraph, as the consolidated text has it). Sec. 5 replaces Sec. 11 (Art. 272). Secs. 1 and 4 amend PD 823 Secs. 1 and 10, which are not placed. PD 849 and PD 850 share 1975-12-16 and touch different articles (270 and 272 against Books I to V), so the replay order (date, then id) does not matter.",
    "Amending PD 823: foreign assistance, trade union activities and penalties (Arts. 270 and 272)", None)
at = ids.index("pd850")
laws[at:at] = [pd823, pd835, pd849]
for law in laws:
    if law["id"] == "bp130":
        law["changes"] = [c for c in law["changes"] if c["article"] != "272"] + [{"article": "272", "action": "amend"}]
        law["evidence"] = law["evidence"].split(" labor-edits-b: Sec. 16")[0]
        if True:
            law["evidence"] = law["evidence"].rstrip() + " labor-edits-b: Sec. 16 repeals paragraph (b) of Art. 273 (id 272), the deportation paragraph (PD 823 Sec. 9); the penalties paragraphs (PD 823 Sec. 11 as PD 849 amended it) stay, so 272 is an amend. The repeal of Art. 266 (improved offer balloting, id 265) is still not listed: no listed law creates 265."
    if law["id"] == "bp227":
        for c in law["changes"]:
            if c["article"] == "272":
                c["action"] = "amend"
data["laws"] = laws
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(len(laws), "laws")
