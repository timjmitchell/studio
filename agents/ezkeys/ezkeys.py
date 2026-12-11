# /// script
# requires-python = ">=3.11"
# dependencies = ["mido"]
# ///
"""Read and write EZkeys 2 projects (.ezk2p) and AU presets (.aupreset).

EZkeys 2 keeps its state as plain text, in the same format as Superior Drummer 3: an .ezk2p is
the text, and an .aupreset is an XML plist whose `jucePluginState` holds the same text. The
format notes are in data/user-notes/ezkeys-2.md.

Usage:
    uv run agents/ezkeys/ezkeys.py dump FILE
        Instrument, and each Song Track MIDI loop: name, position, length, notes.
    uv run agents/ezkeys/ezkeys.py write SPEC TEMPLATE OUT [--also OUT2] [--capo N] [--velocity V] [--dry-run]
        Copy TEMPLATE (an .ezk2p or .aupreset saved by EZkeys 2: its instrument, mixer, effects and
        settings, such as Transpose) and replace its Song Track with the song in SPEC, a
        progression TOML (agents/scaler/README.md): one MIDI loop per section in timeline order,
        each chord held as a block chord in its voicing. --capo N moves every note down N
        semitones, for an instrument transposed up N in EZkeys or the host. Each loop also gets
        a chord list from the chord names in SPEC (root, bass after "/", minor, "5" = no 3rd), so
        EZkeys shows slash chords as written instead of guessing them from the notes.
    uv run agents/ezkeys/ezkeys.py mid SPEC OUT.mid [--capo N] [--velocity V]
        The same song as a standard MIDI file: one track of block chords, with a marker at each
        section. Drag it onto the Song Track of an EZkeys instance that's already set up (any
        instrument, any Transpose); EZkeys works out the chords. Needs no template.
    uv run agents/ezkeys/ezkeys.py unwrap IN.aupreset OUT.ezk2p
    uv run agents/ezkeys/ezkeys.py wrap IN.ezk2p OUT.aupreset --wrapper SOME.aupreset

Never overwrites: every write refuses if the output exists. No tempo is written: EZkeys follows
the host (SyncToHost), or its own tempo in the standalone app.
"""

import argparse
import importlib.util
import plistlib
import re
import sys
from pathlib import Path

ENC = "latin-1"
HERE = Path(__file__).resolve().parent

_spec = importlib.util.spec_from_file_location("scaler3", HERE.parent / "scaler" / "scaler3.py")
scaler3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(scaler3)
NAMES = scaler3.NAMES


def load_state(path: Path) -> str:
    raw = path.read_bytes()
    if path.suffix == ".aupreset":
        raw = plistlib.loads(raw)["jucePluginState"]
    return raw.rstrip(b"\0").decode(ENC)


def save_new(path: Path, data: bytes) -> None:
    if path.exists():
        sys.exit(f"refusing to overwrite {path}")
    with open(path, "xb") as f:
        f.write(data)
    print(f"wrote {path} ({len(data)} bytes)")


def wrap(state: str, name: str, wrapper: Path) -> bytes:
    d = plistlib.loads(wrapper.read_bytes())
    d["jucePluginState"] = state.encode(ENC) + b"\0"
    d["name"] = name
    return plistlib.dumps(d, fmt=plistlib.FMT_XML)


def song_track(lines):
    """(start, end) line indexes of the SongTrack block: start is 'SongTrack 0 {', end its '}'."""
    st = next((i for i, l in enumerate(lines) if re.match(r"SongTrack \d+ \{", l)), None)
    if st is None:
        sys.exit("no Song Track in this state")
    depth = 0
    for i in range(st, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        if depth == 0:
            return st, i
    sys.exit("Song Track block isn't closed")


def note_name(n):
    return f"{NAMES[n % 12]}{n // 12 - 1}"


def loops(state: str):
    out, cur, in_ev = [], None, False
    lines = state.split("\n")
    st, end = song_track(lines)
    for line in lines[st:end]:
        if re.match(r"MidiLoop \d+ \{", line):
            cur = {"name": "", "offset": 0.0, "end": 0.0, "notes": []}
            out.append(cur)
        elif cur is None:
            continue
        elif line.startswith("Name ") and not cur["name"]:
            cur["name"] = line[5:].strip('"')
        elif line.startswith("Offset "):
            cur["offset"] = float(line.split()[1])
        elif line.startswith("RealEndTime "):
            cur["end"] = float(line.split()[1])
        elif line.startswith("MidiEvents {"):
            in_ev = True
        elif in_ev and line.startswith("Events "):
            v = line.split()[1:]
            for i in range(0, len(v) - 2, 3):
                msg = int(v[i])
                if msg & 0xF0 == 0x90:
                    cur["notes"].append((float(v[i + 1]), float(v[i + 2]), (msg >> 8) & 0x7F, msg >> 16 & 0x7F))
        elif in_ev and line == "}":
            in_ev = False
        elif line.startswith("Note ") and not in_ev:
            cur.setdefault("chords", []).append(list(map(int, line.split()[1:4])))
        elif line.startswith("No3 ") and cur.get("chords") and len(cur["chords"][-1]) == 3:
            cur["chords"][-1].append(int(line.split()[1]))
    return out


def chord_name(r, b, minor, no3=0):
    s = NAMES[r] + ("5" if no3 else "m" if minor else "")
    return s + (f"/{NAMES[b]}" if b not in (r, -1) else "")


def instrument(state: str) -> str:
    m = re.search(r'soundlib "([^"]*)" "([^"]*)"', state)
    setup = re.search(r"instrumentsetup \{\n(.*?)\n\}", state, re.S)
    return f"{m.group(2) if m else '?'} ({m.group(1) if m else '?'}); " + (
        ", ".join(l.replace('"', "") for l in setup.group(1).splitlines()) if setup else "")


def cmd_dump(a):
    state = load_state(a.file)
    print("instrument:", instrument(state))
    for k in ("Transpose", "transpose", "KeySign"):
        hits = [l for l in state.split("\n") if l.split(" ")[0] == k]
        if hits:
            print(f"{k}: {hits[:3]}")
    for lp in loops(state):
        print(f"\n{lp['name']!r} at beat {lp['offset']:g}, {lp['end']:g} beats, {len(lp['notes'])} notes")
        chords = {}
        for s, e, n, v in lp["notes"]:
            chords.setdefault(round(s, 2), []).append(n)
        for s, ns in list(chords.items())[: a.limit]:
            print(f"  beat {s:>7g}  " + " ".join(note_name(n) for n in sorted(ns)))
        # Each chord appears twice (Chord and its OrgChord): show the first of each pair.
        cl = lp.get("chords", [])[::2]
        if cl:
            print("  chord list: " + " ".join(chord_name(*c) for c in cl[: a.limit]))


CHORD_RE = re.compile(r"^([A-G][#b]?)(m(?!aj))?([^/]*)(?:/([A-G][#b]?))?$")


def chord_fields(symbol, capo):
    """'Cm/G' -> (root pc, bass pc, minor, no3) for EZkeys' 'Note root bass minor' and 'No3'.
    Extensions (7, sus, add9) aren't written yet: they need EZkeys' ChordParts codes."""
    m = CHORD_RE.match(symbol)
    if not m:
        sys.exit(f"can't read chord symbol {symbol!r}")
    root, minor, rest, bass = m.groups()
    if rest not in ("", "5"):
        sys.exit(f"{symbol}: only major, minor and 5 chords (with any bass) are written so far")
    r = (scaler3.PITCH[root] - capo) % 12
    b = (scaler3.PITCH[bass] - capo) % 12 if bass else -1  # -1 = no separate bass note
    return r, b, 1 if minor else 0, 1 if rest == "5" else 0


def chord_block(symbol, start, end, capo):
    """One Chord block, laid out as EZkeys writes its own analysis (👁 2026-12-05): a minor chord
    is the minor flag plus ChordParts 6, and a 5 chord is stored as minor with No3 1."""
    return ["Chord {", *chord_body(symbol, start, end, capo), "OrgChord {", *chord_body(symbol, start, end, capo), "}", "}"]


def chord_body(symbol, start, end, capo):
    r, b, minor, no3 = chord_fields(symbol, capo)
    if no3:
        minor = 1
    parts, scale = ("6 ", 5 if no3 else 2) if minor else ("", 11)
    return [f"Note {r} {b} {minor}", f"TTime {start:g} 0 {end:g} 0", "IsSelected 0", "UserCorrected 0",
            "Inversion " + " ".join(["0"] * 16), "UseAutoInversion 1", "UseScaleMode 0", f"CurrentScale {scale}",
            "ScaleModeWillChangeMidi 0", "KeepRightHand 0", "CleanChord 0", "IsArp 0",
            "KeySign 0 1 0 0 0", f"ChordParts {parts}", "IsValid 1", "ReanalyzeMe 0", f"No3 {no3}",
            "Transition Off", "BassNoteLocked 0", "DatabasePath  {", "}"]


def loop_block(index, name, offset, chords, velocity, symbols=None, capo=0):
    """chords: [(notes, beats)] from the loop's start. One block chord per entry.
    symbols: the chord names, one per entry, for the chord list."""
    trip, pos = [], 0.0
    for notes, beats in chords:
        for n in notes:
            trip.append(f"{0x90 | n << 8 | velocity << 16} {pos:g} {pos + beats * 0.98:g}")
        pos += beats
    end = pos
    events = [" ".join(trip[i:i + 60]) for i in range(0, len(trip), 60)]
    seq = lambda tag: [f"{tag} {{ ", f"EndTime {end:g}", *(f"Events {e} " for e in events),
                       "KeySign 0 1 0 0 0", "TimeSig 4 4 0", "Tempo 120 0 0", "}"]
    chord_list = []
    if symbols:
        chord_list, pos = ["ClearChordLists", "ChordList {"], 0.0
        for sym, (_, beats) in zip(symbols, chords):
            chord_list += chord_block(sym, pos, pos + beats, capo)
            pos += beats
        chord_list.append("}")
    return [f"MidiLoop {index} {{", f'Name "{name}"', f"RealEndTime {end:g}", "StartTime 0",
            f"EndTime {end:g}", f"Offset {offset:g}", "Velocity 0", "ClearNotes",
            *seq("MidiEvents"), *seq("MidiSequence"),
            "Type 1", "UserEdit 0", "AnalyzeWithSustain 1", *chord_list, "TimeSig 4 4", "Mute 0",
            "DatabasePath  {", "}", "Selected 0", "Ostinato 0", f'ExtraDisplayName "{name}"', "}"], end


def drop_block(lines, opener):
    """Remove every top-level block that starts with the line `opener`."""
    out, i = [], 0
    while i < len(lines):
        if lines[i] == opener:
            depth = 0
            while i < len(lines):
                depth += lines[i].count("{") - lines[i].count("}")
                i += 1
                if depth == 0:
                    break
            continue
        out.append(lines[i]); i += 1
    return out


def cmd_write(a):
    spec, sections, timeline = scaler3.load_spec(a.spec)
    by_name = {n: c for n, c, _ in sections}
    names = {s["name"]: [c.rpartition(":")[0] for c in s["chords"]] for s in spec["sections"]}
    template = load_state(a.template)
    lines = template.split("\n")
    st, end = song_track(lines)
    body = lines[st + 1:end]
    first = next((i for i, l in enumerate(body) if re.match(r"MidiLoop \d+ \{", l)), len(body))
    head = [l for l in body[:first] if not l.startswith("SongPart ")]
    # Anything after the loops inside the Song Track is kept (none seen so far).
    depth, tail_from = 0, first
    for i in range(first, len(body)):
        depth += body[i].count("{") - body[i].count("}")
        if depth == 0 and body[i] == "}":
            tail_from = i + 1
    tail = body[tail_from:] if first < len(body) else []
    tail = drop_block(tail, "ChordPanel {")

    # The Song Track's ChordPanel is the chord track EZkeys shows: every chord, at its position in
    # the song (👁 2026-12-05). The chord lists inside the loops alone don't show.
    panel, at = ["ChordPanel {", "ClearChords"], 0.0
    for name in timeline:
        for sym, (_, beats) in zip(names[name], by_name[name]):
            panel += ["ChordInfo {", *chord_body(sym, at, at + beats, a.capo), "}"]
            at += beats
    panel.append("}")
    tail = panel + tail

    blocks, pos = [], 0.0
    for i, name in enumerate(timeline):
        if name not in by_name:
            sys.exit(f"timeline names unknown section {name!r}")
        chords = [([n - a.capo for n in notes], beats) for notes, beats in by_name[name]]
        block, length = loop_block(i, name, pos, chords, a.velocity, names[name], a.capo)
        blocks += block
        pos += length
    head = [f"TrackLength {pos:g}" if l.startswith("TrackLength ") else l for l in head]
    parts, at = [], 0.0
    for i, name in enumerate(timeline):
        length = sum(b for _, b in by_name[name])
        parts.append(f"SongPart {at:g} {at + length:g} {i % 5 + 1} 0")
        at += length
    k = next((j + 1 for j, l in enumerate(head) if l == "ClearSongParts"), None)
    if k is None:
        sys.exit("template's Song Track has no ClearSongParts line; not writing")
    head[k:k] = parts
    if not any(l.startswith("TrackName ") for l in head):
        head.append(f'TrackName "{spec.get("title", "Song")}"')
    state = "\n".join(lines[:st + 1] + head + blocks + tail + lines[end:])

    check = loops(state)
    notes = sum(len(lp["notes"]) for lp in check)
    print(f"{spec.get('title', a.spec.stem)}: {len(check)} loops, {notes} notes, {pos:g} beats; "
          f"capo {a.capo}; instrument {instrument(template)}")
    if a.dry_run:
        return
    for out in [a.out] + ([a.also] if a.also else []):
        if out.suffix == ".aupreset":
            wrapper = a.wrapper or (a.template if a.template.suffix == ".aupreset" else None)
            if not wrapper:
                sys.exit("writing .aupreset needs an .aupreset TEMPLATE or --wrapper")
            save_new(out, wrap(state, out.stem, wrapper))
        else:
            save_new(out, state.encode(ENC))


def cmd_mid(a):
    import mido
    spec, sections, timeline = scaler3.load_spec(a.spec)
    by_name = {n: c for n, c, _ in sections}
    tpb = 960
    ev, pos = [], 0.0  # (tick, order, message); note-offs sort before note-ons at the same tick
    for name in timeline:
        if name not in by_name:
            sys.exit(f"timeline names unknown section {name!r}")
        ev.append((round(pos * tpb), 0, mido.MetaMessage("marker", text=name)))
        for notes, beats in by_name[name]:
            on, off = round(pos * tpb), round((pos + beats) * tpb) - 1
            for n in notes:
                ev.append((on, 2, mido.Message("note_on", note=n - a.capo, velocity=a.velocity)))
                ev.append((off, 1, mido.Message("note_off", note=n - a.capo, velocity=0)))
            pos += beats
    ev.sort(key=lambda e: (e[0], e[1]))
    mf = mido.MidiFile(ticks_per_beat=tpb)
    tr = mido.MidiTrack(); mf.tracks.append(tr)
    title = spec.get("title", "Song") + (f" (capo {a.capo})" if a.capo else "")
    tr.append(mido.MetaMessage("track_name", name=title))
    tr.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    last = 0
    for tick, _, msg in ev:
        tr.append(msg.copy(time=tick - last)); last = tick
    tr.append(mido.MetaMessage("end_of_track", time=0))
    if a.out.exists():
        sys.exit(f"refusing to overwrite {a.out}")
    mf.save(str(a.out))
    print(f"wrote {a.out}: {title}, {pos:g} beats, {sum(1 for e in ev if e[1] == 2)} notes, "
          f"sections {', '.join(timeline)}")


def cmd_unwrap(a):
    save_new(a.out, load_state(a.input).encode(ENC))


def cmd_wrap(a):
    save_new(a.out, wrap(load_state(a.input), a.out.stem, a.wrapper))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(required=True)
    d = sub.add_parser("dump"); d.add_argument("file", type=Path)
    d.add_argument("--limit", type=int, default=16); d.set_defaults(fn=cmd_dump)
    w = sub.add_parser("write")
    w.add_argument("spec", type=Path); w.add_argument("template", type=Path); w.add_argument("out", type=Path)
    w.add_argument("--also", type=Path); w.add_argument("--wrapper", type=Path)
    w.add_argument("--capo", type=int, default=0); w.add_argument("--velocity", type=int, default=80)
    w.add_argument("--dry-run", action="store_true"); w.set_defaults(fn=cmd_write)
    m = sub.add_parser("mid"); m.add_argument("spec", type=Path); m.add_argument("out", type=Path)
    m.add_argument("--capo", type=int, default=0); m.add_argument("--velocity", type=int, default=80)
    m.set_defaults(fn=cmd_mid)
    u = sub.add_parser("unwrap"); u.add_argument("input", type=Path); u.add_argument("out", type=Path); u.set_defaults(fn=cmd_unwrap)
    r = sub.add_parser("wrap"); r.add_argument("input", type=Path); r.add_argument("out", type=Path)
    r.add_argument("--wrapper", type=Path, required=True); r.set_defaults(fn=cmd_wrap)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
