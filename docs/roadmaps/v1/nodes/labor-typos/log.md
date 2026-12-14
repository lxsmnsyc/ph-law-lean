# labor-typos log

- Compared the base text word by word (difflib) with legaldex, Lawphil's consolidated page, Chan Robles' consolidated page (new: `chanrobles-pd442.html`, fetched with `survey.py labor fetch`), and for PD 570-A text the Lawphil and Chan Robles pages. Also read the University of Minnesota Human Rights Library PDF (hrlibrary.law.umn.edu, text layer read with `tools/pdftxt.swift`). It is not saved: it is a PDF and the tests read pages as html. It was used only to check findings.
- Rule used: a correction is a non-word or an evident one-letter slip that two other copies print the same way, with the corrected words found in both. Plurals, spelling (Muntinglupa, Maunday), modern wording ("insure"/"ensure") and consolidated-copy editing are not typos. PD 570-A words where Lawphil and Chan Robles differ from E-Library as a whole word ("on"/"or retained", "not"/"nor", "sum"/"item", "Non"/"No") were not corrected: they may be the Act's words.
- Official Gazette and ILO NATLEX return 403; not retried.
- `tests/test_labor_base.py` counted 17 corrections; now 35.
