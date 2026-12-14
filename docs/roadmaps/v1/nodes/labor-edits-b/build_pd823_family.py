"""Write data/labor/edits/pd823.json (Art. 272 part), pd835.json and pd849.json, and bp130's Art. 272 edit.

PD 823 Secs. 9 and 11 are Art. 272 (Penalties); PD 835 and PD 849 amend Secs. 8 and 11 of PD 823, so they replace
Art. 270 (Sec. 8) and Art. 272 (Sec. 11). Run from the repo root: python3 -I docs/roadmaps/v1/nodes/labor-edits-b/build_pd823_family.py
Line numbers are those of `lines(name)` in labor-edits-a/build_edits.py (the walker dump of the saved page).
"""

import importlib.util
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tools"))
spec = importlib.util.spec_from_file_location("ba", ROOT / "docs/roadmaps/v1/nodes/labor-edits-a/build_edits.py")
ba = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ba)
OUT = ROOT / "data/labor/edits"


def para(name, i, head=None):
    t = ba.unquote(ba.lines(name)[i])
    if head:
        m = re.match(head, t)
        assert m, (name, i, t[:40])
        t = t[m.end():]
    return t


def write(law, edits):
    (OUT / f"{law}.json").write_text(json.dumps({"law": law, "edits": edits}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# PD 823: Art. 272 holds Sec. 11 (two paragraphs), then Sec. 9
d = json.loads((OUT / "pd823.json").read_text(encoding="utf-8"))
deport = para("pd823", 18, r"Section 9\. ")
sec11 = [para("pd823", 20, r"Section 11\. "), para("pd823", 21)]
for e in d["edits"]:
    if e["article"] == "272":
        e["text"] = "\n".join(sec11 + [deport])
        e["note"] = ("Secs. 11 and 9. Art. 272 (Penalties) holds the decree's penalties (Sec. 11) and, as in Lawphil's consolidated text, "
                     "the deportation of foreigners (Sec. 9, its paragraph (b)). The decree prints no article number or heading; "
                     "they are the consolidated text's.")
(OUT / "pd823.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# PD 835: Sec. 2 replaces Sec. 8 (Art. 270), Sec. 3 replaces Sec. 11 (Art. 272)
write("pd835", [
    {"op": "replace", "article": "270",
     "text": "\n".join([para("pd835", 10, r"Sec\. 8\. "), para("pd835", 11), para("pd835", 12), para("pd835", 13)]),
     "note": "Sec. 2 amends Sec. 8 of PD 823 (Art. 270)."},
    {"op": "replace", "article": "272",
     "text": "\n".join([para("pd835", 15, r"Sec\. 11\. "), para("pd835", 16), deport]),
     "note": "Sec. 3 amends Sec. 11 of PD 823 (the penalties of Art. 272); Sec. 9 (deportation) stays."},
])

# PD 849: Sec. 2 replaces Sec. 8 again and Sec. 3 defines trade union activities (both Art. 270); Sec. 5 replaces Sec. 11
defn = [para("pd849", 16, r"Section 3\. ")] + [para("pd849", k) for k in range(17, 23)]
write("pd849", [
    {"op": "replace", "article": "270",
     "text": "\n".join([para("pd849", 13, r"Sec\. 8\. ")] + defn + [para("pd849", 14), para("pd849", 15)]),
     "note": "Sec. 2 amends Sec. 8 of PD 823 (Art. 270); Sec. 3 defines trade union activities and is placed after the first paragraph, as Lawphil's consolidated text does."},
    {"op": "replace", "article": "272",
     "text": "\n".join([para("pd849", 26), para("pd849", 27), deport]),
     "note": "Sec. 5 amends Sec. 11 of PD 823 (the penalties of Art. 272); Sec. 9 (deportation) stays."},
])

# BP 130 Sec. 16 repeals paragraph (b) of Art. 273 (id 272): the penalties paragraphs stay
p = OUT / "bp130.json"
d = json.loads(p.read_text(encoding="utf-8"))
for e in d["edits"]:
    if e["article"] == "272":
        e.clear()
        e.update({"op": "replace", "article": "272", "text": "\n".join([para("pd849", 26), para("pd849", 27)]),
                  "note": "Sec. 16 repeals paragraph (b) of Art. 273 (id 272, deportation, PD 823 Sec. 9); the penalties paragraphs stay as PD 849 left them."})
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
