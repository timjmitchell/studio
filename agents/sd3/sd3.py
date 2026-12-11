# /// script
# requires-python = ">=3.11"
# dependencies = ["mido"]
# ///
"""Read and write Superior Drummer 3 projects, kit presets and AU presets.

SD3's files are undocumented plain text; the format notes are in
data/user-notes/superior-drummer-3.md ("How it works"); paths are in superior-drummer-3.toml. An .aupreset is an XML
plist whose `jucePluginState` holds the same text as an .sd3p, so every command
accepts .sd3p, .aupreset or a kit preset (S3Presets) as input.

Usage:
    uv run agents/sd3/sd3.py kit FILE                  instruments, drums and note aliases
    uv run agents/sd3/sd3.py grooves FILE              Song Track grooves: notes, velocities
    uv run agents/sd3/sd3.py to-mid FILE OUT.mid       Song Track -> standard MIDI file
    uv run agents/sd3/sd3.py from-mid TEMPLATE MID OUT --track DRUMS [--name "Seven Seas"]
        Copy TEMPLATE (a project or AU preset: its kit, mixer, MIDI In preset) and replace
        its Song Track with one groove built from a MIDI track, starting at bar 1.
        OUT ending in .sd3p writes a project, .aupreset an AU preset; use both by
        giving --also OTHER_OUT. No tempo is written: SD3 follows the host.
    uv run agents/sd3/sd3.py map FILE                  how each studio drum role resolves in this kit
    uv run agents/sd3/sd3.py adapt FILE [OUT]          copy of the preset with its note aliases
        rewritten so the studio notes (agents/sd3/roles.toml) play the right pieces. OUT
        defaults to "Studio - <name>" next to the input (prefix, so SD3's narrow menus show it). Per-kit choices:
        agents/sd3/kits/<name>.toml with lines like  crash-2 = "Cymbal3 crash3"
    uv run agents/sd3/sd3.py remap-mid IN.mid [OUT.mid] [--map yamaha-for-midi] [--track Drums]
        Rewrite a GM drum track's notes for a kit, from agents/sd3/midi-maps/<map>.toml (fixed
        moves plus a tom rule), and show what each note plays in that kit; flags notes that
        land on an empty slot or a choke. Without OUT it only reports.
    uv run agents/sd3/sd3.py unwrap IN.aupreset OUT.sd3p
    uv run agents/sd3/sd3.py wrap IN.sd3p OUT.aupreset [--wrapper SOME.aupreset]

Never overwrites: every write refuses if the output exists.

Default folders:
    projects     ~/Music/Superior Drummer 3/
    AU presets   ~/Library/Audio/Presets/Toontrack/Superior Drummer 3/
"""
from __future__ import annotations

import argparse
import math
import plistlib
import re
import sys
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

import mido

PROJECTS = Path.home() / "Music/Superior Drummer 3"
AU_PRESETS = Path.home() / "Library/Audio/Presets/Toontrack/Superior Drummer 3"
DEFAULT_WRAPPER = AU_PRESETS / "Oneman1.aupreset"
ROOT = Path(__file__).resolve().parents[2]
ROLES = Path(__file__).resolve().parent / "roles.toml"
KIT_OVERRIDES = Path(__file__).resolve().parent / "kits"
ENC = "latin-1"  # byte-preserving


# ---------------------------------------------------------------- reading


def load_state(path: Path) -> str:
    raw = path.read_bytes()
    if path.suffix == ".aupreset":
        raw = plistlib.loads(raw)["jucePluginState"]
    return raw.decode(ENC)


def save_new(path: Path, data: bytes) -> None:
    if path.exists():
        sys.exit(f"refusing to overwrite {path}")
    with open(path, "xb") as f:
        f.write(data)
    print(f"wrote {path} ({len(data)} bytes)")


def kit(state: str) -> list[dict]:
    """One dict per instbox: pos, drum, aliases {articulation: [notes]}."""
    out, cur = [], None
    for line in state.split("\n"):
        if re.match(r"instbox \d+ (\"[^\"]*\" )?\{", line):
            cur = {"pos": "?", "drum": "?", "loaded": True, "aliases": {}}
            out.append(cur)
        elif line.startswith(("SongTrack", "mixer")):
            cur = None
        elif cur is not None:
            if m := re.match(r'pos "(.*)"', line):
                cur["pos"] = m[1]
            elif line.startswith("drum "):
                cur["loaded"] = not line.startswith("drum -")
                cur["drum"] = " / ".join(re.findall(r'"([^"]*)"', line)) if cur["loaded"] else "(empty)"
            elif line.startswith("alias "):
                _, art, *notes = line.split()
                cur["aliases"][art] = notes
    return out


def note_names(state: str) -> dict[int, str]:
    """MIDI note -> 'Slot articulation' from the alias lines."""
    names = {}
    for box in kit(state):
        for art, notes in box["aliases"].items():
            for n in notes:
                if n.isdigit():
                    names.setdefault(int(n), f"{box['pos']} {art}")
    return names


def grooves(state: str) -> list[dict]:
    """Parse MidiLoop blocks of the Song Track. Times are in beats."""
    loops, cur, in_events = [], None, False
    for line in state.split("\n"):
        if re.match(r"MidiLoop \d+ \{", line):
            cur = {"name": "", "offset": 0.0, "start": 0.0, "end": 0.0, "real_end": 0.0, "events": []}
            loops.append(cur)
            in_events = False
        elif cur is None:
            continue
        elif line.startswith("MidiEvents {"):
            in_events = True
        elif in_events and line.startswith("Events "):
            tok = line.split()[1:]
            for i in range(0, len(tok) - 2, 3):
                m, s, e = int(tok[i]), float(tok[i + 1]), float(tok[i + 2])
                cur["events"].append((m & 0xFF, (m >> 8) & 0xFF, (m >> 16) & 0xFF, s, e))
        elif in_events and line == "}":
            in_events = False
        elif not in_events:
            for key, field in (("Name ", "name"), ("Offset ", "offset"), ("StartTime ", "start"),
                               ("EndTime ", "end"), ("RealEndTime ", "real_end")):
                if line.startswith(key):
                    v = line[len(key):]
                    cur[field] = v.strip('"') if field == "name" else float(v)
            if line.startswith("SetCurrentSongTrack"):
                cur = None
    return loops


# ---------------------------------------------------------------- roles


def _num(slot: str) -> int:
    m = re.search(r"(\d+)$", slot)
    return int(m[1]) if m else 0


CORE = r"^(Kick|Snare|Hats|Racktom|Floortom|Tom|Octoban|Cymbal|Crash|Ride|China|Splash|Timpani|Gong|Special)"


def pick_pieces(boxes: list[dict], on_note: dict | None = None) -> dict[str, str | None]:
    """Choose the loaded slot for each piece of the studio kit (rules in roles.toml)."""
    on_note = on_note or {}
    live = [b for b in boxes if b["loaded"]]
    has = lambda b, rx: any(re.search(rx, a) for a in b["aliases"])
    first = lambda rx: next((b["pos"] for b in live if re.search(rx, b["pos"])), None)
    loaded = {b["pos"] for b in live}
    native = lambda n: (lambda s: s if s in loaded else None)(on_note.get(n, (None, None))[0])

    # kick: the Kick slot, else wherever a kick drum is loaded (it can sit in a tom slot)
    kick_box = next((b for b in live if re.match(r"^Kick", b["pos"])), None) or \
        next((b for b in live if has(b, r"^kickR$")), None)
    p = {"kick": kick_box["pos"] if kick_box else None, "snare": first(r"^Snare"), "hats": first(r"^Hats")}

    toms = [b for b in live if b is not kick_box and has(b, r"^(tom|oct)\d+R$")]
    racks = sorted({b["pos"] for b in toms if re.match(r"^(Racktom\d+|Tom[123])$", b["pos"])}, key=_num)
    floors = sorted({b["pos"] for b in toms if re.match(r"^(Floortom\d+|Tom[45])$", b["pos"])}, key=_num)
    p["tom-hi"] = racks[0] if racks else (floors[0] if floors else None)
    p["tom-mid"] = racks[1] if len(racks) > 1 else (floors[0] if len(floors) > 1 else p["tom-hi"])
    p["tom-low"] = floors[-1] if floors else (racks[-1] if racks else None)

    # cymbal position = N in the slot's crashN articulation (slot numbers differ by library)
    cpos = {}
    for b in live:
        if re.match(r"^(Cymbal|Crash)\d+$", b["pos"]):
            m = next((re.match(r"^crash(\d+)$", a) for a in b["aliases"] if re.match(r"^crash\d+$", a)), None)
            cpos[b["pos"]] = int(m[1]) if m else _num(b["pos"])
    ride_cymbal = first(r"^Ride") or next((s for s, n in cpos.items() if n == 4), None)
    # no ride: ride whatever the preset plays on 51 (a crash ridden; it stays a crash too)
    p["ride"] = ride_cymbal or native(51)
    crashes = sorted((s for s in cpos if s != ride_cymbal), key=lambda s: cpos[s])
    pref = lambda n, skip: next((s for s in crashes if cpos[s] == n and s != skip), None) or \
        next((s for s in crashes if s != skip), None)
    # keep the crashes the kit already plays on 49 / 57; else cymbal positions 2 / 5; else next
    nat = lambda n, skip: (lambda s: s if s in cpos and s != ride_cymbal and s != skip else None)(native(n))
    p["crash-1"] = nat(49, None) or pref(2, None)
    p["crash-2"] = nat(57, p["crash-1"]) or pref(5, p["crash-1"]) or p["crash-1"]

    # splash / china: a named slot, else an extra loaded cymbal the preset already plays on 55 / 52
    taken = {p["crash-1"], p["crash-2"], p["ride"]}
    for role, note, rx in (("splash", 55, r"^Splash"), ("china", 52, r"^China")):
        n = native(note)
        extra = n if n and n not in taken and re.match(r"^(Cymbal|Crash|China|Splash)", n) else None
        p[role] = first(rx) or extra

    # percussion: SD3's added instruments (one-shots, tambourine, shaker...), not the drum kit
    added = [b["pos"] for b in live if not re.match(CORE, b["pos"])]
    p["perc-1"] = next((s for s in added if s.startswith("Tambourine")), added[0] if added else None)
    p["perc-2"] = next((s for s in added if s != p["perc-1"]), None)
    return p


def resolve(state: str, name: str) -> list[dict]:
    """Bind each studio role to (slot, articulation) in this kit. See roles.toml."""
    roles = tomllib.loads(ROLES.read_text())["role"]
    ov_file = KIT_OVERRIDES / f"{name}.toml"
    overrides = tomllib.loads(ov_file.read_text()) if ov_file.exists() else {}
    boxes = kit(state)
    def find_art(slot, rx):
        return next(((a, b["drum"]) for b in boxes if b["pos"] == slot and b["loaded"]
                     for a in b["aliases"] if re.search(rx, a)), (None, ""))
    on_note = {}
    for b in boxes:
        for art, notes in b["aliases"].items():
            for n in notes:
                if n.isdigit():
                    on_note.setdefault(int(n), (b["pos"], art))
    pieces = pick_pieces(boxes, on_note)
    rows, bound = [], {}
    for role, r in roles.items():
        slot, art, how, drum = pieces.get(r["piece"]), None, "missing", ""
        if role in overrides:
            slot, art = overrides[role].split()
            how, drum = "override", find_art(slot, f"^{art}$")[1]
        elif slot:
            art, drum = find_art(slot, r["art"])
            how = "bound" if art else f"no {r['art']} on {slot}"
            if not art:
                slot = None
        if not art and r.get("fallback") in bound:
            slot, art = bound[r["fallback"]]
            how, drum = f"fallback to {r['fallback']}", find_art(slot, f"^{art}$")[1]
        if art:
            bound[role] = (slot, art)
        rows.append({"role": role, "notes": r["notes"], "slot": slot, "art": art, "how": how,
                     "drum": drum,
                     "was": {n: on_note.get(n) for n in r["notes"]}})
    return rows


def kit_name(path: Path) -> str:
    return path.stem if path.suffix in (".sd3p", ".aupreset") else path.name


def cmd_map(a):
    path = Path(a.file)
    state = load_state(path)
    boxes = kit(state)
    print("loaded:", ", ".join(f"{b['pos']} ({b['drum']})" for b in boxes if b["loaded"]))
    print("empty: ", ", ".join(b["pos"] for b in boxes if not b["loaded"]) or "-")
    print(f"\n{'role':<11}{'notes':<12}{'plays':<26}{'drum':<22}changes")
    for r in resolve(state, kit_name(path)):
        tgt = (r["slot"], r["art"]) if r["art"] else None
        ch = []
        for n, was in r["was"].items():
            if was != tgt:
                if tgt:
                    ch.append(f"{n}: {' '.join(was) if was else 'nothing'} -> this")
                else:
                    ch.append(f"{n}: stays on {' '.join(was) if was else 'nothing'}")
        plays = f"{r['slot']} {r['art']}" if r["art"] else f"!! {r['how']}"
        print(f"{r['role']:<11}{','.join(map(str, r['notes'])):<12}{plays:<26}{r['drum'][:21]:<22}{'; '.join(ch)}")


def adapt_state(state: str, rows: list[dict]) -> tuple[str, list[str]]:
    """Put each bound role's notes on its articulation's alias line only; unbound roles are left alone."""
    want = {n: (r["slot"], r["art"]) for r in rows if r["art"] for n in r["notes"]}
    lines, pos, log = state.split("\n"), None, []
    for i, line in enumerate(lines):
        if re.match(r'pos "', line):
            pos = line[5:-1]
        elif re.match(r"instbox \d+", line):
            pos = None
        elif line.startswith("alias ") and pos:
            _, art, *notes = line.split()
            keep = [n for n in notes if not (n.isdigit() and int(n) in want and want[int(n)] != (pos, art))]
            add = [str(n) for n, tgt in want.items() if tgt == (pos, art) and str(n) not in notes]
            if keep != notes or add:
                lines[i] = " ".join(["alias", art, *keep, *add])
                log.append(f"{pos:<12} {line.strip()}  ->  {lines[i]}")
    return "\n".join(lines), log


def cmd_adapt(a):
    path = Path(a.file)
    state = load_state(path)
    rows = resolve(state, kit_name(path))
    new, log = adapt_state(state, rows)
    for r in rows:
        if not r["art"]:
            print(f"!! {r['role']} ({r['how']}): notes {r['notes']} left as the preset has them")
    print("\n".join(log) if log else "nothing to change: the kit already matches the studio roles")
    if not log:
        return
    out = Path(a.out) if a.out else path.with_name(
        f"Studio - {kit_name(path)}{path.suffix if path.suffix in ('.sd3p', '.aupreset') else ''}")
    if out.suffix == ".aupreset":
        src = path if path.suffix == ".aupreset" else DEFAULT_WRAPPER
        d = plistlib.loads(src.read_bytes())
        d["jucePluginState"], d["name"] = new.encode(ENC), out.stem
        save_new(out, plistlib.dumps(d, fmt=plistlib.FMT_XML))
    else:
        # a kit preset names itself on its first line ("<name>" {); SD3 shows that name
        new = re.sub(r'^"[^"\n]*" \{', lambda m: f'"{out.name}" {{', new, count=1)
        save_new(out, new.encode(ENC))


# ---------------------------------------------------------------- commands


def cmd_kit(a):
    state = load_state(Path(a.file))
    for box in kit(state):
        print(f"{box['pos']:<14} {box['drum']}")
        for art, notes in box["aliases"].items():
            print(f"    {art:<12} {' '.join(notes)}")
    if m := re.search(r'EdrumPreset \d+ "(.*?)"', state):
        print(f"\nMIDI In preset: {m[1]}" + (" (Default)" if m[1] == "empty_id" else ""))


def cmd_grooves(a):
    state = load_state(Path(a.file))
    names = note_names(state)
    for i, g in enumerate(grooves(state)):
        notes = [e for e in g["events"] if e[0] & 0xF0 == 0x90]
        print(f"[{i}] {g['name']!r}: at beat {g['offset']:g} (bar {g['offset'] / 4 + 1:g}), "
              f"uses {g['start']:g}-{g['end']:g} of {g['real_end']:g} beats, {len(notes)} notes")
        vel = defaultdict(list)
        for _, n, v, *_ in notes:
            vel[n].append(v)
        for n in sorted(vel):
            vs = vel[n]
            print(f"    {n:>3} {names.get(n, '(not in kit)'):<26} x{len(vs):<5} vel {min(vs)}-{max(vs)}")


def cmd_to_mid(a):
    state = load_state(Path(a.file))
    tpb = 480
    msgs = []
    for g in grooves(state):
        for st, n, v, s, e in g["events"]:
            if st & 0xF0 != 0x90 or not (g["start"] <= s < g["end"]):
                continue
            at = g["offset"] + s - g["start"]
            msgs.append((round(at * tpb), 1, n, v))
            msgs.append((round((at + max(e - s, 0.01)) * tpb), 0, n, 0))
    msgs.sort()
    track, last = mido.MidiTrack([mido.MetaMessage("track_name", name="SD3 Song Track", time=0)]), 0
    for t, on, n, v in msgs:
        track.append(mido.Message("note_on" if on else "note_off", channel=9, note=n, velocity=v, time=t - last))
        last = t
    mf = mido.MidiFile(ticks_per_beat=tpb)
    mf.tracks.append(track)
    out = Path(a.out)
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    mf.save(str(out))
    print(f"wrote {out}: {len(msgs) // 2} notes on channel 10 (tempo not included)")


def build_from_mid(template: str, mid: Path, track_sel: str, name: str) -> str:
    mf = mido.MidiFile(str(mid))
    tpb = mf.ticks_per_beat
    tracks = list(enumerate(mf.tracks))
    pick = [t for i, t in tracks if str(i) == track_sel or (t.name or "").lower() == track_sel.lower()]
    if len(pick) != 1:
        listing = ", ".join(f"{i}:{t.name!r}" for i, t in tracks)
        sys.exit(f"--track {track_sel!r} matched {len(pick)} tracks; tracks are {listing}")
    num, den = 4, 4
    for msg in mf.tracks[0]:
        if msg.type == "time_signature":
            num, den = msg.numerator, msg.denominator
            break

    t, pending, ev = 0, defaultdict(list), []
    for msg in pick[0]:
        t += msg.time
        if msg.type == "note_on" and msg.velocity > 0:
            pending[msg.note].append((t, msg.velocity))
        elif msg.type in ("note_on", "note_off") and pending[msg.note]:
            s, v = pending[msg.note].pop(0)
            ev.append((s, t, msg.note, v))
    for n, left in pending.items():
        ev += [(s, s + tpb // 8, n, v) for s, v in left]
    if not ev:
        sys.exit("that track has no notes")
    ev.sort()

    names = note_names(template)
    missing = Counter(n for *_, n, _ in ev if n not in names)
    used = Counter(n for *_, n, _ in ev)
    print(f"{len(ev)} notes from track {track_sel!r}:")
    for n in sorted(used):
        print(f"    {n:>3} x{used[n]:<5} {names.get(n, '!! NOT IN KIT: will be silent unless a MIDI In preset maps it')}")

    beats_per_bar = num * 4 / den
    end = math.ceil(max(e[1] for e in ev) / tpb / beats_per_bar) * beats_per_bar
    trip = [f"{0x90 | n << 8 | v << 16} {s / tpb:g} {e / tpb:g}" for s, e, n, v in ev]
    block = [
        "MidiLoop 0 {", f'Name "{name}"', f"RealEndTime {end:g}", "StartTime 0", f"EndTime {end:g}",
        "Offset 0", "tapQuantize 0", "Velocity 0", "ClearNotes", f"TimeSig {num} {den}",
        "MidiEvents { ", f"EndTime {end:g}",
        *("Events " + " ".join(trip[i:i + 40]) for i in range(0, len(trip), 40)),
        "KeySign 0 1 0 0 0", f"TimeSig {num} {den} 0", "Tempo 120 0 0", "}",
        "Type 1", "Mute 0", "Selected 1", "}",
    ]

    lines = template.split("\n")
    try:
        st = next(i for i, l in enumerate(lines) if re.match(r"SongTrack \d+ \{", l))
        close = lines.index("SetCurrentSongTrack 0", st) - 1
    except (StopIteration, ValueError):
        sys.exit("template has no Song Track: use a project (.sd3p or .aupreset), not a kit preset")
    if lines[close] != "}":
        sys.exit("unexpected Song Track layout; not writing")
    first = next((i for i in range(st, close) if lines[i].startswith("MidiLoop ")), close)
    if missing:
        print(f"warning: {sum(missing.values())} notes are not in this kit's aliases")
    return "\n".join(lines[:first] + block + lines[close:])


def wrap(state: str, name: str, wrapper: Path) -> bytes:
    d = plistlib.loads(wrapper.read_bytes())
    d["jucePluginState"] = state.encode(ENC)
    d["name"] = name
    return plistlib.dumps(d, fmt=plistlib.FMT_XML)


def write_out(state: str, out: Path, wrapper: Path) -> None:
    if out.suffix == ".aupreset":
        save_new(out, wrap(state, out.stem, wrapper))
    else:
        save_new(out, state.encode(ENC))


def cmd_from_mid(a):
    template = load_state(Path(a.template))
    state = build_from_mid(template, Path(a.mid), a.track, a.name or Path(a.mid).stem)
    for out in [a.out, *(a.also or [])]:
        write_out(state, Path(out).expanduser(), Path(a.wrapper))


def cmd_unwrap(a):
    save_new(Path(a.out), load_state(Path(a.file)).encode(ENC))


def cmd_wrap(a):
    out = Path(a.out)
    save_new(out, wrap(load_state(Path(a.file)), out.stem, Path(a.wrapper)))



# ---------------------------------------------------------------- GM drum MIDI -> a kit's notes

MIDI_MAPS = Path(__file__).resolve().parent / "midi-maps"
GM_RACK, GM_FLOOR = [50, 48, 47, 45], [43, 41]


def remap_table(cfg: dict, used: set[int]) -> dict[int, int]:
    """Incoming note -> outgoing note from a midi-maps TOML and the notes the file uses."""
    table = {int(k): int(v) for k, v in cfg.get("notes", {}).items()}
    toms = cfg.get("toms")
    if toms:
        rack = [n for n in GM_RACK if n in used]
        for i, n in enumerate(rack):
            table[n] = toms["rack"][min(i, len(toms["rack"]) - 1)]
        for n in GM_FLOOR:
            if n in used:
                table[n] = toms["floor"]
    return {k: v for k, v in table.items() if k != v}


def kit_notes(state: str) -> dict[int, str]:
    """Note -> 'Instrument articulation (drum)' for every alias in the kit."""
    out = {}
    for box in kit(state):
        for art, notes in box["aliases"].items():
            for n in notes:
                if n.isdigit() and int(n) not in out:
                    out[int(n)] = f"{art} ({box['drum']})"
    return out


def cmd_remap_mid(a):
    mp = Path(a.map) if a.map.endswith(".toml") else MIDI_MAPS / f"{a.map}.toml"
    cfg = tomllib.loads(mp.read_text())
    mid = mido.MidiFile(a.file)
    tracks = [t for t in mid.tracks if "".join(m.name for m in t if m.type == "track_name") == a.track]
    if not tracks:
        tracks = [t for t in mid.tracks if any(m.type == "note_on" and m.channel == 9 for m in t)]
    if not tracks:
        sys.exit(f"no track named {a.track!r} and no channel-10 notes")
    used = Counter(m.note for t in tracks for m in t if m.type == "note_on" and m.velocity)
    table = remap_table(cfg, set(used))
    after = Counter()
    for t in tracks:
        for i, m in enumerate(t):
            if m.type in ("note_on", "note_off"):
                t[i] = m.copy(note=table.get(m.note, m.note))
    for n, c in used.items():
        after[table.get(n, n)] += c
    knotes = kit_notes(load_state(Path(cfg["kit"]).expanduser())) if cfg.get("kit") else {}
    print(f"map {mp.name}; {len(tracks)} drum track(s)")
    print("  in   hits  out  plays")
    for n in sorted(used):
        out = table.get(n, n)
        plays = knotes.get(out, "!! no alias in the kit") if knotes else ""
        flag = ""
        if knotes and ("(empty)" in plays or plays.startswith("!!")):
            flag = "  !! empty"
        elif knotes and re.match(r"crash\d+M ", plays):
            flag = "  !! choke"
        print(f"  {n:>3} {used[n]:>5}  {out:>3}  {plays}{flag}")
    if a.out:
        if Path(a.out).exists():
            sys.exit(f"refusing to overwrite {a.out}")
        with open(a.out, "xb") as f:
            mid.save(file=f)
        print(f"wrote {a.out}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(required=True)
    s = sub.add_parser("kit"); s.add_argument("file"); s.set_defaults(fn=cmd_kit)
    s = sub.add_parser("grooves"); s.add_argument("file"); s.set_defaults(fn=cmd_grooves)
    s = sub.add_parser("to-mid"); s.add_argument("file"); s.add_argument("out"); s.set_defaults(fn=cmd_to_mid)
    s = sub.add_parser("from-mid")
    s.add_argument("template"); s.add_argument("mid"); s.add_argument("out")
    s.add_argument("--track", required=True, help="track index or name in the MIDI file")
    s.add_argument("--name", help="groove name shown on the Song Track")
    s.add_argument("--also", action="append", help="write a second output, e.g. the .aupreset")
    s.add_argument("--wrapper", default=str(DEFAULT_WRAPPER), help="existing .aupreset to copy the plist from")
    s.set_defaults(fn=cmd_from_mid)
    s = sub.add_parser("map"); s.add_argument("file"); s.set_defaults(fn=cmd_map)
    s = sub.add_parser("remap-mid"); s.add_argument("file"); s.add_argument("out", nargs="?")
    s.add_argument("--map", default="yamaha-for-midi"); s.add_argument("--track", default="Drums")
    s.set_defaults(fn=cmd_remap_mid)
    s = sub.add_parser("adapt"); s.add_argument("file"); s.add_argument("out", nargs="?"); s.set_defaults(fn=cmd_adapt)
    s = sub.add_parser("unwrap"); s.add_argument("file"); s.add_argument("out"); s.set_defaults(fn=cmd_unwrap)
    s = sub.add_parser("wrap"); s.add_argument("file"); s.add_argument("out")
    s.add_argument("--wrapper", default=str(DEFAULT_WRAPPER)); s.set_defaults(fn=cmd_wrap)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
