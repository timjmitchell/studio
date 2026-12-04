# Custom pad mode "SD3 Default"

This layout was sent to the Launchkey as Custom pad mode **"SD3 Default"** in **slot 1** on
2026-11-30, via the Components web app (Shift + pad 13 to select it). Pad 5 (Tom 2, note 47)
was added and re-sent the same day. In a revision on 2026-11-30, the hi-hat pair moved to just
left of the kick (pads 3 / 11), the pads to its left shifted left, and the layout was re-sent
to slot 1. It hasn't been saved to a Novation account or exported, and it hasn't been played
against SD3 yet (❓).

The pads send the studio drum notes: General MIDI drum notes plus studio note 1 for
percussion 2, as defined in [agents/sd3/roles.toml](../sd3/roles.toml). The mode doesn't
change between kits.

## Pairs with

This mode is meant for these Superior Drummer 3 presets:

| SD3 preset | Kind | Why it works | Confidence |
|---|---|---|---|
| basic-slinger (`~/Music/Superior Drummer 3/basic-slinger.sd3p`) | project | Already on SD3's standard notes; MIDI In preset Default ([details](../sd3/README.md#basic-slinger)) | declared, ❓ not yet played |
| Studio - Everything Round Badge (SL-INDIEPENDENT, User presets) | kit preset | Adapted by `sd3.py` to the studio drum notes | 🔶 inferred |
| Any `Studio - …` kit preset | kit preset | Every kit adapted by `sd3.py` plays the studio drum notes ([method](../sd3/README.md#adapting-any-preset-to-one-standard-kit)) | 🔶 inferred |

## Design

The pads are laid out like a drum kit. Tim's finger assignments (✅ declared, 2026-11-30):

- The kick is played with the right-hand middle finger.
- The snare is played with the left-hand index finger, with the right-hand index finger on a
  second snare pad for alternating strokes.
- The bottom row runs from the left edge: the two snares, the hi-hat (closed) just left of
  the kick, the kick, the floor tom to the right of the kick, and the ride.

The core groove sits on the **bottom row**, the row nearest you, starting at the left edge.
The top row runs left to right: crash 1, sidestick, open hi-hat (above the closed one), the
two rack toms, crash 2, then percussion 1 on two pads. Percussion 2 takes the last two bottom
pads. (Before the 2026-11-30 revision the hi-hats were on pads 1 / 9, with crash 1 and
sidestick on 2–3 and the snares on 10–11.) Like MPC-style layouts, it doubles the snare
(pads 9–10).

## Pad layout

```
          1        2        3        4        5        6        7        8
top    [Crash1] [Stick]  [HH op]  [Tom 1]  [Tom 2]  [Crash2] [Perc 1] [Perc 1]
btm    [Snr L]  [Snr R]  [HH cl]  [KICK]   [Floor]  [Ride]   [Perc 2] [Perc 2]
          9        10       11       12       13       14       15       16
```

| Pad | Sound | Note | Finger | Name on screen |
|---|---|---|---|---|
| 1 | Crash 1 | 49 | reach | CRASH 1 |
| 2 | Snare sidestick | 37 | reach | STICK |
| 3 | Hi-hat open | 46 | reach | HH OP |
| 4 | Rack tom 1 | 48 | R middle, reach | TOM 1 |
| 5 | Rack tom 2 | 47 | R ring, reach | TOM 2 |
| 6 | Crash 2 | 57 | R pinky, reach | CRASH 2 |
| 7 | Percussion 1 (tambourine) | 54 | R, reach | TAMB |
| 8 | Percussion 1 (2nd pad) | 54 | R, reach | TAMB |
| 9 | Snare (left hand) | 38 | L | SNARE L |
| 10 | Snare (right hand) | 38 | | SNARE R |
| 11 | Hi-hat closed | 42 | | HH CL |
| 12 | **Kick** | 36 | R middle | KICK |
| 13 | Floor tom | 43 | R ring | FLOOR |
| 14 | Ride (bow) | 51 | R pinky | RIDE |
| 15 | Percussion 2 | 1 | R | PERC 2 |
| 16 | Percussion 2 (2nd pad) | 1 | R | PERC 2 |

Which percussion is 1 and which is 2 is a guess 🔶. It follows the studio roles, where
percussion 1 is the tambourine. Swap them if you meant the other way round.

All pads send on **MIDI channel 10**, the same as the Launchkey's built-in Drum mode.

## Colours

The On colour (white) is shared by all pads for hits.

| Group | Pads | Off colour |
|---|---|---|
| Hi-hats | 3, 11 | yellow |
| Crashes, ride | 1, 6, 14 | cyan |
| Sidestick | 2 | peach |
| Snares | 9, 10 | red |
| Kick | 12 | blue |
| Toms | 4, 5, 13 | green |
| Tambourine | 7, 8 | purple |
| Percussion 2 | 15, 16 | orange |

## Things to watch

- Check that Components accepts note 1 for a pad. If not, pick another note and change
  perc-2 in [roles.toml](../sd3/roles.toml) to match. ❓ to test.
- 🧪 2026-11-30: cymbals played their choke with the Launchkey's default Pad Aftertouch
  (Poly, threshold Normal), because even a tap sends aftertouch and SD3's cymbals mute their
  tail on aftertouch. Fix on the Launchkey: Settings → **Pad AT Threshold → High** (squeeze
  to choke), or **Pad Aftertouch → Off** (no chokes). Which one works: ❓
