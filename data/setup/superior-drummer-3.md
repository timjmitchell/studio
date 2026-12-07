---
unit: superior-drummer-3
apps: ["Superior Drummer 3"]
tags: [sd3, superior-drummer, drums, kit]
---

# Superior Drummer 3 setup

This is Tim's setup of Superior Drummer 3 (SD3), the drum instrument in this studio, usually
hosted in Logic. It is the starting point for an agent working with SD3 kits, projects,
presets and grooves.

- **Unit:** `superior-drummer-3` ([inventory](../inventory/software.toml)), SD3 3.4.4 on the Mac Studio
- **Product:** Toontrack Superior Drummer 3. Manual: [SD3 manual](../manuals/plugins/Superior-Drummer-3-Manual.md)
- **Agents:** [agents/sd3/](../../agents/sd3/README.md) (`sd3.py`: kits, grooves, MIDI ↔ project / AU preset, adapting any kit to the studio drum notes)
- **Pairs with:** the Launchkey Custom pad mode ["SD3 Default"](../../agents/launchkey-pads/sd3-default.md), which plays basic-slinger and every kit adapted by `sd3.py` ([Launchkey setup](launchkey-mini-mk4.md))
- **Hosted by:** [Logic Pro](logic-pro.md)

These are practical notes on where SD3 keeps its files, how to read kits, note mappings and
grooves out of them, and how the studio maps controllers to SD3. They fill in what the
[SD3 manual](../manuals/plugins/Superior-Drummer-3-Manual.md) leaves out.

Claims are marked by how much to trust them: ✅ documented (manual) · 👁 observed in Tim's
files · 🔶 inferred · 🧪 tested (with date) · ❓ to test. The file formats aren't documented by
Toontrack; everything about them is read from Tim's own files.

---

## 1. Where things live (👁 2026-11-30)

| What | Path | Format |
|---|---|---|
| SD3 projects (Save Project) | `~/Music/Superior Drummer 3/*.sd3p`, e.g. `basic-slinger.sd3p` | plain text |
| User kit presets, by library | `~/Library/Application Support/Toontrack/Superior3/PresetsEZX/<library>/S3Presets/<name>` | plain text |
| MIDI In / E-Drums presets | `~/Library/Application Support/Toontrack/Superior3/EdrumPresets/<name>` | plain text |
| AU presets (Logic: plugin header → preset menu; Ableton Live 12: browser → Plug-ins → Audio Units → Toontrack → Superior Drummer 3, SD3 loaded as AU 🧪 2026-11-30) | `~/Library/Audio/Presets/Toontrack/Superior Drummer 3/*.aupreset` | XML plist; key `jucePluginState` holds the full `.sd3p` text (incl. trailing NUL) 👁 |
| Auto-saves from Logic sessions | `~/Library/Application Support/Toontrack/Superior3/RecoverySaves/` | |
| Sound and MIDI databases | `…/Superior3/SoundDB`, `MidiDB` | SQLite; no note mapping found in SoundDB |

SD3 is version 3.4.4 (`PlugVersion` in `basic-slinger.sd3p`). The libraries with user presets
are SL-SUPERIOR_DRUMMER_3, SL-INDIEPENDENT, SL-CVMKII, SL-LIVEROOM, SL-MARBLEROOM.

Kit presets and `.sd3p` projects load in SD3 in any host and in
standalone (Load Project). `.aupreset` files load only where SD3 runs as an AU plug-in: Logic,
and Ableton Live when SD3 is added as AU (not VST/VST3). Keep the `.sd3p` as the master copy.

## 2. Reading kit presets and projects (👁)

Both kit presets and projects are plain text and can be read in full, so either can be the
source for a kit's sounds, note mapping and mixer. Only projects hold grooves.

**Which file to use:**

| Need | Read from |
|---|---|
| A kit's instruments and note mapping, e.g. to write a MIDI In preset | kit preset or project |
| A kit's mixer: levels, pan, routing, insert effects | kit preset or project |
| Grooves: notes, velocity, timing | project only (Song Track, §2.2) |
| The MIDI In preset in use | project only |

### 2.1 Instruments and note mapping

A `.sd3p` project has one `instbox N { … }` block per instrument. Each block has:

- `pos "<slot>"`: the kit slot (Kick, Snare, Hats, Racktom1, Floortom1, Ride1, Cymbal1,
  Tambourine, Oneshot…).
- `drum "<model>"`: the drum loaded in that slot (e.g. `"28Bomber"`, `"Toca"`).
- **`alias <articulation> <note> <note>…`**: the MIDI notes that play that articulation,
  e.g. `alias percFH 54 76` (the tambourine answers to 54 and 76). CCs appear as `CC4`.

This is the mapping shown in the manual's MIDI Mapping view (Drums tab, §3.5.9). To list
it: `uv run agents/sd3/sd3.py kit <file>` (works on .sd3p, .aupreset and kit presets).
Results for basic-slinger are in the pad doc.

**Kit presets (`S3Presets`) have the same `instbox` blocks with `alias` lines,** so a kit's
notes can be read straight from the preset; you don't need to save a project first. 👁 E.g.
`BTS Indie Percussion` puts its shaker (`SH33_01`) on note 2 and the tambourine on 54.

### What a preset and a project contain (👁)

| Section | Kit preset | Project `.sd3p` |
|---|---|---|
| `kit` list: slot → library, drum model, beater | ✅ | (inside each `instbox`) |
| `instbox` per instrument: drum, mic routing (`usemic`, `micmap`), velocity and polyphony settings, **note aliases** | ✅ | ✅ |
| `xmics`: extra percussion mics (e.g. X-Shaker) | ✅ | ✅ |
| `mixer`: every mic channel's volume, pan, phase, mute/solo, bleed, routing to buses and outputs, and **insert effects** | ✅ | ✅ |
| `macros`, `midilearn` | ✅ | ✅ |
| Song Track with the grooves (MIDI events, tempo, time signature) | – | ✅ |
| `EdrumPreset`: the MIDI In preset and velocity curves | – | ✅ |
| Tracker, Song Creator, metronome, browser and window state | – | ✅ |
| Which factory kit it started from (`ChosenKitPresetName`) | – | ✅ |

Insert effects are stored as `effect <slot> { effect <type number> active 1 <param> <0–1 value>… }`.
The type numbers (e.g. 10, 15, 44) and parameter numbers aren't named in the file, so the
settings are readable but not meaningful without a lookup table. ❓

### 2.2 Song Track grooves (👁, decoding 🧪 2026-11-30)

The Song Track sits after the kit in a project, in a `SongTrack 0 { … }` block. It holds
`Tempo`, `TimeSig` and one `MidiLoop N { … }` block per groove section:

```
MidiLoop 0 {
Name "Verse 03"
StartTime 0
EndTime 32            ← in beats (32 = 8 bars of 4/4)
TimeSig 4 4
MidiEvents {
Events 4915600 0 0.195833 7087248 0 0.189167 …
```

`Events` is a flat list of triples: `<message> <start> <end>`.

- The **message** is a MIDI message packed into one integer, low byte first:
  `status = m & 0xFF`, `note = (m >> 8) & 0xFF`, `velocity = (m >> 16) & 0xFF`. For example,
  `7087248` = status 0x90 (note-on), note 36 (kick), velocity 108. All 109 events in
  basic-slinger were note-ons (0x90).
- **Start** and **end** are times in **beats** (quarter notes) from the start of the loop, so
  timing feel is kept. basic-slinger's "Verse 03" sits between −20 and +13 ms of a straight
  16th grid at 120 bpm, with notes about 0.1 s long.
- To find which sound each note plays, look the note up in the same file's `alias` lines (§2.1).
  For example, in basic-slinger, note 1 → `oneshot`, 36 → `kickR`, 38 → `snareR`.

With this you can list a groove's notes and velocities, show it as a step grid,
compare grooves, check that a controller layout covers every note a groove uses, and export
a groove to a standard `.mid` file: `uv run agents/sd3/sd3.py grooves <file>` and `to-mid <file> <out.mid>`.

Each `MidiLoop` has `Offset <beats>`, its position on the Song Track (👁 in
`everthing.sd3p`, loops at 0, 12, 24, 36). `RealEndTime` is the groove's full length and
`StartTime`/`EndTime` the part in use.

For tempo, the project stores a plain `TempoNode` list and an encoded `tempoMap` block. We
don't write tempo; in Logic, SD3 follows the host tempo, and the events are in beats.

The tool `uv run agents/sd3/sd3.py from-mid <template project> <song.mid> <out.sd3p> --track DRUMS --also <out.aupreset>`
copies the template's kit, mixer and MIDI In preset, puts the MIDI track on the Song Track at
bar 1, and lists each note against the kit (flagging notes the kit has no alias for). Never
overwrites. `unwrap` / `wrap` convert between .aupreset and .sd3p.

To write a groove into a project (written 2026-11-30; 🧪 the `.aupreset` loaded in Ableton Live 12 the same day), copy a
project, replace its `MidiLoop 0 { … }` block with one built from a MIDI track (events packed
as above, `Offset 0` so bar 1 = host bar 1), and drop the factory-groove lines (`FileName`,
`DatabasePath_*`, `KPTransform`). Always write a new file. First one:
`seven-seas-basic-slinger.sd3p` (basic-slinger kit + the DRUMS track of
`Seven Seas - 82413174.mid`, 1,402 notes, 112 bars), also wrapped as the Logic AU preset `seven-seas-basic-slinger.aupreset` (outer plist copied from `Oneman1`).

The Tracker (audio-to-MIDI) data isn't readable: it's an encoded block, e.g. a line starting
`669.zIWX…`. ❓

### 2.3 Project-level MIDI In settings

In the same file:
`EdrumPreset 0 "empty_id" { … }` means the MIDI In preset is Default (no remapping).
`MidiInChannel -1` means any channel. 👁

Don't remap by editing `alias` lines. The manual says changes to the Drums-tab mapping
also apply to SD3's own grooves and Song Track, so they would play back wrong. Remap
incoming MIDI with a MIDI In preset instead. ✅ manual §3.5.9, §9.3.8

### 2.4 Factory presets and library default maps (👁 2026-11-30)

The installed libraries are on the RAID: `/Volumes/RAID/Toontrack/Superior_Drummer_Installs/<library>/`
(Hansa rooms under `SL-HansaRooms/SL/<ROOM>/`). Plain text:

| File | What |
|---|---|
| `s3presetconf` (SD3 core, Legacy of Rock, Hansa rooms) | every factory preset of the library, as `submenu "…"` + `"<preset>" { … }` blocks with the same `kit`, `instbox` and `alias` content as a user preset |
| `compoundpresetconf` (Indiependent, CVMKII: SDX-era) | presets as a `drums { "Slot" "drum" }` list plus mic usage; **no aliases** |
| `padconf` / `GM-padconf` | the library's default `alias` map; compound presets use it |

Here is how six factory presets differ (SD3 core Ayotte Default and Small Ludwig, Legacy of Rock
Silver Dry, Live Room 1970s LA Maple Default, Indiependent Gretsch Coles, CVMKII Vintage
Oaklawn), read against the General MIDI drum notes:

- **Same in all six:** sidestick 37, snare 38, rimshot 40, hi-hat closed 42 / pedal 44 /
  open 46, tom 48 (`tom1R`), crash 49 (cymbal position 2), crash 57 (position 5), ride 51
  and bell 53 (position 4, a `Ride4` slot or a crash ridden as `crash4RT`).
- The **kick**'s main hit `kickR` is on **35** in five of six; **36 is `kickO`** (a variant
  articulation) in four. GM files use 35 and 36.
- **50 (GM High Tom) is a cymbal choke** (`crash2M`) in all six, and 54 (Tambourine) is a
  choke unless the kit has a tambourine.
- Toms follow positions, not what's loaded: 48, 47, 45 → `tom1R`, `tom2R`, `tom3R` (rack
  1–3), 43, 41 → `tom4R`, `tom5R` (floor 1–2); compound kits use `tom1R` / `tom2R` and
  `tom4R`. Small Ludwig loads Tom1, Tom2, Tom4 only, so 45 and 41 point at empty positions.
- **Cymbal notes 52, 55, 56, 59** point at whatever position the library chose (China,
  splash, chokes), often empty in the preset.

## 3. MIDI In / E-Drums preset files (👁, format 🔶)

These are what Settings → MIDI In/E-Drums saves with **Save As…** (✅ manual §9.3.8). They
remap incoming MIDI only, not the internal grooves, and load independently of the kit.
Example: `EdrumPresets/Tim VAD306` (Tim's old e-drum kit).

```
"Tim VAD306" {
map 36 kickO kickR kick1R 36
map 50 tom1FX tom1R racktom1FX racktom1R 82
…
Trafo 129 { hi 90 curve { linear 1 … } }     ← velocity curves
Altered
HatsSplash 1 42
HatsPedalMode hhEDrum
}
```

- Each line has the form `map <incoming note> <articulations…> <SD3 note>`. 🔶 The articulations are listed
  with alternative names (`racktom1R` and `tom1R`), apparently so one preset works across
  libraries. The last number is SD3's own note for that sound.
- `Trafo` and `StoredTrafo` blocks hold velocity curves and limits.
- `HatsPedalMode hhEDrum` and `HatsSplash` set e-drum hi-hat pedal behaviour (CC4).
- Load a preset from the preset menu → User presets. After adding a file by hand, use **Rescan**
  (from "Manage in Finder"). ✅ manual §9.3.8
- **The preset is saved in the SD3 project**, so a Logic session recalls it. ✅ manual §9.3.8

## 4. Adapting any preset to one standard kit

This section moved to the SD3 agent: [agents/sd3/README.md](../../agents/sd3/README.md#adapting-any-preset-to-one-standard-kit)
(2026-12-04). That's where the roles, `adapt` and the per-kit overrides live.

## 5. Open questions

- ❓ Does a hand-written `EdrumPresets` file load and map as expected? (§3 format is
  🔶 inferred.)
- ❓ What do the `Trafo` numbers (129, 132, 144) mean? Possibly MIDI status bytes; leave
  them out of hand-written presets unless needed.
- ❓ In the Default preset, does note 47 play rack tom 1 when the kit has no second rack
  tom? (Tim says SD3 falls back to the other tom; basic-slinger lists 47 under `tom1R`.)
