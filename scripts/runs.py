# /// script
# requires-python = ">=3.11"
# ///
"""Check agent observability records and count their recommendations.

Records live at data/runs/<process>/<date>-<target>.toml. data/runs/README.md is the spec.

Usage:
    uv run scripts/runs.py check [FILE ...]   check records (all of them by default); exit 1 on a problem
    uv run scripts/runs.py summary PROCESS    count a process's recommendations by outcome and area
"""
from __future__ import annotations

import re
import subprocess
import sys
import tomllib
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "data/runs"

RUN_FIELDS = ("at", "process", "version", "model", "operator", "target")
REC_REQUIRED = ("what", "area", "outcome")
REC_OPTIONAL = ("why", "commit")
AREAS = ("skill", "code", "data")
OUTCOMES = ("acted", "declined", "open")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SHA = re.compile(r"^[0-9a-f]{7,40}$")


def records() -> list[Path]:
    return sorted(p for p in RUNS.glob("*/*.toml"))


def commit_exists(sha: str, cache: dict[str, bool]) -> bool:
    if sha not in cache:
        r = subprocess.run(
            ["git", "-C", str(ROOT), "cat-file", "-e", f"{sha}^{{commit}}"],
            capture_output=True, check=False,
        )
        cache[sha] = r.returncode == 0
    return cache[sha]


def check_file(path: Path, cache: dict[str, bool]) -> list[str]:
    problems: list[str] = []
    try:
        data = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError as e:
        return [f"not valid TOML: {e}"]

    extra = set(data) - {"run", "rec"}
    if extra:
        problems.append(f"unknown top-level keys: {', '.join(sorted(extra))}")

    run = data.get("run")
    if not isinstance(run, dict):
        problems.append("no `run` table")
        run = {}
    for f in RUN_FIELDS:
        if f not in run:
            problems.append(f"run.{f} is missing")
    extra = set(run) - set(RUN_FIELDS)
    if extra:
        problems.append(f"run has unknown fields: {', '.join(sorted(extra))}")

    at = run.get("at")
    if "at" in run and not isinstance(at, datetime):
        problems.append("run.at is not a TOML date-time")
    for f in ("process", "target"):
        v = run.get(f)
        if v is not None and not (isinstance(v, str) and SLUG.match(v)):
            problems.append(f"run.{f} is not a slug: {v!r}")
    for f in ("model", "operator"):
        v = run.get(f)
        if v is not None and not (isinstance(v, str) and v.strip()):
            problems.append(f"run.{f} is empty")
    version = run.get("version")
    if version is not None:
        if not (isinstance(version, str) and SHA.match(version)):
            problems.append(f"run.version is not a commit id: {version!r}")
        elif not commit_exists(version, cache):
            problems.append(f"run.version {version} is not a commit in this repo")

    # The path must agree with the record: data/runs/<process>/<date>-<target>[-n].toml
    if path.resolve().parent.parent == RUNS.resolve():
        process, target = run.get("process"), run.get("target")
        if isinstance(process, str) and path.parent.name != process:
            problems.append(f"folder {path.parent.name}/ doesn't match run.process {process!r}")
        if isinstance(at, datetime) and isinstance(target, str):
            stem = re.compile(rf"^{at:%Y-%m-%d}-{re.escape(target)}(?:-[2-9]|-[1-9][0-9]+)?$")
            if not stem.match(path.stem):
                problems.append(f"file name should be {at:%Y-%m-%d}-{target}.toml (or with -2, -3…)")

    recs = data.get("rec", [])
    if not isinstance(recs, list):
        return [*problems, "`rec` is not a list"]
    for i, rec in enumerate(recs, 1):
        where = f"rec {i}"
        if not isinstance(rec, dict):
            problems.append(f"{where} is not a table")
            continue
        for f in REC_REQUIRED:
            if not (isinstance(rec.get(f), str) and rec[f].strip()):
                problems.append(f"{where}: `{f}` is missing or empty")
        extra = set(rec) - set(REC_REQUIRED) - set(REC_OPTIONAL)
        if extra:
            problems.append(f"{where}: unknown fields: {', '.join(sorted(extra))}")
        if "area" in rec and rec["area"] not in AREAS:
            problems.append(f"{where}: area {rec['area']!r} isn't one of {', '.join(AREAS)}")
        outcome = rec.get("outcome")
        if outcome is not None and outcome not in OUTCOMES:
            problems.append(f"{where}: outcome {outcome!r} isn't one of {', '.join(OUTCOMES)}")
        commit = rec.get("commit")
        if outcome == "acted":
            if commit is None:
                problems.append(f"{where}: an acted line needs a commit")
            elif not (isinstance(commit, str) and SHA.match(commit)):
                problems.append(f"{where}: commit is not a commit id: {commit!r}")
            elif not commit_exists(commit, cache):
                problems.append(f"{where}: commit {commit} is not a commit in this repo")
        elif commit is not None:
            problems.append(f"{where}: only an acted line has a commit")
    return problems


def cmd_check(files: list[str]) -> int:
    paths = [Path(f) for f in files] if files else records()
    cache: dict[str, bool] = {}
    bad = 0
    for p in paths:
        problems = check_file(p, cache)
        if problems:
            bad += 1
            print(p.resolve().relative_to(ROOT) if p.resolve().is_relative_to(ROOT) else p)
            for msg in problems:
                print(f"  {msg}")
    print(f"{len(paths)} records, {bad} with problems")
    return 1 if bad else 0


def cmd_summary(process: str) -> int:
    paths = sorted((RUNS / process).glob("*.toml"))
    if not paths:
        print(f"no records for {process!r} in data/runs/{process}/")
        return 1
    counts: Counter[tuple[str, str]] = Counter()
    for p in paths:
        for rec in tomllib.loads(p.read_text()).get("rec", []):
            counts[(rec.get("area", "?"), rec.get("outcome", "?"))] += 1
    total = sum(counts.values())
    print(f"{process}: {len(paths)} runs, {total} recommendations\n")
    print(f"{'area':<8}" + "".join(f"{o:>10}" for o in OUTCOMES) + f"{'total':>10}")
    for area in AREAS:
        row = [counts[(area, o)] for o in OUTCOMES]
        print(f"{area:<8}" + "".join(f"{n:>10}" for n in row) + f"{sum(row):>10}")
    row = [sum(counts[(a, o)] for a in AREAS) for o in OUTCOMES]
    print(f"{'all':<8}" + "".join(f"{n:>10}" for n in row) + f"{sum(row):>10}")
    decided = row[0] + row[1]
    if decided:
        print(f"\nacted on {row[0]} of {decided} decided recommendations ({row[0] / decided:.0%})")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if args[:1] == ["check"]:
        return cmd_check(args[1:])
    if args[:1] == ["summary"] and len(args) == 2:
        return cmd_summary(args[1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
