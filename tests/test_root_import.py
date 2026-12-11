"""`import PhLaw` must work, because the lean-text-api contract shows it."""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_root_modules_import(tmp_path):
    # Build first, so the root modules have .olean files to import.
    subprocess.run(["lake", "build"], cwd=ROOT, check=True, capture_output=True)
    probe = tmp_path / "Probe.lean"
    probe.write_text("import PhLaw\nimport PhLawTest\n")
    result = subprocess.run(
        ["lake", "env", "lean", str(probe)], cwd=ROOT, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout + result.stderr
