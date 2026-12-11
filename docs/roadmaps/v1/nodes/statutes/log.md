# Log: statutes

- Fetched six Lawphil pages with `tools/statutes.py fetch`. All returned 200. Pages are stored under `data/<id>/sources/` with SHA-256 in `data/<id>/source.json`.
- Lawphil adds a `<cite>` watermark inside some paragraphs. The parser drops it.
- RA 9346 Sec. 3 names "Act No. 4180" as the Indeterminate Sentence Law. The Act is No. 4103. Left as printed. Candidate finding.
- RA 10630 Sec. 12 (Mandatory Registry) is a standalone section of RA 10630 and does not say it amends RA 9344. It is not in the RA 9344 section list.
- RA 10630 Sec. 1 changes the title of RA 9344. The title is not a section and is not stored.
- Original RA 9344 had OCR slips in Sec. 4 and Sec. 51 (item letters `(e)`, `(I)`, `(0)`, `With-the`, a paragraph split in Sec. 51). Five corrections are listed in `source.json`.
- Generated `.lean` files went to the scratchpad, not to `PhLaw/`, because `PhLaw.Kernel` does not exist on this branch yet.
- Fast check on this branch: `lake build` passes, `uv run pytest -q` passes with the five Lean round-trip tests skipped.
