# Launchkey Mini MK4 → Superior Drummer 3: custom drum pads

**Status:** sent to the Launchkey as Custom pad mode **"SD3 Default"** in **slot 1** on
2026-11-30, via the Components web app (Shift + pad 13 to select it). Not yet tested in SD3 (❓).
Pad 5 (Tom 2, note 47) added and re-sent the same day. **Revised 2026-11-30:** the hi-hat
pair moved to just left of the kick (pads 3 / 11) and the pads to its left shifted left;
re-sent to slot 1. Not saved to a Novation account or exported.

**Method** (decided 2026-11-30; ❓ not yet tested end to end):

1. **The Launchkey layout is fixed.** The Custom pad mode "SD3 Default" sends SD3's standard
   note numbers and doesn't change between kits.
2. **Kits that use SD3's standard notes** (like basic-slinger) need nothing more: SD3's MIDI
   In / E-Drums stays on **Default**.
3. **Other kits or alternative layouts get an SD3 MIDI In preset** that maps the Launchkey's
   fixed notes to that kit. We write these as files and you load them in SD3. Each is saved
   with its SD3 project.

How to read a kit's notes and write a preset:
[SD3 Field Notes](../../data/manuals/plugins/Superior-Drummer-3-Field-Notes.md) §2–3, and the [method](README.md#method-one-standard-kit-adapt-any-preset-to-it).
Components and Launchkey details:
[Launchkey Field Notes](../../data/manuals/controllers-interfaces/Novation-Launchkey-Mk4-Mini-25-Field-Notes.md).
Manuals: [Launchkey User Guide](../../data/manuals/controllers-interfaces/Novation-Launchkey-Mk4-Mini-25-User-Guide.md)
("Pad Custom Modes"), [SD3 manual](../../data/manuals/plugins/Superior-Drummer-3-Manual.md)
§9.3.8.

## SD3 MIDI In presets for this layout

| Preset | Kit / SD3 project | Status |
|---|---|---|
| Default (built in) | basic-slinger | notes match, ❓ to test |

## Design: laid out like a drum kit

Tim's finger assignments (✅ declared, 2026-11-30):

- **Kick:** right-hand middle finger.
- **Snare:** left-hand index finger, with the right-hand index finger on a second snare pad for
  alternating strokes.
- **Bottom row, from the left edge:** the two snares, the hi-hat (closed) just left of the
  kick, the kick, the floor tom to the right of the kick, and the ride.

The core groove sits on the **bottom row**, the row nearest you, starting at the left edge.
The top row runs left to right: crash 1, sidestick, open hi-hat (above the closed one), the
two rack toms, crash 2, then percussion 1 on two pads. Percussion 2 takes the last two bottom
pads. (Before the 2026-11-30 revision the hi-hats were on pads 1 / 9, with crash 1 and
sidestick on 2–3 and the snares on 10–11.)

## Pad layout

The pads are numbered as in the Launchkey manual: top row 1–8, bottom row 9–16, left to right.

```
          1        2        3        4        5        6        7        8
top    [Crash1] [Stick]  [HH op]  [Tom 1]  [Tom 2]  [Crash2] [Perc 1] [Perc 1]
btm    [Snr L]  [Snr R]  [HH cl]  [KICK]   [Floor]  [Ride]   [Perc 2] [Perc 2]
          9        10       11       12       13       14       15       16
```

Notes are for the SD3 project **basic-slinger** (✅ read from
`~/Music/Superior Drummer 3/basic-slinger.sd3p`, 2026-11-30).

| Pad | Sound | SD3 note | Finger | Name on screen |
|---|---|---|---|---|
| 1 | Crash 1 (19" Zildjian) | 49 | reach | CRASH 1 |
| 2 | Snare sidestick | 37 | reach | STICK |
| 3 | Hi-hat open (level 2 of 5) | 46 | reach | HH OP |
| 4 | Rack tom (13" Bomber) | 48 | R middle, reach | TOM 1 |
| 5 | Rack tom 2 (in basic-slinger: plays the one rack tom) | 47 | R ring, reach | TOM 2 |
| 6 | Crash 2 (16" Zildjian) | 57 | R pinky, reach | CRASH 2 |
| 7 | Percussion 1: tambourine (Toca) | 54 | R, reach | TAMB |
| 8 | Percussion 1: tambourine (2nd pad) | 54 | R, reach | TAMB |
| 9 | Snare (left hand) | 38 | L | SNARE L |
| 10 | Snare (right hand) | 38 | | SNARE R |
| 11 | Hi-hat closed (tip) | 42 | | HH CL |
| 12 | **Kick** (28" Bomber) | 36 | R middle | KICK |
| 13 | Floor tom (16" Bomber) | 43 | R ring | FLOOR |
| 14 | Ride (bow, 24" Zildjian) | 51 | R pinky | RIDE |
| 15 | Percussion 2: one-shot (TA33_01) | 1 | R | PERC 2 |
| 16 | Percussion 2: one-shot (2nd pad) | 1 | R | PERC 2 |

**Which percussion is 1 and which is 2 (🔶):** basic-slinger has two percussion slots, a
tambourine and a one-shot, so tambourine became percussion 1 and the one-shot percussion 2.
Swap them if you meant the other way round.

**Other notes in this kit**, if you want to change a pad (each articulation answers to the
first note listed and a few others):

- Hi-hat: closed edge 22, closed tip 42, pedal 44, open levels 24 / 46 / 26 / 60 / 17
  (slightly open → fully open), splash 23, tight tip 63.
- Snare: rimshot 40, rimshot edge 39, flam 69.
- Rack tom rimshot 82, floor tom rimshot 75.
- Ride: bell 53, edge 59. Crash 1 mute 50, crash 2 mute 58.

**MIDI channel:** 10, the same as the Launchkey's built-in Drum mode. SD3's MIDI In channel is
"Any" by default, so any channel works.

**How the notes were read:** the `.sd3p` project file is plain text. Each instrument block has
`alias <articulation> <notes…>` lines, e.g. `alias percFH 54 76` for the tambourine. The
project's MIDI In preset is `EdrumPreset 0 "empty_id"`, i.e. the Default preset with no
remapping, and MIDI In channel is any (`MidiInChannel -1`). A different SD3 kit can use other
notes, so re-check if you change kit.

## Things to watch

- **Hi-hats:** note 42 is a fixed closed-tip hit and 46 a fixed open (level 2) hit in this
  kit, so pads 11 and 3 don't need a hi-hat pedal. For a more open sound on pad 3, use 26 or 60.
  ❓ to test by ear.
- **One-shot on note 1:** check that Components accepts note 1 for a pad. If not, map the
  one-shot to another note in SD3's MIDI Mapping. ❓ to test.
- **SD3 MIDI In preset:** Default for kits on SD3's standard notes. Otherwise load the
  matching preset from the table above.
- **Cymbal chokes:** 🧪 2026-11-30: with the Launchkey's default Pad Aftertouch (Poly,
  threshold Normal), cymbals played their choke: the kit's cymbals have `aftertouchrelay`
  (Mute Tail on aftertouch) and even a tap sends aftertouch. Fix on the Launchkey: Settings →
  **Pad AT Threshold → High** (squeeze to choke), or **Pad Aftertouch → Off** (no chokes).
  Which one works: ❓
- **Custom mode slot:** the layout goes in Custom 1–4. Switch to it with Shift + pad 13–16.
  Slot used: **1**.

## Colours

The Off colour is set per pad; one On colour (white) is shared by all pads for hits.

| Group | Pads | Colour |
|---|---|---|
| Hi-hats | 3, 11 | yellow |
| Crashes, ride | 1, 6, 14 | cyan |
| Sidestick | 2 | peach |
| Snares | 9, 10 | red |
| Kick | 12 | blue |
| Toms | 4, 5, 13 | green |
| Tambourine | 7, 8 | purple |
| Percussion 2 (one-shot) | 15, 16 | orange |

## Editing it in Components

Use the web app (components.novationmusic.com, in Chrome) or the desktop app, with the
Launchkey connected:

1. Home → **Manage Launchkey Mini MK4** → **Custom Modes**.
2. **Get Custom Mode from Launchkey Mini MK4** to load slot 1, or **Create Custom Mode** →
   **Pads** for a new one.
3. Click a pad. The right-hand panel has: Name, Message type (**Note**), Note (name) and
   Octave (Components counts C-2 = note 0, so C1 = 36), Behaviour (Momentary), Velocity,
   MIDI channel (**Channel 10**), Colour. Setting Message type to **Off** disables a pad.
4. **Send to Launchkey Mini MK4** → choose the slot → **Overwrite Custom Mode**.
5. **Save** stores it in your Novation account (needs a login).

## Background: common finger-drumming layouts

There's no single standard. Researched 2026-11-30:

- **Kick and snare doubled:** MPC-style layouts often put kicks on pads 1 and 5 and snares on 2
  and 6, so either hand can play them. This layout doubles the snare (pads 10–11).
- **Core groove on the nearest row:** Melodics starts beginners with kick bottom-left, snare
  to its right, and closed hat above the snare
  ([Melodics](https://melodics.com/blog/the-3-universal-components-of-finger-drumming)).
- **Kit-shaped maps:** players coming from a real kit often prefer maps that follow the kit's
  physical layout over the General MIDI order
  ([ask.audio](https://ask.audio/articles/everything-producers-need-to-know-about-drum-maps),
  [Ardour forum](https://discourse.ardour.org/t/just-a-new-launchpad-pro-mk3-user-with-some-jack2-feedback/111406?page=2)).
- **Doubled pads in a grid:** ZipDJ describes a grid with two hi-hats, two snares, two
  sidesticks and two kicks
  ([ZipDJ](https://www.zipdj.com/blog/finger-drumming)).
