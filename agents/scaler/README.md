# Scaler

This agent writes a song's chords and timings into Scaler presets, and reads them back. It
covers Scaler 3 so far; the Scaler 2 steps are documented but not yet scripted.

- **Status:** Scaler 3 write and dump work 🧪 2026-12-04 (The Killing Moon loaded in Logic and in
  the standalone app; Mama, I'm Coming Home loaded in Logic in E♭ major 🧪 2026-12-05). Scaler 2 presets were written by one-off scripts; the method is in the
  [Scaler 2 setup](../../data/user-notes/scaler-2.md) §5.
- **User notes:** [Scaler 3](../../data/user-notes/scaler-3.md) (file format, where things live),
  [Scaler 2](../../data/user-notes/scaler-2.md)
- **Script:** `scaler3.py` (stdlib only). Usage is in its docstring.

## Progression TOML

A song's chords live in `progression.toml` in its song folder, so the same file can drive
Scaler 2, Scaler 3 or a chart later. Voicings are written low string first, as on the
[Killing Moon chart](../../music/one-man-band/the-killing-moon/the-killing-moon-chords.md).

```toml
title = "The Killing Moon"
scale = "G major"                 # must be in SCALES in scaler3.py, or give scale_id = "<id>,<id>"
lane_beats = 4                    # Scaler 3 Chord Duration; lane chords longer than this repeat
# start_bar = 11                  # the DAW bar of the song's bar 1; the Main Track starts there
# tuning = ["Eb", "Ab", "Db", "Gb", "Bb", "Eb"]  # low → high; voicings are then shapes on this tuning

[voicings]                        # standard tuning; "x-10-12-12-12-10" for frets above 9
"Bm" = "x24432"
"G" = "355433"

[[sections]]                      # one Sketch Lane each (7 at most), named after the section
name = "Intro"
chords = ["Bm:4", "G:8"]          # chord:beats, as played on the Main Track
# lane = ["Bm", "G"]              # the Sketch Lane: one chord per Chord Duration (default: from chords)
# lane = ["Bm:2", "G:2"]          # a timed loop: each chord for its beats, repeated per Chord Duration
# lane = false                    # no Sketch Lane (Scaler 3 has 7); the section is still on the Main Track
# voicings = { "F" = "1332xx" }   # this section's own shapes, overriding [voicings]

# timeline = ["Intro", "Verse", "Chorus", "Verse"]   # Main Track order; default: each section once
```

Chord names are concert pitch. With a `tuning`, voicings are the shapes you play on that
tuning (the written key), so a half-step-down song can use its chart's E shapes and still sound
in E♭. Mama, I'm Coming Home ([progression.toml](../../music/one-man-band/mama-im-coming-home/progression.toml))
does this, and uses `lane` lists because its half-bar chords don't fit 1-bar lane chords.

## Example

```sh
uv run agents/scaler/scaler3.py write music/one-man-band/the-killing-moon/progression.toml \
  "$HOME/Library/Audio/Presets/Scaler Music/Scaler 3/test-scaler3-preset.aupreset" \
  "$HOME/Library/Scaler Music/Scaler 3/Presets/User/The Killing Moon.s3p" \
  --also "$HOME/Library/Audio/Presets/Scaler Music/Scaler 3/The Killing Moon.aupreset" --dry-run
uv run agents/scaler/scaler3.py dump "$HOME/Library/Scaler Music/Scaler 3/Presets/User/The Killing Moon.s3p"
```

Presets are written in the concert key, and Tim transposes in Scaler with Semi if needed
(2026-12-06, see the [user note](../../data/user-notes/scaler-3.md) §4). `--capo N` still writes a
written key: every note and the scale move down N semitones, and Scaler names the chords from
the notes (Car in G minor with `--capo 1` shows F♯ minor). The progression TOML stays in concert
pitch.

Writes refuse to overwrite. Run with `--dry-run` first, then without it, then `dump` the result.
