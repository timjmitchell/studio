---
unit: scaler-2
apps: ["Scaler 2", "ScalerSettings"]
tags: [scaler, scaler-2, chords, chord-sets, progressions]
---

# Scaler 2 setup

This is Tim's setup of Scaler 2, the chord and progression plug-in, hosted in Logic. It is the
starting point for an agent that reads Scaler presets or writes a song's chords into one.

- **Unit:** `scaler-2` ([inventory](../inventory/software.toml)), Scaler 2.9.1 (AU and VST3) on the Mac Studio
- **Product:** Plugin Boutique Scaler 2. Manual: [Scaler 2 manual](../manuals/plugins/Scaler-2-Manual.md) (written for 2.7; the installed version is newer)
- **Agents:** none yet. Presets so far were written by hand-run scripts (§5)
- **Hosted by:** [Logic Pro](logic-pro.md)
- **Related:** Scaler 2 has no standalone app (`ScalerSettings.app` only edits settings); the standalone is Scaler 3 (`scaler-3`). Scaler 3 imports Scaler 2 chord sets from `~/Library/Scaler Music/Scaler 3/ChordSets/` ✅ (Scaler 3 guide, "Section B"). Its presets are decoded and written by `agents/scaler/scaler3.py`; see the [Scaler 3 setup](scaler-3.md)

These notes cover where Scaler 2 keeps its files, how the presets are built, and how to write a
song's chords into one. Plugin Boutique doesn't document the file formats; everything about them
is read from Tim's own files.

Claims are marked by how much to trust them: ✅ documented (manual) · 👁 observed in Tim's
files · 🔶 inferred · 🧪 tested (with date) · ❓ to test.

## 1. Where things live (👁 2026-12-04)

| What | Path | Format |
|---|---|---|
| AU presets (Logic: plugin header → preset menu) | `~/Library/Audio/Presets/Plugin Boutique/Scaler 2/*.aupreset` | XML plist; the key `jucePluginState` holds the full Scaler state (§2) |
| User chord sets (Browser → User) | `/Users/Shared/Plugin Boutique/Scaler2/Sets/` | XML (§6) |
| Built-in sounds | `/Users/Shared/Plugin Boutique/Scaler2/Sounds/` | FLAC |
| Global settings | `~/Library/Application Support/Plugin Boutique/Scaler2/Scaler2.settings` | XML; holds the version, not the default chord duration |
| Account data | `~/Library/Application Support/Plugin Boutique/Scaler2/Scaler2.data` | XML; holds Tim's account email, so never copy it into the repo |

The built-in scale, chord set and voicing libraries are compiled into the plug-in and aren't
readable files.

An `.aupreset` works like an SD3 `.aupreset`: it is a separate wrapper for using Scaler as an
AU plug-in, as in Logic, or in Ableton Live when Scaler is added as AU. It doesn't load in a
VST3 instance. A session saved from Scaler's own menu
(`Sets/<name>/<name>-Session-<date>.xml`) holds the same `<Scaler>` XML as the preset's
`jucePluginState` 👁, and Scaler opens it in any host and plug-in format 🔶. Treat the session
file as the master copy, and make the `.aupreset` from it for Logic.

## 2. Preset format (👁 2026-12-04)

An `.aupreset` is an Apple plist. Its `jucePluginState` value is a JUCE state block:

- the 4 bytes `VC2!`,
- the length of the XML as a 4-byte little-endian integer,
- the XML itself, starting `<?xml …?> <Scaler version="2.9.1r2">`,
- one NUL byte.

The XML has one `<ScalerState>` with a child per part of the UI (`DisplayState`,
`PlaybackState`, `VoicingState`, `ProgressionState` and so on), then `<ProgressionContent>`, which
holds the chords:

```xml
<ProgressionContent selectedTabNum="0" isEditingIndex="-1" isEditingTabNum="-1" isLooping="1">
  <ProgressionPattern tabIdx="0" tabName="Intro">
    <ProgressionSlot … durationCoefficient="2.0" repeat="1" … groupId="1" idx="0" tabIdx="0">
      <PlayableItem isUsingCustomVelocity="0">
        <MidiNote number="47" velocity="89"/> …
      </PlayableItem>
    </ProgressionSlot>
    <ProgressionSlot … idx="3" tabIdx="0"/>   ← an empty slot is self-closing
    …8 slots per pattern
  </ProgressionPattern>
  …one ProgressionPattern per tab
</ProgressionContent>
```

- A session holds up to 7 patterns of up to 8 chords each ✅ (manual, "Working with patterns").
  Each pattern is a tab in Section C, and `tabName` is the name shown on it.
- A chord is the exact list of MIDI notes in its `PlayableItem`, so a voicing such as a guitar
  shape survives as written.
- The slot attributes `octave`, `inversion` and `semitoneDelta` are the Edit Playback View's
  voicing controls ✅.
- `<PlaybackState tempo="…">` holds the session tempo.

Scaler 2.9.1 opens presets saved by 2.7.0 and re-saves them in its own format. The new format
adds `isUsingCustomVelocity` to `PlayableItem` and `passages…` attributes to each slot 🧪
2026-12-04.

## 3. Chord timing

Each slot's **Duration** (`durationCoefficient`) multiplies the default chord duration, and
**Repeat** (`repeat`) sets how many times the chord plays ✅ (manual, Edit Playback View →
Timings).

Tim's default chord duration is **2 beats**, so Duration ×1 is 2 beats, ×2 is one bar of 4/4
and ×4 is two bars (Tim, 2026-12-04). The default isn't stored in presets or in
`Scaler2.settings` 👁, so check it in Scaler's Playback menu if it might have changed.

To hold a chord for two bars, set Duration ×4 and Repeat ×1. Duration ×2 with Repeat ×2 should
instead replay the chord at the start of each bar 🔶.

## 4. Scales

A scale is stored as a pair of IDs, `"<id>,<id>"`. The session's scale is
`DisplayState selectedScale`; each slot also carries an `expressionScaleId`.

| Scale | ID pair | Source |
|---|---|---|
| G major | `2e88c13b77fd4677a5aaab3b891467ed,92345c1c9f7049c7b65fbd1f80e30451` | Tim set it in `killing-moon2` 👁 2026-12-04 |
| E Phrygian | `e9e30a0e2d8b43f08801f8ac9e202093,8cb35132182f4ce493924a17efb99801` | Shown when loading a preset copied from `savior` 👁 2026-12-04 |

The first ID is probably the root and the second the scale type 🔶. Several of Tim's presets
pair other first IDs with `92345c1c…`, which would make those major keys too. To decode more
pairs, set one scale in Scaler, save a preset, and read `selectedScale`.

Setting the scale in Scaler changed only `selectedScale`. The slots kept their old
`expressionScaleId` values 👁, so what that per-slot scale controls is still unknown ❓.

## 5. Writing a song into a preset (🧪 2026-12-04)

This layout is the one Tim confirmed for a song: one pattern per song section, named after the
section, holding that section's chord loop. Each chord's Duration comes from the chart or a
Guitar Pro file, and Repeat stays at ×1.

To write one:

1. Copy one of Tim's presets as a template, so every setting is one Scaler has saved. Change only
   `<ProgressionContent>`, the plist `name`, and, once the scale's ID pair is known, `selectedScale`.
2. Build each filled slot from the template's first filled slot, with new `MidiNote`s, `idx`,
   `tabIdx` and `durationCoefficient`. Build each empty slot from the template's empty slot.
3. Rewrite the `VC2!` header with the new XML length and keep the trailing NUL.
4. Write to a new file name. Before updating a preset that was written earlier, check Scaler
   hasn't re-saved it since, and back up the old version.
5. Read the file back and list each tab's chords and durations, then load it in Scaler.

The same XML, without the plist and the `VC2!` header, can be saved as a session file in
`Sets/` for hosts that don't use AU ❓ (not yet tested).

The first song done this way is The Killing Moon
([song doc](../../music/one-man-band/the-killing-moon/the-killing-moon.md)). Tim loaded it and
set the scale to G major in Scaler, saving `killing-moon2.aupreset`. Copies of both presets are in the
song's [scaler2/](../../music/one-man-band/the-killing-moon/scaler2/) folder.

| Tab | Chords and Duration (×1 = 2 beats) |
|---|---|
| Intro | Bm ×2 · Bm/A ×2 · G ×4 |
| Verse | Em ×4 · C ×4 |
| Chorus | G ×2 · Cm ×2 |
| Solo 1 | Bm ×2 · Bm/A ×2 · G ×2 · Em ×2 |

## 6. Chord set files (👁 2026-12-04)

A user chord set is a small XML file: a `<CHORDSET version="2" uuid="…">` holding one `<CHORD>`
per chord, each a list of `<NOTE MIDI="…"/>`. A set saved from a session can be one file per
pattern, named `<set>-<n>-Pattern <n>.xml`, inside a folder named after the set.

To pick up files added to the folder directly, choose User → Refresh List in the Browser ✅
(manual, "Chord sets"). A chord set has chords only; timings, tab names and the scale need a
preset.
