# /// script
# requires-python = ">=3.11"
# ///
"""Check agent observability records, measure their tokens, and summarize them.

Records live at data/runs/<process>/<date>-<target>.toml. data/runs/README.md is the spec.
Token figures come from Claude Code's session transcripts (~/.claude/projects/*/<session>.jsonl),
which exist only on the machine that ran the session.

Usage:
    uv run scripts/runs.py check [FILE ...]   check records (all by default); exit 1 on a problem
    uv run scripts/runs.py session            print the id of this repo's most recent session
    uv run scripts/runs.py turns [SESSION]    list a session's requests, numbered, to pick spans
    uv run scripts/runs.py tokens FILE        fill in a record's tokens from its session transcript
    uv run scripts/runs.py summary PROCESS    findings, recommendations and tokens across a process
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tomllib
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "data/runs"
PROJECTS = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")).expanduser() / "projects"

RUN_REQUIRED = ("at", "process", "version", "model", "operator", "target", "result", "session", "turns", "tokens")
RUN_OPTIONAL = ()
FINDING_REQUIRED = ("id", "step", "expected", "happened", "gap", "noticed_by")
FINDING_OPTIONAL = ("turns", "tokens")
REC_REQUIRED = ("what", "area", "outcome")
REC_OPTIONAL = ("why", "commit", "from")
TOKEN_KEYS = ("input", "cache_write", "cache_read", "output", "requests")

RESULTS = ("met", "partly", "not-met")
GAPS = ("off-path", "path-failed", "no-path")
NOTICED = ("agent", "operator")
AREAS = ("skill", "code", "data")
OUTCOMES = ("acted", "declined", "open")

SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SHA = re.compile(r"^[0-9a-f]{7,40}$")
SESSION_ID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
FINDING_ID = re.compile(r"^f[1-9][0-9]*$")
# Blocks the harness adds to a user message; what the operator typed or pasted stays.
HARNESS = re.compile(r"<(system-reminder|browser_instruction|ide_opened_file|ide_selection|command-[a-z]+|local-command-[a-z]+)>.*?</\1>", re.S)


# ── Transcripts ─────────────────────────────────────────────────────────────────────────────

def repo_root() -> str:
    """The main checkout's path, so sessions run in any worktree count as this repo's."""
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                       capture_output=True, text=True, check=False)
    return str(Path(r.stdout.strip()).parent) if r.returncode == 0 else str(ROOT)


def transcript(session: str) -> Path | None:
    hits = sorted(PROJECTS.glob(f"*/{session}.jsonl"))
    return hits[0] if hits else None


def session_cwd(path: Path) -> str | None:
    with path.open() as f:
        for line in f:
            cwd = json.loads(line).get("cwd")
            if cwd:
                return cwd
    return None


def latest_session() -> str | None:
    root = repo_root()
    for p in sorted(PROJECTS.glob("*/*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True):
        cwd = session_cwd(p)
        if cwd and (cwd == root or cwd.startswith(root + "/")):
            return p.stem
    return None


def parse_ts(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def tool_label(block: dict) -> str:
    """A tool call as a short label: its name, and what it was for where that's easy to read."""
    name, args = block.get("name", "?"), block.get("input") or {}
    what = args.get("description") or args.get("file_path") or args.get("skill") or ""
    if args.get("file_path"):
        what = Path(what).name
    return f"{name}: {what[:60]}" if what else name


def requests(path: Path) -> list[dict]:
    """One entry per API request, in order: time, usage, tool calls. Usage repeats on every
    line of a request, so lines are merged by request id."""
    out: dict[str, dict] = {}
    with path.open() as f:
        for line in f:
            d = json.loads(line)
            msg = d.get("message")
            if d.get("type") != "assistant" or not isinstance(msg, dict) or not msg.get("usage"):
                continue
            rid = d.get("requestId") or d.get("uuid")
            r = out.setdefault(rid, {"at": parse_ts(d["timestamp"]), "usage": msg["usage"], "tools": []})
            for b in msg.get("content") or []:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    r["tools"].append(tool_label(b))
    return list(out.values())


def prompts(path: Path) -> list[tuple[datetime, str]]:
    """Messages the operator typed, with their times."""
    out = []
    with path.open() as f:
        for line in f:
            d = json.loads(line)
            msg = d.get("message")
            if d.get("type") == "queue-operation" and d.get("operation") == "enqueue":
                c = d.get("content") or ""   # a message sent while the agent was working
            elif d.get("type") == "user" and isinstance(msg, dict) and not d.get("isSidechain"):
                c = msg.get("content")
            else:
                continue
            text = c if isinstance(c, str) else " ".join(
                b.get("text", "") for b in c or [] if isinstance(b, dict) and b.get("type") == "text")
            text = HARNESS.sub(" ", text)
            text = re.sub(r"<[^>]+>", " ", text).strip()
            if text:
                out.append((parse_ts(d["timestamp"]), " ".join(text.split())))
    return out


def subagent_requests(path: Path) -> list[dict]:
    reqs = []
    for p in sorted((path.parent / path.stem / "subagents").glob("*.jsonl")):
        reqs += requests(p)
    return reqs


def total(reqs: list[dict]) -> dict[str, int]:
    def s(k):
        return sum(r["usage"].get(k, 0) or 0 for r in reqs)
    return {"input": s("input_tokens"), "cache_write": s("cache_creation_input_tokens"),
            "cache_read": s("cache_read_input_tokens"), "output": s("output_tokens"), "requests": len(reqs)}


def span(main: list[dict], subs: list[dict], turns: list[int] | None) -> dict[str, int]:
    """Tokens for requests first..last (1-based, inclusive) of the main transcript, plus subagent
    requests made between the first request and the one after the last."""
    if not turns:
        return total(main + subs)
    a, b = turns
    picked = main[a - 1:b]
    start = main[a - 1]["at"]
    end = main[b]["at"] if b < len(main) else None
    picked += [r for r in subs if r["at"] >= start and (end is None or r["at"] < end)]
    return total(picked)


# ── Checking ────────────────────────────────────────────────────────────────────────────────

def records() -> list[Path]:
    return sorted(RUNS.glob("*/*.toml"))


def commit_exists(sha: str, cache: dict[str, bool]) -> bool:
    if sha not in cache:
        r = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", f"{sha}^{{commit}}"],
                           capture_output=True, check=False)
        cache[sha] = r.returncode == 0
    return cache[sha]


def nonempty(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


def check_turns(v, where: str, problems: list[str], n: int | None) -> bool:
    if not (isinstance(v, list) and len(v) == 2 and all(isinstance(x, int) and x >= 1 for x in v) and v[0] <= v[1]):
        problems.append(f"{where}: turns must be [first, last], counting from 1")
        return False
    if n is not None and v[1] > n:
        problems.append(f"{where}: turns go past the session's {n} requests")
        return False
    return True


def check_tokens(v, where: str, problems: list[str]) -> None:
    if not (isinstance(v, dict) and set(v) == set(TOKEN_KEYS) and all(isinstance(x, int) and x >= 0 for x in v.values())):
        problems.append(f"{where}: tokens must be {{ {', '.join(TOKEN_KEYS)} }}, as whole numbers. "
                        "Run `uv run scripts/runs.py tokens FILE`")


def check_fields(table: dict, required, optional, where: str, problems: list[str]) -> None:
    for f in required:
        if f not in table:
            problems.append(f"{where}: `{f}` is missing")
    extra = set(table) - set(required) - set(optional)
    if extra:
        problems.append(f"{where}: unknown fields: {', '.join(sorted(extra))}")


def check_file(path: Path, cache: dict[str, bool], notes: set[str]) -> list[str]:
    problems: list[str] = []
    try:
        data = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError as e:
        return [f"not valid TOML: {e}"]
    extra = set(data) - {"run", "finding", "rec"}
    if extra:
        problems.append(f"unknown top-level keys: {', '.join(sorted(extra))}")

    run = data.get("run")
    if not isinstance(run, dict):
        return [*problems, "no `run` table"]
    check_fields(run, RUN_REQUIRED, RUN_OPTIONAL, "run", problems)

    at = run.get("at")
    if "at" in run and not isinstance(at, datetime):
        problems.append("run: `at` is not a TOML date-time")
    for f in ("process", "target"):
        if f in run and not (isinstance(run[f], str) and SLUG.match(run[f])):
            problems.append(f"run: `{f}` is not a slug: {run[f]!r}")
    for f in ("model", "operator"):
        if f in run and not nonempty(run[f]):
            problems.append(f"run: `{f}` is empty")
    if "result" in run and run["result"] not in RESULTS:
        problems.append(f"run: result {run['result']!r} isn't one of {', '.join(RESULTS)}")
    version = run.get("version")
    if version is not None:
        if not (isinstance(version, str) and SHA.match(version)):
            problems.append(f"run: version is not a commit id: {version!r}")
        elif not commit_exists(version, cache):
            problems.append(f"run: version {version} is not a commit in this repo")
    session = run.get("session")
    if session is not None and not (isinstance(session, str) and SESSION_ID.match(session)):
        problems.append(f"run: session is not a session id: {session!r}")
        session = None
    if "tokens" in run:
        check_tokens(run["tokens"], "run", problems)

    # The transcript, when this machine has it, gives the request count and the true figures.
    main = subs = None
    tpath = transcript(session) if session else None
    if tpath:
        main, subs = requests(tpath), subagent_requests(tpath)
    elif session:
        notes.add("transcripts aren't on this machine, so token figures weren't compared with them")
    n = len(main) if main is not None else None
    run_turns = run.get("turns")
    if run_turns is not None and not check_turns(run_turns, "run", problems, n):
        run_turns = None
    if main is not None and isinstance(run.get("tokens"), dict) and run["tokens"] != span(main, subs, run_turns):
        problems.append("run: tokens don't match the transcript. Run `uv run scripts/runs.py tokens FILE`")

    # The path must agree with the record: data/runs/<process>/<date>-<target>[-n].toml
    if path.resolve().parent.parent == RUNS.resolve():
        process, target = run.get("process"), run.get("target")
        if isinstance(process, str) and path.parent.name != process:
            problems.append(f"folder {path.parent.name}/ doesn't match run.process {process!r}")
        if isinstance(at, datetime) and isinstance(target, str):
            stem = re.compile(rf"^{at:%Y-%m-%d}-{re.escape(target)}(?:-[2-9]|-[1-9][0-9]+)?$")
            if not stem.match(path.stem):
                problems.append(f"file name should be {at:%Y-%m-%d}-{target}.toml (or with -2, -3…)")

    findings = data.get("finding", [])
    ids: set[str] = set()
    if not isinstance(findings, list):
        problems.append("`finding` is not a list")
        findings = []
    for i, f in enumerate(findings, 1):
        where = f"finding {i}"
        if not isinstance(f, dict):
            problems.append(f"{where} is not a table")
            continue
        check_fields(f, FINDING_REQUIRED, FINDING_OPTIONAL, where, problems)
        fid = f.get("id")
        if fid is not None:
            if not (isinstance(fid, str) and FINDING_ID.match(fid)):
                problems.append(f"{where}: id should be f1, f2…: {fid!r}")
            elif fid in ids:
                problems.append(f"{where}: id {fid} is used twice")
            ids.add(fid)
        for k in ("step", "expected", "happened"):
            if k in f and not nonempty(f[k]):
                problems.append(f"{where}: `{k}` is empty")
        if "gap" in f and f["gap"] not in GAPS:
            problems.append(f"{where}: gap {f['gap']!r} isn't one of {', '.join(GAPS)}")
        if "noticed_by" in f and f["noticed_by"] not in NOTICED:
            problems.append(f"{where}: noticed_by {f['noticed_by']!r} isn't one of {', '.join(NOTICED)}")
        ok_turns = "turns" in f and check_turns(f["turns"], where, problems, n)
        if "tokens" in f:
            if "turns" not in f:
                problems.append(f"{where}: tokens need turns")
            check_tokens(f["tokens"], where, problems)
            if main is not None and ok_turns and f["tokens"] != span(main, subs, f["turns"]):
                problems.append(f"{where}: tokens don't match the transcript. Run `uv run scripts/runs.py tokens FILE`")
        elif ok_turns:
            problems.append(f"{where}: has turns but no tokens. Run `uv run scripts/runs.py tokens FILE`")

    recs = data.get("rec", [])
    if not isinstance(recs, list):
        return [*problems, "`rec` is not a list"]
    for i, rec in enumerate(recs, 1):
        where = f"rec {i}"
        if not isinstance(rec, dict):
            problems.append(f"{where} is not a table")
            continue
        check_fields(rec, REC_REQUIRED, REC_OPTIONAL, where, problems)
        for k in REC_REQUIRED:
            if k in rec and not nonempty(rec[k]):
                problems.append(f"{where}: `{k}` is empty")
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
        src = rec.get("from")
        if src is not None:
            if not (isinstance(src, list) and src and all(isinstance(x, str) for x in src)):
                problems.append(f"{where}: `from` must be a list of finding ids")
            else:
                for x in src:
                    if x not in ids:
                        problems.append(f"{where}: `from` names {x}, which isn't a finding")
    return problems


def cmd_check(files: list[str]) -> int:
    paths = [Path(f) for f in files] if files else records()
    cache: dict[str, bool] = {}
    notes: set[str] = set()
    bad = 0
    for p in paths:
        problems = check_file(p, cache, notes)
        if problems:
            bad += 1
            print(p.resolve().relative_to(ROOT) if p.resolve().is_relative_to(ROOT) else p)
            for msg in problems:
                print(f"  {msg}")
    for note in sorted(notes):
        print(f"note: {note}")
    print(f"{len(paths)} records, {bad} with problems")
    return 1 if bad else 0


# ── Session commands ────────────────────────────────────────────────────────────────────────

def cmd_session() -> int:
    s = latest_session()
    if not s:
        print(f"no session for this repo in {PROJECTS}")
        return 1
    print(s)
    return 0


def cmd_turns(session: str | None) -> int:
    session = session or latest_session()
    path = transcript(session) if session else None
    if not path:
        print(f"no transcript for {session!r} in {PROJECTS}")
        return 1
    main = requests(path)
    said = prompts(path)
    print(f"session {session}: {len(main)} requests\n")
    print(f"{'turn':>5}  {'time':<8} {'cache_write':>11} {'output':>7}  tools")
    j = 0
    for i, r in enumerate(main, 1):
        while j < len(said) and said[j][0] <= r["at"]:
            print(f"{'':>5}  {said[j][0].astimezone():%H:%M:%S} operator: {said[j][1][:90]}")
            j += 1
        u = r["usage"]
        tools = ", ".join(r["tools"]) or "(reply)"
        print(f"{i:>5}  {r['at'].astimezone():%H:%M:%S} {u.get('cache_creation_input_tokens', 0):>11} "
              f"{u.get('output_tokens', 0):>7}  {tools}")
    return 0


def toml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, datetime):
        return v.isoformat()
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        return "[" + ", ".join(toml_value(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {toml_value(x)}" for k, x in v.items()) + " }"
    raise TypeError(f"can't write {type(v).__name__} to TOML")


def ordered(table: dict, order) -> dict:
    return {**{k: table[k] for k in order if k in table}, **{k: v for k, v in table.items() if k not in order}}


def dump(data: dict) -> str:
    out = ["run = " + toml_value(ordered(data["run"], RUN_REQUIRED))]
    for key, order in (("finding", FINDING_REQUIRED + FINDING_OPTIONAL), ("rec", REC_REQUIRED + REC_OPTIONAL)):
        rows = data.get(key) or []
        out += ["", f"{key} = ["] + [f"  {toml_value(ordered(r, order))}," for r in rows] + ["]"]
    return "\n".join(out) + "\n"


def cmd_tokens(file: str) -> int:
    path = Path(file)
    data = tomllib.loads(path.read_text())
    run = data.get("run", {})
    session = run.get("session")
    tpath = transcript(session) if isinstance(session, str) else None
    if not tpath:
        print(f"no transcript for session {session!r} in {PROJECTS}. Set run.session first "
              "(`uv run scripts/runs.py session` prints the latest)")
        return 1
    main, subs = requests(tpath), subagent_requests(tpath)
    # Pin the run's span, so the figures still match when the session goes on after the record.
    run["turns"] = run.get("turns") or [1, len(main)]
    run["tokens"] = span(main, subs, run["turns"])
    for f in data.get("finding") or []:
        if f.get("turns"):
            f["tokens"] = span(main, subs, f["turns"])
    path.write_text(dump(data))
    t = run["tokens"]
    print(f"{path}: run {t['requests']} requests, {t['cache_write']} cache write, {t['cache_read']} cache read, "
          f"{t['output']} output; {sum(1 for f in data.get('finding') or [] if f.get('turns'))} findings measured")
    return 0


def cmd_summary(process: str) -> int:
    paths = sorted((RUNS / process).glob("*.toml"))
    if not paths:
        print(f"no records for {process!r} in data/runs/{process}/")
        return 1
    recs: Counter[tuple[str, str]] = Counter()
    gaps: Counter[tuple[str, str]] = Counter()
    results: Counter[str] = Counter()
    tokens: Counter[str] = Counter()
    found = 0
    for p in paths:
        data = tomllib.loads(p.read_text())
        run = data.get("run", {})
        results[run.get("result", "?")] += 1
        tokens.update(run.get("tokens") or {})
        for f in data.get("finding", []):
            found += 1
            gaps[(f.get("gap", "?"), f.get("noticed_by", "?"))] += 1
        for rec in data.get("rec", []):
            recs[(rec.get("area", "?"), rec.get("outcome", "?"))] += 1

    n = len(paths)
    print(f"{process}: {n} runs. " + ", ".join(f"{results[r]} {r}" for r in RESULTS if results[r]))
    if tokens:
        print("tokens per run: " + ", ".join(f"{tokens[k] // n} {k}" for k in TOKEN_KEYS))

    print(f"\n{found} findings")
    print(f"{'gap':<12}" + "".join(f"{x:>10}" for x in NOTICED) + f"{'total':>10}")
    for g in GAPS:
        row = [gaps[(g, x)] for x in NOTICED]
        print(f"{g:<12}" + "".join(f"{v:>10}" for v in row) + f"{sum(row):>10}")

    print(f"\n{sum(recs.values())} recommendations")
    print(f"{'area':<12}" + "".join(f"{o:>10}" for o in OUTCOMES) + f"{'total':>10}")
    for area in AREAS:
        row = [recs[(area, o)] for o in OUTCOMES]
        print(f"{area:<12}" + "".join(f"{v:>10}" for v in row) + f"{sum(row):>10}")
    row = [sum(recs[(a, o)] for a in AREAS) for o in OUTCOMES]
    print(f"{'all':<12}" + "".join(f"{v:>10}" for v in row) + f"{sum(row):>10}")
    decided = row[0] + row[1]
    if decided:
        print(f"\nacted on {row[0]} of {decided} decided recommendations ({row[0] / decided:.0%})")
    return 0


def main() -> int:
    args = sys.argv[1:]
    cmd, rest = (args[0], args[1:]) if args else ("", [])
    if cmd == "check":
        return cmd_check(rest)
    if cmd == "session" and not rest:
        return cmd_session()
    if cmd == "turns" and len(rest) <= 1:
        return cmd_turns(rest[0] if rest else None)
    if cmd == "tokens" and len(rest) == 1:
        return cmd_tokens(rest[0])
    if cmd == "summary" and len(rest) == 1:
        return cmd_summary(rest[0])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
