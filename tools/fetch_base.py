"""Fetch the 1930 text of Act No. 3815 from Lawphil and record its SHA-256."""

import hashlib
import pathlib
import urllib.request

URL = "https://lawphil.net/statutes/acts/act1930/act_3815_1930.html"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data/rpc/sources/act3815.html"
SHA = ROOT / "data/rpc/sources/act3815.html.sha256"


def main() -> None:
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = resp.read()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(body)
    digest = hashlib.sha256(body).hexdigest()
    SHA.write_text(f"{digest}  act3815.html\n", encoding="utf-8")
    print(digest)


if __name__ == "__main__":
    main()
