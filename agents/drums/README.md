# Launchkey pads and drum MIDI on any Superior Drummer 3 kit

This agent makes the Launchkey's pads and any General MIDI drum file play the right
drums on any SD3 kit. It reads and writes SD3's undocumented files: kits, projects, AU presets
and Song Track grooves.

This is a first pass (2026-11-30), tested in files and partly in SD3. Still to check by ear:
the pads, and some of the moved notes (see the method below).

| File | What |
|---|---|
| [launchkey-pads.md](launchkey-pads.md) | The Launchkey Custom pad mode "SD3 Default" (slot 1): layout, notes, colours, how to edit it |
| [roles.toml](roles.toml) | The studio's standard kit: drum roles and the notes each one answers to |
| `kits/<preset name>.toml` | Per-kit overrides when `adapt` picks the wrong piece (none yet) |
| [sd3.py](sd3.py) | The tool: `kit`, `grooves`, `to-mid`, `from-mid`, `map`, `adapt`, `wrap` / `unwrap`. Usage in its docstring |

Product knowledge it relies on stays with the manuals:
[SD3 Field Notes](../../data/manuals/plugins/Superior-Drummer-3-Field-Notes.md) (file formats,
where things live) and
[Launchkey Field Notes](../../data/manuals/controllers-interfaces/Novation-Launchkey-Mk4-Mini-25-Field-Notes.md)
(Components, Custom modes).

`sd3.py` never overwrites: every write refuses if the output exists. Sending a
Custom mode to the Launchkey is done by Tim in Components.

```bash
uv run agents/drums/sd3.py map <preset>     # how each role resolves in this kit (read-only)
uv run agents/drums/sd3.py adapt <preset>   # writes "Studio - <name>" next to it
```

## Adapting any preset to one standard kit

This was decided on 2026-11-30. The goal is that **any drum MIDI file (General MIDI notes) and
the Launchkey play correctly on any SD3 preset.**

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
   perc-1 (GM 54) is the tambourine if added, else the first; perc-2 (note 1 from the
   Launchkey pads 15–16, GM 56, 39) the next.
5. The principle is that whatever the kit comes with stays in it; `adapt` only changes which notes
   play which piece. A role the kit has nothing for leaves its notes as they were.
6. Kit presets are per library, so loading an adapted kit preset in SD3 takes two steps (Tim,
   2026-11-30). First choose the preset's library in SD3's library menu (e.g. SL-INDIEPENDENT for
   `PresetsEZX/SL-INDIEPENDENT/S3Presets/…`), then open the presets menu → User presets.
   Loading a kit preset leaves the Song Track as it is.
7. In use, `uv run agents/drums/sd3.py map <preset>` shows the binding and what changes;
   `adapt <preset> [out]` writes `Studio - <name>` (kit preset, `.sd3p` or `.aupreset`; prefixed because SD3's preset menu cuts long names off).
   Wrong choice for a kit → `agents/drums/kits/<preset name>.toml`, e.g. `crash-2 = "Cymbal3 crash3"`.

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
the pads, and the Seven Seas groove on this kit.

There's a trade-off (✅ [SD3 manual](../../data/manuals/plugins/Superior-Drummer-3-Manual.md) §3.5.9): the moved notes also change how SD3's library grooves play
them (e.g. 50 is a tom, not a crash choke; 35 and 36 both the main kick).

An alternative, not used here, is a MIDI In preset per kit ([SD3 Field Notes §3](../../data/manuals/plugins/Superior-Drummer-3-Field-Notes.md#3-midi-in--e-drums-preset-files--format-)). It only remaps live input, not the
Song Track.

