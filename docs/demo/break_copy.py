#!/usr/bin/env python3
"""Used by docs/demo/demo.json. Copies the repo to a temp dir, applies one
deliberate break, runs a real check there, and returns its exit code.
The working tree is never modified.

    python docs/demo/break_copy.py poam      # POA&M row citing a control the SSP does not have
    python docs/demo/break_copy.py stale     # edit data/controls.json without regenerating
    python docs/demo/break_copy.py anchor    # rename a heading so an existing #anchor breaks
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROW = ("POAM-016,Demo row that cites a control the plan does not contain,Demo,AC-99,"
       "Demo,Low,2026-12-07,M1 2027-01-31: none,2027-01-31,Open,System Owner,None,\n")


def main() -> int:
    kind = sys.argv[1]
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / "pkg"
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))
        if kind == "poam":
            with open(dst / "poam" / "POAM.csv", "a", encoding="utf-8", newline="") as fh:
                fh.write(ROW)
            cmd = ["tools/check_links.py" if False else "tools/check_consistency.py"]
        elif kind == "anchor":
            p = dst / "ssp" / "SSP.md"
            p.write_text(p.read_text(encoding="utf-8").replace(
                "### AC-6 Least Privilege", "### AC-6 Least-Privilege (renamed)", 1), encoding="utf-8", newline="\n")
            cmd = ["tools/check_links.py"]
        else:
            p = dst / "data" / "controls.json"
            p.write_text(p.read_text(encoding="utf-8").replace(
                '"outcome": "To be executed"', '"outcome": "Satisfied"', 1), encoding="utf-8", newline="\n")
            cmd = ["tools/verify.py"]
        return subprocess.run([sys.executable, *cmd], cwd=dst).returncode


if __name__ == "__main__":
    raise SystemExit(main())
