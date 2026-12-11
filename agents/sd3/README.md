# Superior Drummer 3 kits, grooves and drum MIDI

This agent makes any General MIDI drum file, or any controller that sends the studio drum
notes, play the right drums on any SD3 kit. It reads and writes SD3's undocumented files: kits, projects, AU presets
and Song Track grooves.

This is a first pass (2026-11-30), tested in files and partly in SD3. Still to check by ear:
some of the moved notes (see the method below).

| File | What |
|---|---|
| [roles.toml](roles.toml) | The studio's standard kit: drum roles and the notes each one answers to |
| [midi-maps/](midi-maps/) | Note maps for `remap-mid` (GM drum MIDI → a kit), e.g. yamaha-for-midi |
| `kits/<preset name>.toml` | Per-kit overrides when `adapt` picks the wrong piece (none yet) |
| [sd3.py](sd3.py) | The tool: `kit`, `grooves`, `to-mid`, `from-mid`, `map`, `adapt`, `remap-mid`, `wrap` / `unwrap`. Usage in its docstring |

Product knowledge it relies on stays with the manuals:
[SD3 setup](../../data/user-notes/superior-drummer-3.md) (file formats,
where things live).

`sd3.py` never overwrites: every write refuses if the output exists.

Controllers are a separate agent. The Launchkey pad modes are in
[launchkey-pads](../launchkey-pads/README.md). The Launchkey Custom pad mode
["SD3 Default"](../launchkey-pads/sd3-default.md) (slot 1) sends the studio drum notes, so
it plays basic-slinger and any kit adapted here; its doc lists what it pairs with.

```bash
uv run agents/sd3/sd3.py map <preset>     # how each role resolves in this kit (read-only)
uv run agents/sd3/sd3.py adapt <preset>   # writes "Studio - <name>" next to it
```

## Adapting any preset to one standard kit

This was decided on 2026-11-30. The goal is that **any drum MIDI file (General MIDI notes) and
any controller sending the same notes play correctly on any SD3 preset.**

1. **The standard kit** is defined in [roles.toml](roles.toml): kick,
   snare (+ sidestick, rimshot), hi-hat (closed, pedal, open), three toms (tom-hi, tom-mid,
   tom-low), crash-1, crash-2, ride (+ bell), splash, China, and two percussion roles. Each
   role lists the GM notes it answers to (e.g. kick 35 and 36; tom-hi 48 and 50).
2. **Tom setups:** 2 rack + 1 floor → rack 1, rack 2, floor. 1 rack + 2 floor → rack, floor 1,
   floor 2. 1 rack + 1 floor → tom-mid hits tom-hi.
3. For cymbals, crash hits hit crashes, keeping the crashes the kit already plays on 49 / 57
   (else cymbal positions 2 / 5). A splash or China the kit comes with stays on 55 / 52, so
   library grooves keep them; without one, 55 / 52 hit crash-1 / crash-2. Ride: a Ride slot,
   else position 4, else the crash the kit already rides on 51.
4. **Percussion** comes from SD3's added instruments (one-shot, tambourine, shaker, ...):
   perc-1 (GM 54) is the tambourine if added, else the first; perc-2 (studio note 1, GM 56, 39) the next.
5. The principle is that whatever the kit comes with stays in it; `adapt` only changes which notes
   play which piece. A role the kit has nothing for leaves its notes as they were.
6. Kit presets are per library, so loading an adapted kit preset in SD3 takes two steps (Tim,
   2026-11-30). First choose the preset's library in SD3's library menu (e.g. SL-INDIEPENDENT for
   `PresetsEZX/SL-INDIEPENDENT/S3Presets/…`), then open the presets menu → User presets.
   Loading a kit preset leaves the Song Track as it is.
7. In use, `uv run agents/sd3/sd3.py map <preset>` shows the binding and what changes;
   `adapt <preset> [out]` writes `Studio - <name>` (kit preset, `.sd3p` or `.aupreset`; prefixed because SD3's preset menu cuts long names off).
   Wrong choice for a kit → `agents/sd3/kits/<preset name>.toml`, e.g. `crash-2 = "Cymbal3 crash3"`.

In file tests on 2026-11-30 (🧪 not yet in SD3), four factory presets (SD3 core Ayotte
Default and Small Ludwig, Legacy of Rock Silver Dry, Live Room 1970s LA Maple) and all 47 of
Tim's kits bind every kit role; adapting twice changes nothing. Factory compound presets
(Indiependent, CVMKII) have no aliases in the file: load one in SD3 and save it as a user
preset, then adapt that.

🧪 On 2026-11-30 in SD3, `Studio - Everything Round Badge` (adapted from Tim's Everything
Round Badge) loaded from User presets with SL-INDIEPENDENT selected, and the rack tom's
Center articulation listed 48, 45, 47 and 50: SD3 takes rewritten aliases from a user kit
preset. Notes: SD3 shows the name on the preset's **first line** (`"<name>" {`), not the
file name, so `adapt` rewrites it; and the MIDI Mapping view shows only an articulation's
first note until you click the arrow before its name. ❓ Still to hear: 50 / 52 / 59 by ear,
and the Seven Seas groove on this kit.

There's a trade-off (✅ [SD3 manual](../../data/manuals/plugins/Superior-Drummer-3-Manual.md) §3.5.9): the moved notes also change how SD3's library grooves play
them (e.g. 50 is a tom, not a crash choke; 35 and 36 both the main kick).

The other route is to leave the kit alone and rewrite the MIDI file's drum notes to fit it.
This is the quick conversion (Tim, 2026-12-05). Its kit is the user kit preset
**Yamaha for midi** (SD3 core library): Kick4, Snare4, Hats3, toms on 47 (rack 1), 45 (rack 2)
and 43 (floor), crashes on 49 and 57, ride on 51 with the bell on 53.

```bash
uv run agents/sd3/sd3.py remap-mid IN.mid             # report: each note, its hits, what it plays
uv run agents/sd3/sd3.py remap-mid IN.mid OUT.mid     # write the remapped copy
```

The map is [midi-maps/yamaha-for-midi.toml](midi-maps/yamaha-for-midi.toml):
- 36 → 35, the main kick `kickR`; 36 is the `kickO` variant in this kit.
- China 52 → 57 and splash 55 → 49, because the crashes are 49 and 57.
- GM rack toms the file uses (50, 48, 47, 45) go highest first onto 47, then 45; floor toms
  (43, 41) go onto 43.

The report flags a note that lands on an empty slot or a cymbal choke. In SD3 core kits, 50 is
the crash 1 choke (`crash2M`), so an unconverted GM high tom chokes the crash. 🧪 Mama, I'm
Coming Home's drums convert with every note on a loaded piece. A Logic project's plugin state
can be read by cutting the AU preset plist that holds `jucePluginState` out of
`Alternatives/000/ProjectData`. This route rewrites each file; adapting the kit (above) covers
every file at once.

An alternative, not used here, is a MIDI In preset per kit ([SD3 setup, MIDI In / E-Drums preset files](../../data/user-notes/superior-drummer-3.md#midi-in--e-drums-preset-files--format-)). It only remaps live input, not the
Song Track.


## basic-slinger

The Launchkey pad mode ["SD3 Default"](../launchkey-pads/sd3-default.md) was laid out on
this project.

The SD3 project **basic-slinger** already uses SD3's standard notes, so it plays the studio
notes with MIDI In / E-Drums left on **Default** (✅ read from
`~/Music/Superior Drummer 3/basic-slinger.sd3p`, 2026-11-30: `EdrumPreset 0 "empty_id"`, no
remapping, and `MidiInChannel -1`, i.e. any channel). On the studio notes it plays:

| Note | Piece |
|---|---|
| 36 | Kick (28" Bomber) |
| 38 / 37 | Snare / sidestick |
| 42 / 46 | Hi-hat closed tip / open (level 2 of 5) |
| 48, 47 | Rack tom (13" Bomber); 47 plays the same tom, as the kit has one rack tom |
| 43 | Floor tom (16" Bomber) |
| 49 / 57 | Crash 1 (19" Zildjian) / crash 2 (16" Zildjian) |
| 51 | Ride bow (24" Zildjian) |
| 54 | Tambourine (Toca) |
| 1 | One-shot (TA33_01) |

Notes 42 and 46 are fixed closed and open hits, so a controller doesn't need a hi-hat pedal.
For a more open sound, use 26 or 60 (❓ to test by ear). Its other notes, for anyone changing a
mapping (each articulation answers to the first note listed and a few others):

- Hi-hat: closed edge 22, closed tip 42, pedal 44, open levels 24 / 46 / 26 / 60 / 17
  (slightly open → fully open), splash 23, tight tip 63.
- Snare: rimshot 40, rimshot edge 39, flam 69.
- Rack tom rimshot 82, floor tom rimshot 75.
- Ride: bell 53, edge 59. Crash 1 mute 50, crash 2 mute 58.

The cymbals have `aftertouchrelay` (Mute Tail on aftertouch), so a controller that sends
aftertouch on every hit chokes them.
