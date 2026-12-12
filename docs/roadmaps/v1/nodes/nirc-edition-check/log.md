# Log: nirc-edition-check

- BIR page `https://www.bir.gov.ph/tax-code` still loads its text from an API in the browser; the fetched HTML holds none. Did not call the API.
- Found the AAC Edition (Alcala Abellar Chan & Co., CPAs): 256-page PDF, free, "current to 1 August 2026", at `https://www.aaccocpas.com/National-Internal-Revenue-Code-of-1997-AAC-Edition.pdf`. One download. It is a private firm's compilation, not official.
- Text layer with `tools/pdftxt.swift`. Footnotes are numbered 1 to 443 through the whole book; marks are glued to words. Parser reads them in order.
- Replaced the 2022 FAOLEX comparison (files removed; they stay in git history).
- 194 sections differ. Rule causes as before; a run of ours that no saved page prints needs a decision in `causes.json`.
- Data slips found but not fixed (rule R1 needs a second copy): see `outcome.md`.
