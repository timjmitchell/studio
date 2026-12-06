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

The Sketch page has seven Sketch Lanes of up to eight chords each, meant for the sections of a
song ✅ (guide, "Sketch"). Section C's selector lists "Main Track" and then each lane by its
name (Intro, Verse, Chorus, …), so a named lane works like a pattern tab in Scaler 2 🧪
2026-12-04.

A lane plays each chord for the Chord Duration ✅, which is 4 beats (1 bar) by default (Tim,
2026-12-04). So a chord that lasts longer is written into the lane more than once: in The Killing
Moon's Verse lane, Em for 8 beats is Em, Em. `scaler3.py` does this from `lane_beats` in the
progression TOML, and refuses chords that don't divide evenly or lanes over 8 chords.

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
from it loaded as "D#/Eb Major" 🧪 2026-12-05. `ROOTS` and `SCALES` in
`agents/scaler/scaler3.py` hold all 12 major keys; other scale types are still to read from the
binary ❓.

Global Controls **Semi − +** transposes the Main Track and Sketch Lanes by semitones, and the
chord names follow: one step down turned E♭maj into Dmaj 🧪 2026-12-05. So it can't show
written-key names while sounding concert pitch. For a half-step-down song, the fretboard's tuning
(Guitar Settings) may show the written shapes instead ❓. Where Semi is saved is still to find:
the per-chord `semitonesModifierTransform` exists in the preset, but no global one was seen at 0 ❓.

## 5. Writing a song (🧪 2026-12-04)

`uv run agents/scaler/scaler3.py write SPEC TEMPLATE OUT --also OUT2` copies a template saved
by Scaler 3, clears its Main Track and Sketch Lanes, and writes the song from a progression TOML
(format in [agents/scaler/README.md](../../agents/scaler/README.md)). The template needs at least
one chord on its Main Track, because new chords are built from it.

Mama, I'm Coming Home followed on 2026-12-05 (E♭ major, half-step-down shapes, 102 chords
over 290 beats, 7 lanes); it loaded in Logic on the Sections track.

The first song done this way is The Killing Moon
([song doc](../../music/one-man-band/the-killing-moon/the-killing-moon.md),
[progression.toml](../../music/one-man-band/the-killing-moon/progression.toml)), written from
`test-scaler3-preset.aupreset`. It loaded in Logic and in the standalone app, in G major.
