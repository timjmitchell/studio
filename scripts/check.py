# /// script
# requires-python = ">=3.11"
# ///
"""Run every check that doesn't need the studio running.

The same command runs in development and on every pull request
(.github/workflows/check.yml). Checks that need the studio running (the UA engine, Logic,
MIDI gear) aren't here: Tim or an agent runs them on demand, and puts their results in the
pull request description.

Usage:
    uv run scripts/check.py           run every check; exit 1 if any fails
    uv run scripts/check.py --list    list the checks without running them

To add a check, add a line to CHECKS. A check that reads a path that exists only on the studio
Mac skips that part when the CI environment variable is set, and says so in its output.
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Pinned so the rule set is the same here and in CI. ruff.toml chooses the rules.
RUFF = "ruff@0.17.7"

CHECKS: list[tuple[str, list[str]]] = [
    ("ruff", ["uvx", RUFF, "check", "."]),
    ("inventory", ["uv", "run", "scripts/inventory.py", "check"]),
    ("vocab", ["uv", "run", "scripts/vocab.py", "check"]),
    ("runs", ["uv", "run", "scripts/runs.py", "check"]),
    ("theory", ["uv", "run", "scripts/check_theory.py"]),
    # Phase 1 adds the catalog checks here.
]


def main() -> int:
    if sys.argv[1:] == ["--list"]:
        for name, cmd in CHECKS:
            print(f"{name:<10} {' '.join(cmd)}")
        return 0
    if sys.argv[1:]:
        print(__doc__)
        return 2

    failed = []
    for name, cmd in CHECKS:
        print(f"── {name}: {' '.join(cmd)}", flush=True)
        start = time.monotonic()
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
        took = time.monotonic() - start
        if r.returncode == 0:
            # Passing checks print only their last line, so failures stand out.
            last = (r.stdout.strip().splitlines() or [""])[-1]
            print(f"   ok ({took:.1f}s) {last}")
        else:
            failed.append(name)
            print(f"   FAILED ({took:.1f}s, exit {r.returncode})")
            for line in (r.stdout + r.stderr).rstrip().splitlines():
                print(f"   {line}")
    print()
    if failed:
        print(f"{len(failed)} of {len(CHECKS)} checks failed: {', '.join(failed)}")
        return 1
    print(f"all {len(CHECKS)} checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
