# /// script
# requires-python = ">=3.11"
# dependencies = ["mido"]
# ///
"""Write a song's sections as a MIDI file for Logic: one track per section, named after it.

Reads a progression TOML (agents/scaler/README.md). Each section in the timeline becomes its own
MIDI track holding that section's chords (block chords in their voicings) at its bars, and a marker
meta event at its start. Imported into Logic, each track becomes one region named after the
section, at its bar; markers are then made from the regions (data/user-notes/logic-pro.md §6.3,
"Bring in named sections" and "Markers from section regions"). No tempo is written, so the
project's own tempo map stays in charge.

Usage:
    uv run scripts/sections_mid.py SPEC OUT.mid [--start-bar N] [--capo N]
        --start-bar   the Logic bar where the song's bar 1 sits (default: the spec's start_bar, or 1)
        --capo        move every note down N semitones (default 0: concert pitch)

Refuses to overwrite OUT.
"""

import argparse
import importlib.util
import sys
from pathlib import Path

import mido

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("scaler3", ROOT / "agents" / "scaler" / "scaler3.py")
scaler3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(scaler3)

TPB = 960


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--start-bar", type=int)
    ap.add_argument("--capo", type=int, default=0)
    ap.add_argument("--velocity", type=int, default=70)
    a = ap.parse_args()
    if a.out.exists():
        sys.exit(f"refusing to overwrite {a.out}")

    spec, sections, timeline = scaler3.load_spec(a.spec)
    if a.start_bar is None:
        a.start_bar = int(spec.get("start_bar", 1))
    by_name = {n: c for n, c, _ in sections}
    offset = (a.start_bar - 1) * 4.0  # beats; the song is in 4/4

    mf = mido.MidiFile(type=1, ticks_per_beat=TPB)
    meta = mido.MidiTrack()
    mf.tracks.append(meta)
    meta.append(mido.MetaMessage("track_name", name=spec.get("title", "Song")))
    meta.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))

    pos, last_meta, rows = offset, 0, []
    for name in timeline:
        if name not in by_name:
            sys.exit(f"timeline names unknown section {name!r}")
        start = pos
        tick = round(start * TPB)
        meta.append(mido.MetaMessage("marker", text=name, time=tick - last_meta))
        last_meta = tick

        tr = mido.MidiTrack()
        mf.tracks.append(tr)
        tr.append(mido.MetaMessage("track_name", name=name))
        ev = []
        for notes, beats in by_name[name]:
            on, off = round(pos * TPB), round((pos + beats) * TPB) - 1
            for n in notes:
                ev.append((on, 1, mido.Message("note_on", note=n - a.capo, velocity=a.velocity)))
                ev.append((off, 0, mido.Message("note_off", note=n - a.capo, velocity=0)))
            pos += beats
        ev.sort(key=lambda e: (e[0], e[1]))
        last = 0
        for t, _, msg in ev:
            tr.append(msg.copy(time=t - last))
            last = t
        tr.append(mido.MetaMessage("end_of_track", time=0))
        bars = (pos - start) / 4
        rows.append(f"  {name:<12} bar {start / 4 + 1:>4g}  {bars:g} bars")
    meta.append(mido.MetaMessage("end_of_track", time=0))

    mf.save(str(a.out))
    print(f"wrote {a.out}: {len(timeline)} sections, song bar 1 at Logic bar {a.start_bar}, "
          f"ends at bar {pos / 4 + 1:g}" + (f", capo {a.capo}" if a.capo else ", concert pitch"))
    print("\n".join(rows))


if __name__ == "__main__":
    main()
