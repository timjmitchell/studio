# EZkeys

This agent writes a song's chords into EZkeys 2, from the same `progression.toml` that drives
Scaler 3. It writes a MIDI file to drag onto the EZkeys Song Track, or an `.ezk2p` project or
`.aupreset` built from a template.

- **Status:** first pass, 2026-12-05. The MIDI file for Car was written and read back 🧪. A
  project written from the Carry On template reads back correctly, but hasn't been loaded in
  EZkeys yet ❓.
- **User note:** [EZkeys 2](../../data/user-notes/ezkeys-2.md) (file format, where things live)
- **Script:** `ezkeys.py` (needs `mido` for `mid`). Usage is in its docstring. It reads the
  progression with `agents/scaler/scaler3.py`'s parser, so voicings and sections mean the same
  thing in both.

## Example

```sh
# MIDI for an instance transposed up 1 semitone (Car: written in F# minor, sounds in G minor)
uv run agents/ezkeys/ezkeys.py mid music/one-man-band/car/progression.toml \
  music/one-man-band/car/car-capo1-chords.mid --capo 1

# A project from a template, then read it back
uv run agents/ezkeys/ezkeys.py write music/one-man-band/car/progression.toml \
  "$HOME/Library/Audio/Presets/Toontrack/EZkeys 2/Carry On.aupreset" OUT.ezk2p --capo 1 --dry-run
uv run agents/ezkeys/ezkeys.py dump OUT.ezk2p
```

Writes refuse to overwrite. The chords are held block chords at velocity 80, at the lengths in
the progression; EZkeys' own grooves and its chord-driven playing are separate.
