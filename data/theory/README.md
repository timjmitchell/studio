# Theory data

This folder holds the music theory an agent needs to work out keys, written keys, modes, scale
positions and chord shapes, as TOML. It is the notation view: what is theoretically correct.
How Tim thinks about it (the advice view) and the concepts behind both are in
[docs/theory/](../../docs/theory/).

| File | What |
|---|---|
| [modes.toml](modes.toml) | The seven modes: degrees, bright-to-dark ranking, parent major and relative minor, the note to lean on, and Tim's wording |
| [scales.toml](scales.toml) | Pentatonics, blues, harmonic and melodic minor, harmonic major |
| [chords.toml](chords.toml) | Chord qualities: formula, optional degrees, chart symbols |
| [voicings.toml](voicings.toml) | Common guitar voicings (open, CAGED, barre, 7ths, sus, add9, power, slash), low string first |
| [positions.toml](positions.toml) | The position systems (3NPS, 4NPS, CAGED, pentatonic boxes) and the rules for naming positions |
| [tunings.toml](tunings.toml) | Guitar and bass tunings, with their offset from standard for written keys |
| [keys.toml](keys.toml) | Key signatures, for spelling notes correctly |

## Conventions

- Degrees are written from the tonic or root: `1 2 3 4 5 6 7`, with `b` and `#` (`b3`, `#4`),
  and `9` for the ninth. Prose uses ♭ and ♯; data uses `b` and `#`.
- Voicings and tunings list strings from low to high. A voicing is one character per string
  (`xx0232`), or dash-separated when a fret is above 9 (`x-10-12-12-12-10`).
- Frets are counted from the capo. Positions and fretboard diagrams are generated from this data,
  not stored.
- Run `uv run scripts/check_theory.py` after any edit. It checks the modes, every voicing, the
  tunings and the key signatures against computed theory, and fails on any mismatch.

## What uses it

The [theory script](../../agents/theory/README.md) uses it to:

- move between concert key and written key for a given capo and tuning;
- draw scale positions (3NPS, 4NPS, pentatonic boxes; CAGED to come) as text fretboards, under every
  name each position goes by;
- name a voicing such as `xx0232` and draw its chord box, or list voicings for a chord;
- convert a chord chart to another capo or tuning and check charts against each other;
- estimate a key and mode from a chord chart, a Guitar Pro file
  ([scripts/gp_read.py](../../scripts/gp_read.py)) or a MIDI file
  ([scripts/midi_dump.py](../../scripts/midi_dump.py)), following
  [key analysis](../../docs/theory/key-analysis.md).
