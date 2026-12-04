# Launchkey custom pad modes

This agent designs Custom pad modes for the Launchkey Mini MK4 25 and documents them: which
note each pad sends, its name on screen, its colour and which finger plays it. Tim sends a
mode to the Launchkey in Novation Components; the agent doesn't write to the device.

This is a first pass (2026-11-30). One mode exists so far.

| File | What |
|---|---|
| [sd3-default.md](sd3-default.md) | Custom pad mode "SD3 Default" (slot 1): a kit-shaped drum layout on the studio drum notes |

A pad mode only sends notes, so it doesn't depend on what plays them. Each mode's doc has a
"Pairs with" section naming the instrument presets it's meant for (e.g. "SD3 Default" with
SD3 projects and kit presets). Making an SD3 kit answer to those notes is the
[sd3](../sd3/README.md) agent's job.

Product knowledge it relies on stays with the manuals:
[Launchkey Field Notes](../../data/manuals/controllers-interfaces/Novation-Launchkey-Mk4-Mini-25-Field-Notes.md)
(Components, Custom modes) and the
[Launchkey User Guide](../../data/manuals/controllers-interfaces/Novation-Launchkey-Mk4-Mini-25-User-Guide.md)
("Pad Custom Modes").

## Adding a pad mode

1. Write a doc for the mode in this folder, named after the mode as a slug. Give the pad
   layout, a table of pad, note, sound, finger and name on screen, the colours, and the
   Launchkey settings it needs.
2. Tim builds it and sends it to a slot in Components (steps below).
3. Give the mode's doc a "Pairs with" section, and add a line about the mode to the docs of
   whatever it plays (e.g. the [SD3 README](../sd3/README.md)), so kb finds the link from
   either side.

The layout goes in a Custom mode slot, 1–4. Switch to it with Shift + pad 13–16. The pads are
numbered as in the Launchkey manual: top row 1–8, bottom row 9–16, left to right.

## Editing a mode in Components

Use the web app (components.novationmusic.com, in Chrome) or the desktop app, with the
Launchkey connected:

1. Home → **Manage Launchkey Mini MK4** → **Custom Modes**.
2. **Get Custom Mode from Launchkey Mini MK4** to load a slot, or **Create Custom Mode** →
   **Pads** for a new one.
3. Click a pad. The right-hand panel has: Name, Message type (**Note**), Note (name) and
   Octave (Components counts C-2 = note 0, so C1 = 36), Behaviour (Momentary), Velocity,
   MIDI channel, Colour. Setting Message type to **Off** disables a pad.
4. **Send to Launchkey Mini MK4** → choose the slot → **Overwrite Custom Mode**.
5. **Save** stores it in your Novation account (needs a login).

The Off colour is set per pad. One On colour is shared by all pads for hits.

## Common finger-drumming layouts

There's no single standard. This was researched on 2026-11-30:

- MPC-style layouts often double the kick and snare, putting kicks on pads 1 and 5 and snares
  on 2 and 6, so either hand can play them.
- Melodics puts the core groove on the nearest row. It starts beginners with kick bottom-left, snare
  to its right, and closed hat above the snare
  ([Melodics](https://melodics.com/blog/the-3-universal-components-of-finger-drumming)).
- Players coming from a real kit often prefer kit-shaped maps that follow the kit's
  physical layout over the General MIDI order
  ([ask.audio](https://ask.audio/articles/everything-producers-need-to-know-about-drum-maps),
  [Ardour forum](https://discourse.ardour.org/t/just-a-new-launchpad-pro-mk3-user-with-some-jack2-feedback/111406?page=2)).
- ZipDJ describes a grid of doubled pads, with two hi-hats, two snares, two
  sidesticks and two kicks
  ([ZipDJ](https://www.zipdj.com/blog/finger-drumming)).
