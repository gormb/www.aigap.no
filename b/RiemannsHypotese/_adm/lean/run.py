# -*- coding: utf-8 -*-
"""Execute the Lean demo and record the real output.

    python lean/run.py

Finds the Lean toolchain (matching lean-toolchain: v4.35.0) via $LEAN, elan, or PATH,
runs `lean --version` and `lean demo.lean`, and writes lean/transcript.txt — the
execution record that ingest.py puts into the book. Nothing here is synthesised: if Lean
is missing, the script says so and leaves the previous transcript untouched.
"""
import glob
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(os.path.dirname(HERE))
DEMO = os.path.join(HERE, "demo.lean")
OUT = os.path.join(HERE, "transcript.txt")
TOOLCHAIN = "v4.35.0"


def find_lean():
    if os.environ.get("LEAN") and os.path.isfile(os.environ["LEAN"]):
        return os.environ["LEAN"]
    cands = [shutil.which("lean")]
    home = os.path.expanduser("~")
    cands += glob.glob(os.path.join(home, ".elan", "bin", "lean*"))
    cands += glob.glob(os.path.join(home, ".elan", "toolchains", "*", "bin", "lean*"))
    for c in cands:
        if c and os.path.isfile(c) and not c.endswith(".exe.ps1"):
            return c
    return None


def main():
    lean = find_lean()
    if not lean:
        sys.exit("lean/run.py: fant ikke Lean (sett LEAN=<sti til lean>)")
    ver = subprocess.run([lean, "--version"], capture_output=True, text=True)
    run = subprocess.run([lean, "demo.lean"], cwd=HERE, capture_output=True, text=True)
    out = (run.stdout + run.stderr).strip("\n")

    axioms = sorted(set(re.findall(r"\[([^\]]+)\]", out)))
    sorry = "sorryAx" in out
    lines = [
        "# Lean execution record",
        f"# toolchain requested: {TOOLCHAIN}",
        "",
        "$ lean --version",
        ver.stdout.strip() or ver.stderr.strip(),
        "",
        "$ lean demo.lean",
        out,
        "",
        "# ------------------------------------------------------------------",
        f"# see /print axioms above. sorryAx present: {sorry}",
        f"# axioms surfaced: {'; '.join(axioms) if axioms else '(none)'}",
    ]
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"lean/run.py: {os.path.basename(lean)} · {ver.stdout.strip()[:48]}")
    print(f"             -> {OUT} ({len(lines)} lines; sorryAx={sorry})")
    if run.returncode not in (0, 1):      # 1 is expected: the file intentionally uses sorry
        print(f"             ADVARSEL: lean returncode {run.returncode}")


if __name__ == "__main__":
    main()
