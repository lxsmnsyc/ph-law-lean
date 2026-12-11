"""Time each spike/gen file with `/usr/bin/time -p lake env lean`.

Usage: python3 spike/run.py [glob] [--runs N] [--timeout S]

Prints one line per file: name, best real seconds, best user+sys seconds, and
the first line of any Lean output (an error means the case failed).
"""

from __future__ import annotations

from pathlib import Path
import os
import signal
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CPU: dict[str, float] = {}


def time_one(path: Path, timeout: float) -> tuple[float | None, str]:
    # Own process group, so a timeout also kills the `lean` child of `lake`.
    p = subprocess.Popen(
        ["/usr/bin/time", "-p", "lake", "env", "lean", str(path)],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        stdout, stderr = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        return None, f"timeout after {timeout:.0f} s"
    real = None
    cpu = 0.0
    for line in stderr.splitlines():
        if line.startswith("real "):
            real = float(line.split()[1])
        if line.startswith(("user ", "sys ")):
            cpu += float(line.split()[1])
    CPU[path.stem] = min(CPU.get(path.stem, cpu), cpu)
    out = (stdout.strip().splitlines() or [""])[0][:160]
    if p.returncode != 0 and not out:
        out = f"exit {p.returncode}: {stderr.strip().splitlines()[0][:160]}"
    return real, out


def main() -> None:
    args = sys.argv[1:]
    pattern = "*.lean"
    runs = 1
    timeout = 600.0
    i = 0
    while i < len(args):
        if args[i] == "--runs":
            runs = int(args[i + 1])
            i += 2
        elif args[i] == "--timeout":
            timeout = float(args[i + 1])
            i += 2
        else:
            pattern = args[i]
            i += 1
    for path in sorted((HERE / "gen").glob(pattern)):
        best = None
        out = ""
        for _ in range(runs):
            real, out = time_one(path, timeout)
            if real is None:
                break
            best = real if best is None else min(best, real)
        shown = "-" if best is None else f"{best:.2f}"
        cpu = CPU.get(path.stem)
        cpu_s = "-" if cpu is None else f"{cpu:.2f}"
        print(f"{path.stem:28} real {shown:>8}  cpu {cpu_s:>8}  {out}", flush=True)


if __name__ == "__main__":
    main()
