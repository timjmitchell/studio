---
unit: scaler-3
apps: ["Scaler 3"]
tags: [scaler, scaler-3, chords, progressions, arrange, s3p]
---

# Scaler 3 setup

This is Tim's setup of Scaler 3, the chord, progression and arrangement tool. It runs as a
standalone app and as a plug-in in Logic. It is the starting point for an agent that reads
Scaler 3 presets or writes a song's chords and timings into one.

- **Unit:** `scaler-3` ([inventory](../inventory/software.toml)), Scaler 3.4.0 (standalone `Scaler 3.app`, AU, VST, VST3, AAX) on the Mac Studio
- **Product:** Scaler Music Scaler 3. Manual: [Scaler 3 User Guide](../manuals/plugins/Scaler-3-User-Guide.md) (2026-11, for 3.4.0)
- **Agents:** [agents/scaler/](../../agents/scaler/README.md) (`scaler3.py`: dump a preset, write a song from a progression TOML)
- **Hosted by:** [Logic Pro](logic-pro.md), or the standalone app
- **Related:** [Scaler 2 setup](scaler-2.md). Scaler 3 imports Scaler 2 chord sets and shares its scale ids

These notes cover where Scaler 3 keeps its files, how its presets are built, and how to write a
song into one. Scaler Music doesn't document the file formats; everything about them is read from
Tim's own files.

Claims are marked by how much to trust them: ✅ documented (manual) · 👁 observed in Tim's
files · 🔶 inferred · 🧪 tested (with date) · ❓ to test.

## 1. Where things live (👁 2026-12-04)

| What | Path | Format |
|---|---|---|
| Presets (Scaler's own Presets menu, standalone and plug-in) | `~/Library/Scaler Music/Scaler 3/Presets/User/*.s3p`; factory templates in `Presets/Template/` | Binary state (§2) |
| AU presets (Logic: plugin header → preset menu) | `~/Library/Audio/Presets/Scaler Music/Scaler 3/*.aupreset` | XML plist; `jucePluginState` holds the same bytes as an `.s3p` |
| User chord sets, including imported Scaler 2 sets | `~/Library/Scaler Music/Scaler 3/ChordSets/` | Scaler 2 chord set XML ✅ (guide, "Section A") |
| Sounds | `/Users/Shared/Scaler Music/Scaler 3/Sounds/` | FLAC |
| Settings | `~/Library/Scaler Music/Scaler 3/settings.pref`, `~/Library/Application Support/Scaler 3.settings` | |

An `.s3p` is the raw plug-in state, and an `.aupreset` wraps the same bytes for AU. So one
write gives both: the `.s3p` for the standalone app and Scaler's own Presets menu, and the
`.aupreset` for Logic's preset menu. Both loaded 🧪 2026-12-04.

## 2. Preset format (👁 2026-12-04)

The state has two layers. The outer layer is a JUCE ValueTree in binary form, after a 16-byte
header `SCLR30000001.001`. Its root `scaler3_state` holds UI settings, `PARAM` and
`hidden_param` entries, and these children that matter:

- `AdditionalBrowseParameters`: `SelectedScaleUuid`, the scale shown on the Browse page.
- `AdditionalCreateParameters`: `SketchLabels`, the seven Sketch Lane names, comma-separated.
- `Sequencer`: three base64 strings, `Project`, `Playback` and `Transport`.

Each `Sequencer` string decodes to a 64-character SHA-256 hex digest of the rest, followed by a
typed key/value tree. Keys are length-prefixed strings; each value has a 4-byte type code:

| Code | Type | Code | Type |
|---|---|---|---|
| 1 | bool (1 byte) | 7 | string (8-byte length + UTF-8) |
| 2 | int8 | 8 | object (8-byte count + entries) |
| 3 | int32 | 9 | array of objects (8-byte count) |
| 4 | uint32 | 11 | bytes (8-byte length) |
| 5 | float32 | 12 | int32 array (8-byte count) |
| 6 | float64 | 13 | uuid string (as 7) |

`Project` holds the music:

- `properties.scaleId`: the scale, as a Scaler 2 style id pair (§4).
- `arrangements`: 17 of them, each with one track and a list of clips. `arrange` is the Main
  Track; `Sketch 1` to `Sketch 7` are the Sketch Lanes. The others are `chord_set`,
  `scale_chord_set`, `analyse`, `Colors 1`–`5` and `Explore `.
- A chord is a clip whose `clipContent.notes` lists its MIDI notes. The track's
  `attachedClips` place each clip in time: `timeInterval.timeStart` and `timeLength` in ticks,
  960 per beat (3840 = one bar of 4/4).
- `transforms`: per-clip settings (octave, inversion, velocity, voice grouping, density) and a
  `masterTransform` that names the clip's arrangement, track and clip. Three transforms are
  global and shared by every clip (voice grouping, performances, humanize).

`Transport` holds only the loop (`is_looping`, `loop_start`, `loop_end`). Tempo isn't stored;
Scaler 3 follows the host, or its own transport in the standalone app.

## 3. Main Track and Sketch Lanes

The Main Track on the Arrange Page is a full timeline: chords sit at any start and length ✅
(guide, "Arrange Page"). Dragged-in chords take the Chord Duration, 1 bar by default ✅.

With DAW Sync on, Scaler follows the host's transport and bar position ✅ (guide, "DAW Sync"),
so Main Track bar 1 plays at Logic bar 1. When a song starts later on a project's tempo map, its
Main Track has to start at that bar too. The progression's `start_bar` does this: Car's Main
Track starts at bar 11 (beat 40), where the song starts on Tim's tempo map (2026-12-06). A loop
region set in Scaler maps the host's timeline onto the loop instead ✅; Car's preset has none.
Sketch Lanes have no timeline position. Whether a lane played with DAW Sync starts on the
host's bar grid is still to test ❓; Car's sections all start on odd bars, so its 2-bar lane
loops line up with them if it does.

The Sketch page has seven Sketch Lanes of up to eight chords each, meant for the sections of a
song ✅ (guide, "Sketch"). Section C's selector lists "Main Track" and then each lane by its
name (Intro, Verse, Chorus, …), so a named lane works like a pattern tab in Scaler 2 🧪
2026-12-04.

A lane plays each chord for the Chord Duration ✅, which is 4 beats (1 bar) by default (Tim,
2026-12-04). Tim set it to 1 beat on 2026-12-05. It's a global setting, saved as
`globalPlayback_chordDuration` (a double, in beats) in `settings.pref` 👁, and a song's
`lane_beats` should match it. A lane chord has no length of its own ✅ (guide, "Working with
Chords"), so a chord that lasts longer is written into the lane more than once: in The Killing
Moon's Verse lane (at 4 beats), Em for 8 beats is Em, Em. `scaler3.py` does this from
`lane_beats` in the progression TOML, and refuses chords that don't divide evenly or lanes over 8
chords.

At 1 beat a lane's 8 slots last 2 bars, so a lane holds a section's loop only when it fits in 2
bars. A lane can instead list each chord once, as a palette for binding and triggering; pressed
Play, it runs through the chords at 1 beat each, not in the song's rhythm. For Car, Tim chose
loops where they fit and palettes for the rest (2026-12-06). Chord Duration also sets the length
of chords added to the Main Track, but chords already there keep their own lengths ✅ (guide,
"Chord Duration").

Tim's layout for a song (2026-12-04): the whole song in order on the Main Track with real chord
lengths, and each section's chord loop in its own Sketch Lane, named after the section.

The Arrange Page also has Scenes ✅ (guide, "Scenes"), which group Main Track clips into named
sections that can be moved, duplicated and looped. The writer doesn't create them yet ❓.

## 4. Scales

Scaler 3 uses the same scale id pairs as Scaler 2: a preset written with Scaler 2's G major
pair loaded as G major 🧪 2026-12-04. A pair is `<root id>,<scale type id>`.

The Scaler 3 binary (`Scaler 3.app/Contents/MacOS/Scaler 3`) embeds JSON tables 👁 2026-12-05:
the 12 roots (`pitch`, `name`, `uuid`) and the scale types (`MAJOR` = `92345c1c…`, with its
modes). Its E and G uuids match the E phrygian and G major pairs, and the E♭ major pair built
from it loaded as "D#/Eb Major" 🧪 2026-12-05. The natural minor type is `Minor scale` (`b9bb825f…`, alternative names Aeolian mode and
Natural Minor) 👁 2026-12-05. `ROOTS` and `SCALES` in `agents/scaler/scaler3.py` hold all 12
major and minor keys; other scale types are still to read from the
binary ❓.

Global Controls **Semi − +** transposes the chords shown in Section C (the Main Track or a
Sketch Lane) by semitones ✅ (guide, "Semi - +"), and the chord names follow: one step down
turned E♭maj into Dmaj 🧪 2026-12-05. So the sound and the names always move together.

Scaler presets stay in the song's concert key, and any transposition is done in Scaler with
Semi, not by transposing the instruments it plays (Tim, 2026-12-06). For Car, Semi stays at 0.
This replaces the written-key presets of 2026-12-05 (`scaler3.py write --capo N`, with the
instruments transposed up N in Logic), such as `Car capo 1`; `--capo` stays in the script but
isn't the method. Whether Semi applies to each lane separately is still to test ❓, and so is
where it's saved: the per-chord `semitonesModifierTransform` exists in the preset, but no global
one was seen at 0 ❓. For a half-step-down song, the fretboard's tuning (Guitar Settings) may show
the written shapes ❓.

## 5. Writing a song (🧪 2026-12-04)

`uv run agents/scaler/scaler3.py write SPEC TEMPLATE OUT --also OUT2` copies a template saved
by Scaler 3, clears its Main Track and Sketch Lanes, and writes the song from a progression TOML
(format in [agents/scaler/README.md](../../agents/scaler/README.md)). The template needs at least
one chord on its Main Track, because new chords are built from it.

Car followed on 2026-12-05 (G minor, Tim's low inversions, lanes at 1 beat per chord) and
loaded in Logic 🧪 2026-12-05 (the `Car capo 1` version). `Car` was rewritten on 2026-12-06 in
concert G minor with timed loops in its lanes (§3).

Mama, I'm Coming Home followed on 2026-12-05 (E♭ major, half-step-down shapes, 102 chords
over 290 beats, 7 lanes); it loaded in Logic on the Sections track (the template calls it the Song track now).

The first song done this way is The Killing Moon
([song doc](../../music/one-man-band/the-killing-moon/the-killing-moon.md),
[progression.toml](../../music/one-man-band/the-killing-moon/progression.toml)), written from
`test-scaler3-preset.aupreset`. It loaded in Logic and in the standalone app, in G major.
