"""`lake exe dump` prints the hand-written stub in the contract's JSON shape."""

import json
import subprocess

from conftest import ROOT

EXPECTED = {
    "articles": [
        {
            "heading": "Circumstances which exempt from criminal liability.",
            "id": "12",
            "text": (
                "The following are exempt from criminal liability:\n"
                "1. An imbecile or an insane person.\n"
                "2. A person fifteen years of age or under."
            ),
        },
        {
            "heading": "Rape: when and how committed.",
            "id": "266-A",
            "text": '"Rape" is committed by a man who shall have carnal knowledge of a woman.',
        },
        {"heading": "Rape.", "id": "335", "text": None},
    ],
    "date": "2026-01-01",
}


def run_dump(*args):
    return subprocess.run(
        ["lake", "exe", "dump", *args], cwd=ROOT, capture_output=True, text=True
    )


def test_dump_stub_at_date():
    subprocess.run(["lake", "build", "PhLawTest.Stub", "dump"], cwd=ROOT, check=True, capture_output=True)
    result = run_dump("stub", "--at", "2026-01-01")
    assert result.returncode == 0, result.stderr
    assert result.stdout == json.dumps(EXPECTED, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def test_dump_rejects_missing_date():
    result = run_dump("stub")
    assert result.returncode == 1
    assert "--at" in result.stderr
