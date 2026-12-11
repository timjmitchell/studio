# /// script
# requires-python = ">=3.11"
# ///
"""Read UAD Console's saved files: sessions, I/O presets and UAD plugin presets.

Read-only: it only opens files under ~/Documents/Universal Audio/ and never talks to the
UA Mixer Engine, so it's safe to run while Console is open. File notes are in
data/user-notes/uad-console.md.

Usage:
    uv run agents/console/ua_files.py sessions             all sessions: date, devices, channels, plugins
    uv run agents/console/ua_files.py session NAME         one session: each channel not marked hidden, and its plugins
    uv run agents/console/ua_files.py io-presets           I/O Matrix presets (.uadio), newest first
    uv run agents/console/ua_files.py plugin-presets       UAD plugin presets (Presets/Plug-Ins/*.json)

Channels are those the session doesn't mark hidden (kPropChannelHidden). That is more than
Console shows: the live engine reported 13 visible strips for Default-20261011, where this
file marks 40 channels not hidden. What else hides a channel is still open.

Devices are named from the hw_id in the latest Console snapshot
(data/snapshots/ua-console/latest.toml), else shown by hw_id.
"""
from __future__ import annotations

import argparse
import sys
import tomllib
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

UA = Path.home() / "Documents/Universal Audio"
SESSIONS, IO_PRESETS, PLUGIN_PRESETS = UA / "Sessions", UA / "IOPresets", UA / "Presets/Plug-Ins"
SNAPSHOT = Path(__file__).resolve().parents[2] / "data/snapshots/ua-console/latest.toml"


def device_names() -> dict[str, str]:
    if not SNAPSHOT.exists():
        return {}
    snap = tomllib.loads(SNAPSHOT.read_text())
    return {str(d["hw_id"]): d["name"] for d in snap.get("devices", []) if "hw_id" in d}


def prop(obj: ET.Element, pid: str) -> str | None:
    p = obj.find(f"property[@id='{pid}']")
    return p.text if p is not None else None


def plugins_in(obj: ET.Element) -> list[str]:
    """Plugin names loaded on a channel: Unison preamp first, then inserts (power off marked)."""
    out = []
    for pre in obj.iter("preamp_effect"):
        if (n := pre.findtext("plugin_name")):
            out.append(f"{n} (Unison)")
    for eff in obj.findall("mixer_object[@type='kEffect']"):
        ins = eff.find("insert_effect")
        if ins is not None and (n := ins.findtext("plugin_name")):
            out.append(n if prop(eff, "kPropPower") == "1" else f"{n} (off)")
    return out


def read_session(path: Path, names: dict[str, str]) -> list[dict]:
    """One dict per device mixer: device name, and its input channels not marked hidden, with plugins."""
    root = ET.parse(path).getroot()
    mixers = []
    for mixer in root.iter("mixer_object"):
        if mixer.get("type") != "kMixer":
            continue
        hw = prop(mixer, "kPropDeviceHwID") or "?"
        chans = []
        for ch in mixer.findall("mixer_object[@type='kInput']"):
            if prop(ch, "kPropChannelHidden") == "1":
                continue
            chans.append({"name": prop(ch, "kPropName"), "hw": prop(ch, "kPropStereoName"),
                          "plugins": plugins_in(ch)})
        mixers.append({"device": names.get(hw, f"hw {hw}"), "channels": chans})
    return mixers


def when(path: Path) -> str:
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")


def cmd_sessions(_):
    names = device_names()
    for path in sorted(SESSIONS.glob("*.uadmix"), key=lambda p: -p.stat().st_mtime):
        try:
            mixers = read_session(path, names)
        except ET.ParseError as e:
            print(f"{when(path)}  {path.stem}  (unreadable: {e})")
            continue
        devs = ", ".join(f"{m['device']} ({len(m['channels'])} ch not hidden)" for m in mixers)
        plugs = sorted({p.split(" (")[0] for m in mixers for c in m["channels"] for p in c["plugins"]})
        print(f"{when(path)}  {path.stem}  — {devs}")
        if plugs:
            print(f"            plugins: {', '.join(plugs)}")


def cmd_session(a):
    path = SESSIONS / f"{a.name}.uadmix"
    if not path.exists():
        sys.exit(f"no session {a.name!r} in {SESSIONS}")
    print(f"{path.stem}  (saved {when(path)})")
    for m in read_session(path, device_names()):
        print(f"\n{m['device']}")
        for c in m["channels"]:
            plugs = f"  [{'; '.join(c['plugins'])}]" if c["plugins"] else ""
            print(f"  {c['name']:<16} {c['hw'] or '':<14}{plugs}")


def cmd_io_presets(_):
    for path in sorted(IO_PRESETS.glob("*.uadio"), key=lambda p: -p.stat().st_mtime):
        print(f"{when(path)}  {path.stem}")


def cmd_plugin_presets(_):
    for plugdir in sorted(p for p in PLUGIN_PRESETS.iterdir() if p.is_dir()):
        presets = sorted(f.stem for f in plugdir.glob("*.json"))
        if presets:
            print(f"{plugdir.name}: {', '.join(presets)}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sessions").set_defaults(fn=cmd_sessions)
    s = sub.add_parser("session"); s.add_argument("name"); s.set_defaults(fn=cmd_session)
    sub.add_parser("io-presets").set_defaults(fn=cmd_io_presets)
    sub.add_parser("plugin-presets").set_defaults(fn=cmd_plugin_presets)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
