---
unit: ezkeys-2
apps: ["EZkeys 2"]
tags: [ezkeys, ezkeys-2, toontrack, keys, rhodes, piano, organ, song-track, ezk2p]
---

# EZkeys 2 setup

This is Tim's setup of EZkeys 2, Toontrack's keys instrument. Tim plays it as a plug-in in Logic,
for piano, Rhodes and organ parts. An agent can write a song's chords into it, as a MIDI file to
drag onto its Song Track or as a project with the chords already on the Song Track.

- **Unit:** `ezkeys-2` ([inventory](../inventory/software.toml)), EZkeys 2.1.5 (standalone `EZkeys 2.app`, AU, VST3) on the Mac Studio
- **Product:** Toontrack EZkeys 2. Manual: online only, at [toontrack.com/manual/ezkeys-2](https://www.toontrack.com/manual/ezkeys-2/). The PDF in `/Applications/Toontrack/Documentation` is a one-page link to it ([copy](../manuals/plugins/EZkeys-2-Operation-Manual.md)), so the manual isn't mirrored yet ❓
- **Agents:** [agents/ezkeys/](../../agents/ezkeys/README.md) (`ezkeys.py`: dump a project, write a song as MIDI or into a project)
- **Hosted by:** [Logic Pro](logic-pro.md), or the standalone app
- **Related:** [Superior Drummer 3 setup](superior-drummer-3.md), which uses the same file format; [Scaler 3 setup](scaler-3.md), which takes the same progression TOML

Claims are marked by how much to trust them: ✅ documented · 👁 observed in Tim's files ·
🔶 inferred · 🧪 tested (with date) · ❓ to test.

## 1. Where things live (👁 2026-12-05)

| What | Path | Format |
|---|---|---|
| Projects (Save Project) | `~/Music/EZkeys 2/*.ezk2p` (Carry On Not Say Anything More, Everything, Savior); one older one in `/Users/Shared/Toontrack/EZkeys 2/` | Plain text |
| AU presets (Logic: plugin header → preset menu) | `~/Library/Audio/Presets/Toontrack/EZkeys 2/*.aupreset` (Carry On, Everything1) | XML plist; `jucePluginState` holds the project text, ending in a NUL |
| Sound libraries | `/Volumes/RAID/Toontrack/EZKeys/` (the RAID must be mounted) | Toontrack sound data |
| MIDI exported from the Song Track | `/Users/Shared/Toontrack/EZkeys 2/*.mid` | Standard MIDI, with a `.midezkeys2trackinfo` file beside each |
| MIDI and grooves databases | `~/Library/Application Support/Toontrack/EZkeys 2/MidiDB`, `OnlineMidi/` | SQLite |
| Settings | `~/Library/Preferences/com.toontrack.ezkeys2.plist`; library configs in `/Library/Application Support/Toontrack/EZkeys 2/LibConfigs/` | |

The installed sound libraries are Session Grand (`EZK2-SessionGrand`, the Fazi grand), Session
Organ, Soul Roads One and Soul Roads Two (Rhodes). The LibConfigs folder also lists EZX
libraries (Mark I, 200A, Clavinet, Pianet and others) that aren't on the RAID 👁. Tim's "Rhodes
1" is Soul Roads One, with its default preset "Basic One" (Tim, 2026-12-05; 👁 in the plug-in
header).

Tim transposes the instrument in **Instrument → Tuning**: Octave, Semitone and Cent. For Car it's
Semitone 1 👁 2026-12-05. It's saved in the `SAMPLER` block as `transpose <octave> <semitone>
<cent>`: `transpose 0 1 0` in Tim's Car preset 👁 2026-12-05.

## 2. Project format (👁 2026-12-05)

An `.ezk2p` is the same plain-text block format as a Superior Drummer 3 `.sd3p`. It starts with
`PlugVersion 2.1.1`, then:

- `SAMPLER { … }`: the sound library (`soundlib "EZK2-SoulRoadsTwo" "Soul Roads Two"`), the
  `instrumentsetup` (`"Piano" "Rhodes"`, `"KeyNoise" "RhodesD"`, `"Pedal" "RhodesP"`), the
  instrument `transpose` (§1), the mixer, 32 busses with their effects, outputs, MIDI learn and
  the macro knobs.
- `SongTrack 0 { … }`: the arrangement. It has the track's tempo, time signature, `KeySign`,
  `SongPart` lines (start and end beat, colour) and one `MidiLoop N { … }` per block of MIDI.
- After the Song Track: `SyncToHost 1`, MIDI in and out settings, the metronome and organ
  drawbar presets.

A `MidiLoop` has a `Name`, `Offset` (its start on the Song Track, in beats), `RealEndTime` and
`EndTime` (its length), and two copies of its notes, `MidiEvents` and `MidiSequence`. Notes are
`Events` triples, the same as SD3's: the MIDI message packed as `status | note << 8 | velocity
<< 16`, then the start and end in beats from the loop's start. EZkeys grooves add `PHTime`,
`PHVel`, `PHStyle` and `LeftHand` lines (performance and hand data) and a `CCT` sustain pedal
line; a written loop works without them 🔶.

Each loop also has a `ChordList` of `Chord { … }` blocks, each with an `OrgChord { … }` copy
(the chord before any edit). The fields that name a chord (👁 in Tim's projects, 2026-12-05):

| Field | Meaning | Examples |
|---|---|---|
| `Note R B M` | root and bass as pitch classes (C = 0), M = 1 for minor; B = −1 seen as "no bass" 🔶 | `Note 4 4 1` Em · `Note 7 11 0` G/B · `Note 4 2 1` Em/D |
| `TTime S 0 E 0` | start and end, in beats from the loop's start | `TTime 4 0 8 0` |
| `No3 1` | no 3rd: a 5 (power) chord | |
| `ChordParts` | extensions as codes, empty for a triad | `4 6`, `20`, `10` (meanings not read yet ❓) |
| `Transpose 12` | a per-chord octave setting, not the instrument's tuning | |

So a slash chord is just its bass in `Note`; `BassNoteLocked` stays 0 in Tim's slash chords.
EZkeys stores a minor chord as the minor flag plus `ChordParts 6`, and a 5 chord as minor with
`No3 1` and `ChordParts 6`; a chord with no separate bass has bass −1 👁 2026-12-05.

The chord track EZkeys shows is a separate block: after the loops, still inside the Song Track,
`ChordPanel { ClearChords ChordInfo { … } … }` lists every chord with its position in the whole
song (`TTime` from the song's start), with the same fields as a `Chord` but no `OrgChord`. A
project with chord lists in its loops but no ChordPanel loads with notes and song parts but no
chords 🧪 2026-12-05 (Car, second try). A second, empty `ChordPanel` and an `OutputChordPanel`
after `SetCurrentSongTrack` belong to the grooves editor.

## 3. Writing a song (2026-12-05)

Tim uses the chords as a shell (2026-12-05). The Song Track holds the song's chords section by
section, and he drags grooves onto the sections; the grooves adapt to the chords. So what an
agent writes must carry the chords themselves (the chord list), not only notes that EZkeys
analyses. The block chords under them are a placeholder performance that a groove replaces.
How a groove of a different length fills a section (repeats, stretches) is still to test ❓, and
so is whether a groove keeps a chord's bass note, such as the F♯ of D/F♯ ❓.


There are two ways, both from a song's `progression.toml` (the format is in
[agents/scaler/README.md](../../agents/scaler/README.md)):

1. **MIDI file, no template.** `ezkeys.py mid` writes the song as block chords in their voicings,
   with a marker per section. Drag the file onto the Song Track of the instance that's already
   set up, so its instrument and Tuning stay as they are. EZkeys then names the chords from the
   notes, and it loses the slash chords 🧪 2026-12-05 (Car): A5/E showed as Am, D/F♯ as D and
   Bm/F♯ as Bm. The notes are still the MIDI's.
2. **Project or AU preset, from a template.** `ezkeys.py write` copies a template's instrument,
   mixer and settings and replaces its Song Track with one MIDI loop per section, with a chord
   list written from the progression's chord names. So slash chords, minor and 5 chords come
   through as written; extensions (7ths, sus, add9) aren't written yet. The template is a
   project or AU preset saved from the instance Tim plays, so its instrument and Tuning carry
   over. For Car, Tim saved the AU preset `Car-built-to-spill` (Soul Roads One, `transpose 0 1
   0`); `Car Rhodes chords` (`.aupreset` and `~/Music/EZkeys 2/*.ezk2p`) was written from it on
   2026-12-05, with everything outside the Song Track identical to the template. Not yet loaded
   in EZkeys ❓.

For a transposed instrument, add `--capo N` to either: every note moves down N semitones. For
Car, Tim's EZkeys is transposed up 1 semitone, so the MIDI is written in F♯ minor (the capo 1
written key) and sounds in G minor.
