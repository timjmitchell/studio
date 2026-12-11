# /// script
# requires-python = ">=3.11"
# dependencies = ["mido", "python-rtmidi", "tomli-w"]
# ///
"""Run and check the Stream Deck + → UAD Console bridge (sd_console.py).

`status` reads everything an agent needs (bridge, Mackie ports, Stream Deck app and MIDI
plugin, whether the plugin connected, UA Midi Control) and ends with one `Next:` line.
`start` runs the order that works: quit the Stream Deck app, start the bridge (detached,
logging to LOG), wait for its ports, open the Stream Deck app, wait for the plugin to connect.
`map` compares map.toml with the channels visible in Console; `map --write` rewrites it.

The bridge writes to Console only with --live, which `start` passes unless --dry-run.
Everything else here only reads Console. `stop` sends the bridge Ctrl-C (SIGINT), never kill -9.

Usage:
    uv run agents/console/streamdeck/sdctl.py status
    uv run agents/console/streamdeck/sdctl.py start [--dry-run] [--monitor]
    uv run agents/console/streamdeck/sdctl.py stop
    uv run agents/console/streamdeck/sdctl.py restart [--dry-run] [--monitor]
    uv run agents/console/streamdeck/sdctl.py log [-n 40]
    uv run agents/console/streamdeck/sdctl.py map [--write]
"""

from __future__ import annotations

import argparse
import os
import re
import signal
import subprocess
import sys
import time
import tomllib
from pathlib import Path

import mido

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BRIDGE = HERE / "sd_console.py"
MAP = HERE / "map.toml"
LOG = Path.home() / "Library/Logs/studio/sd_console.log"
SD_APP = "Elgato Stream Deck"
PAT_BRIDGE = r"python.*streamdeck/sd_console\.py"
PAT_SD = "Stream Deck.app/Contents/MacOS/Stream Deck"
PAT_PLUGIN = "osx-arm64/se.trevligaspel"
PORT = "Console MCU {}"
STRIPS = 8
PER_PAGE = 4

sys.path.insert(0, str(HERE.parent))


# ---------------------------------------------------------------------------------------------
# Processes, ports, log

def pids(pattern: str) -> list[int]:
    r = subprocess.run(["pgrep", "-f", pattern], capture_output=True, text=True)
    return [int(p) for p in r.stdout.split()]


def started(pid: int) -> float | None:
    r = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True)
    try:
        return time.mktime(time.strptime(r.stdout.strip(), "%a %b %d %H:%M:%S %Y"))
    except ValueError:
        return None


def hhmm(t: float | None) -> str:
    return time.strftime("%H:%M:%S", time.localtime(t)) if t else "?"


def ports() -> list[str]:
    return sorted(n for n in mido.get_input_names() if n.startswith(PORT.format("")))


def units_needed() -> int:
    n = sum(len(p["slots"]) for p in tomllib.loads(MAP.read_text())["page"])
    return (n + STRIPS - 1) // STRIPS


def log_since_start() -> list[str]:
    """Bridge log lines from its latest start (the line saying LIVE or DRY RUN)."""
    if not LOG.exists():
        return []
    lines = LOG.read_text(errors="replace").splitlines()
    for i in range(len(lines) - 1, -1, -1):
        if " LIVE: " in lines[i] or " DRY RUN: " in lines[i]:
            return lines[i:]
    return []


def connected_units(lines: list[str]) -> list[str]:
    found = (re.search(r"(Console MCU \d+): Stream Deck connected", l) for l in lines)
    return sorted({m.group(1) for m in found if m})


def wait_for(cond, timeout: float, step: float = 0.5) -> bool:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if cond():
            return True
        time.sleep(step)
    return cond()


# ---------------------------------------------------------------------------------------------
# status

def status() -> int:
    bridge, sd, plugin = pids(PAT_BRIDGE), pids(PAT_SD), pids(PAT_PLUGIN)
    uamc = pids("UA Midi Control.app")
    need = units_needed()
    have = ports()
    lines = log_since_start()
    mode = "LIVE" if lines and " LIVE: " in lines[0] else ("DRY RUN" if lines else "?")
    conn = connected_units(lines) if bridge else []
    t_bridge = started(bridge[0]) if bridge else None
    t_plugin = started(plugin[0]) if plugin else None

    print(f"bridge         {'running since ' + hhmm(t_bridge) + ', ' + mode if bridge else 'not running'}"
          + (f"  (several copies: {bridge})" if len(bridge) > 1 else ""))
    print(f"mackie ports   {', '.join(have) or 'none'} (map needs {need})")
    print(f"stream deck    app {'running' if sd else 'not running'}, MIDI plugin "
          f"{'running since ' + hhmm(t_plugin) if plugin else 'not running'}")
    print(f"plugin linked  {', '.join(conn) or 'no'}")
    print(f"UA Midi Control {'RUNNING' if uamc else 'not running'}")
    print(f"log            {LOG}")

    if uamc:
        nxt = "quit UA Midi Control (it listens on the same MIDI), then run `start`"
    elif len(bridge) > 1:
        nxt = "several bridges are running; run `stop`, then `start`"
    elif not bridge:
        nxt = "run `start`"
    elif len(have) < need:
        nxt = "the bridge is up but its ports aren't; run `restart` and read `log`"
    elif not sd or not plugin:
        nxt = "run `restart` (the Stream Deck app must start after the bridge)"
    elif t_plugin and t_bridge and t_plugin < t_bridge:
        nxt = ("the plugin started before the bridge, so it can't see the ports; run `restart`")
    elif not lines:
        nxt = f"the bridge wasn't started by `start`, so there's no log at {LOG}; run `restart`"
    elif len(conn) < need:
        nxt = ("the plugin hasn't connected to every unit; check the buttons' Layout and Midi "
               "ports in the Stream Deck app, then run `restart`")
    else:
        nxt = "nothing: all running and connected"
    print(f"Next: {nxt}")
    return 0


# ---------------------------------------------------------------------------------------------
# start / stop

def quit_sd() -> bool:
    if not pids(PAT_SD):
        return True
    subprocess.run(["osascript", "-e", f'quit app "{SD_APP}"'], capture_output=True)
    return wait_for(lambda: not pids(PAT_SD), 15)


def stop() -> int:
    running = pids(PAT_BRIDGE)
    if not running:
        print("bridge: not running")
        return 0
    for p in running:
        os.kill(p, signal.SIGINT)
    if wait_for(lambda: not pids(PAT_BRIDGE), 10):
        print(f"bridge: stopped ({running})")
        return 0
    print(f"bridge: still running after Ctrl-C ({pids(PAT_BRIDGE)}); ask Tim before forcing it")
    return 1


def start(dry_run: bool, monitor: bool) -> int:
    if pids("UA Midi Control.app"):
        print("UA Midi Control is running; quit it first")
        return 1
    if pids(PAT_BRIDGE):
        print("bridge already running; use `restart`")
        return 1
    if ports():
        print(f"Mackie ports exist without a bridge ({ports()}); something else made them")
        return 1

    print("1. quit the Stream Deck app ...", "ok" if quit_sd() else "FAILED (still running)")

    LOG.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["uv", "run", str(BRIDGE)] + ([] if dry_run else ["--live"]) + (["--monitor"] if monitor else [])
    with LOG.open("a") as out:
        subprocess.Popen(cmd, cwd=ROOT, stdout=out, stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, start_new_session=True)
    need = units_needed()
    ok = wait_for(lambda: len(ports()) >= need, 30)
    print(f"2. start bridge ({'dry run' if dry_run else 'live'}) ...",
          f"ok, ports {ports()}" if ok else "FAILED: no ports; see `log`")
    if not ok:
        return 1

    subprocess.run(["open", "-a", SD_APP])
    ok = wait_for(lambda: len(connected_units(log_since_start())) >= need, 40, 1)
    # The plugin's first log lines can come before pgrep sees its process (🧪 2026-12-10), so
    # wait for the process too, or status() reports "MIDI plugin not running" by mistake.
    ok = wait_for(lambda: bool(pids(PAT_PLUGIN)), 15) and ok
    print("3. open the Stream Deck app, wait for the plugin ...",
          "ok, connected" if ok else "no connection yet")
    print()
    return status()


# ---------------------------------------------------------------------------------------------
# map

def console_channels() -> list[dict]:
    """Channels visible in Console, in mixer order, by engine path. Read-only."""
    import ua_snapshot as u
    out = []
    for d in u.children("/devices"):
        for i in u.children(f"/devices/{d}/inputs"):
            p = u.props(f"/devices/{d}/inputs/{i}")
            if p.get("IOType") in u.NOT_STRIPS or not p.get("Active") or p.get("ChannelHidden"):
                continue
            stereo = bool(p.get("Stereo"))
            name = p.get("StereoName") if stereo and p.get("StereoName") else p.get("Name")
            out.append({"device": int(d), "input": int(i), "label": name, "stereo": stereo})
    return out


def map_slots() -> list[dict]:
    return [s for p in tomllib.loads(MAP.read_text())["page"] for s in p["slots"] if s]


HEADER = """# Stream Deck + → UAD Console channel map. Written by `sdctl.py map --write` on {date}.
#
# Each page is one Stream Deck + screen (swipe the touch strip to change page); each slot is one
# column: top key Solo, bottom key Mute, knob turn = fader, knob press = bring UAD Console forward.
# Slots follow Console's mixer order: the channels visible in Console when this was written.
# A stereo pair is one slot at its left input. A slot whose input is later hidden or inactive
# does nothing and shows '--'.
#
# Mackie address: slots count up across the pages; slot 1-8 = 'Console MCU 1' channels 1-8,
# slot 9-16 = 'Console MCU 2' channels 1-8. `label` is Console's name when written; the bridge
# shows the live name.
"""


def write_map(chans: list[dict]) -> None:
    out = [HEADER.format(date=time.strftime("%Y-%m-%d"))]
    for p in range(0, len(chans), PER_PAGE):
        out.append(f"\n[[page]]\nname = \"page {p // PER_PAGE + 1}\"\nslots = [\n")
        for n, c in enumerate(chans[p:p + PER_PAGE], start=p + 1):
            st = ", stereo = true" if c["stereo"] else ""
            label = c["label"].replace('"', "'")
            out.append(f'  {{ device = {c["device"]}, input = {c["input"]}, label = "{label}"{st} }},'
                       f'  # MCU {(n - 1) // STRIPS + 1} ch {(n - 1) % STRIPS + 1}\n')
        out.append("]\n")
    MAP.write_text("".join(out))


def map_cmd(write: bool) -> int:
    chans = console_channels()
    current = [(s["device"], s["input"]) for s in map_slots()]
    wanted = [(c["device"], c["input"]) for c in chans]
    print("page slot  Mackie        Console channel")
    for n, c in enumerate(chans, start=1):
        mark = "" if n <= len(current) and current[n - 1] == wanted[n - 1] else "  (changed)"
        print(f"{(n - 1) // PER_PAGE + 1:>4} {n:>4}  MCU {(n - 1) // STRIPS + 1} ch {(n - 1) % STRIPS + 1}"
              f"   {c['label']}{' (stereo)' if c['stereo'] else ''}{mark}")
    gone = [k for k in current if k not in wanted]
    for d, i in gone:
        print(f"           removed: device {d} input {i} (no longer visible in Console)")
    if current == wanted:
        print("Next: nothing: map.toml matches Console")
        return 0
    if not write:
        print("Next: map.toml differs from Console; run `map --write`, then `restart`, then fix "
              "the Mackie channel on any Stream Deck button whose slot moved")
        return 0
    write_map(chans)
    print(f"wrote {MAP}")
    print("Next: run `restart` so the bridge loads it, then fix the Mackie channel on any Stream "
          "Deck button whose slot moved")
    return 0


# ---------------------------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    for name in ("start", "restart"):
        p = sub.add_parser(name)
        p.add_argument("--dry-run", action="store_true", help="bridge without --live")
        p.add_argument("--monitor", action="store_true", help="log every MIDI message")
    sub.add_parser("stop")
    p = sub.add_parser("log")
    p.add_argument("-n", type=int, default=40)
    p = sub.add_parser("map")
    p.add_argument("--write", action="store_true")
    a = ap.parse_args()

    if a.cmd == "status":
        return status()
    if a.cmd == "start":
        return start(a.dry_run, a.monitor)
    if a.cmd == "stop":
        return stop()
    if a.cmd == "restart":
        return stop() or start(a.dry_run, a.monitor)
    if a.cmd == "log":
        print("\n".join(LOG.read_text(errors="replace").splitlines()[-a.n:]) if LOG.exists()
              else f"no log yet at {LOG}")
        return 0
    if a.cmd == "map":
        return map_cmd(a.write)
    return 2


if __name__ == "__main__":
    sys.exit(main())
