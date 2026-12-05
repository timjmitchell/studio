---
unit: launchkey-mini-mk4
apps: ["Components"]
tags: [launchkey, novation, pads, controller, components]
---

# Novation Launchkey Mini MK4 25 setup

This is Tim's setup of the Novation Launchkey Mini MK4 25, the keyboard and pad controller on
the desk, edited with Novation Components. It is the starting point for an agent working with
its Custom modes and settings.

- **Unit:** `launchkey-mini-mk4` ([inventory](../inventory/controllers.toml)); editor app `novation-components`
- **Product:** Novation Launchkey Mini MK4 25. Manual: [User Guide](../manuals/controllers-interfaces/Novation-Launchkey-Mk4-Mini-25-User-Guide.md)
- **Agents:** [agents/launchkey-pads/](../../agents/launchkey-pads/README.md) (designs and documents Custom pad modes)
- **Presets:** Custom pad mode ["SD3 Default"](../../agents/launchkey-pads/sd3-default.md) in slot 1
- **Pairs with:** [Superior Drummer 3](superior-drummer-3.md): "SD3 Default" plays basic-slinger and every kit adapted by `sd3.py`

These are practical notes on setting up the Launchkey with Novation Components and Custom
modes, plus links to Novation's online help. They fill in what the
[User Guide](../manuals/controllers-interfaces/Novation-Launchkey-Mk4-Mini-25-User-Guide.md) leaves out. The User Guide covers
the hardware but not the Components editor.

Claims are marked by how much to trust them: ✅ documented (manual or Novation help) ·
🔶 inferred · 🧪 tested (with date) · ❓ to test.

---

## 1. Novation Components

- Components comes in two versions: the desktop app (installed:
  `/Applications/Components.app`, 1.70.2) and the web app at
  [components.novationmusic.com](https://components.novationmusic.com). The web app needs Web MIDI (Chrome or Opera). ✅ User Guide p.7
- It handles firmware updates, Custom modes, and backup and restore. ✅ User Guide p.7
- The web app works with the desktop app still open (CoreMIDI lets both connect).
  🧪 2026-11-30
- On 2026-11-30 the home screen showed the Launchkey's firmware as "Up to date", while a
  banner advertised firmware v2.0 ("new arp modes, improved routing"). Which version is
  installed is still ❓; it should show on the Launchkey's update page.

## 2. Building a Custom pad mode (web app, 🧪 2026-11-30)

1. Go to **Home → Manage Launchkey Mini MK4**. The Launchkey must show under Connected
   Products. This opens **Custom Modes**. The other tabs are **Pedal** and **Mod Strip**.
2. Choose **Create Custom Mode → Pads**. (Encoders is the other type.) Or choose **Get
   Custom Mode from Launchkey Mini MK4** to edit what's in a slot, or **Upload Custom Mode**
   to load a file.
3. **Name the mode** by clicking its title at the top left. The name shows on the
   Launchkey's screen.
4. **Click a pad** to open its panel:
   - The **Name** shows on the screen when the pad is hit.
   - **Message type:** Off, Note, Control Change, Program Change, NRPN or Keystroke. **Off**
     disables the pad and leaves it unlit.
   - The **Note** is a note name (C–B) plus an **Octave**. The lowest octave is −2, so
     **C-2 = note 0, C1 = 36, C3 = 60**, matching the User Guide's Drum mode (C1–D♯2 =
     36–51).
   - **Behaviour:** Momentary or Toggle.
   - **Velocity** is variable, or a fixed value if you tick **Fixed velocity**.
   - **MIDI channel:** Global channel or Channel 1–16.
   - **Colour** is the colour at rest, from a fixed palette of about 30 colours plus **LED
     off**.
5. **On colour,** under the grid, is one hit colour shared by all pads.
6. **Send to Launchkey Mini MK4**, pick slot **1–4**, then **Overwrite Custom Mode**. The
   dialog just closes; nothing confirms the send. Check on the keyboard.
7. **Save** stores the mode in your Novation account and needs a login. The Launchpad help
   page also describes exporting a mode as a SysEx file; whether the Launchkey MK4 offers
   that is ❓.

On the keyboard, Shift + pads 13–16 select Custom modes 1–4. ✅ User Guide p.31, and the
Shift table on p.11.

Pads are numbered left to right, 1–8 on the top row and 9–16 on the bottom row. ✅ User
Guide p.11. The Components grid uses the same numbering.

## 3. Drum mode

Drum mode is built in and needs no Components setup. It sends C1 to D♯2 (36–51), from bottom left to top right, on channel 10. The pad
bank buttons transpose it by 8 semitones. ✅ User Guide p.20. Whether the notes run across
each row in order is ❓. It's the default "fixed" layout if a Custom mode isn't used.

## 3a. Troubleshooting (🧪 2026-11-30)

- Custom-mode pads once played one semitone high. After changing Settings (pad aftertouch, fixed
  velocity), every pad in "SD3 Default" sent its note +1 (kick 36 → 37 = sidestick in SD3),
  though the screen still showed the right pad names. Transpose, octave and pad ▲▼ resets
  and re-sending the mode didn't help; **unplugging and replugging USB fixed it.**
- **Check what the pads really send** (read-only), with the pads tapped while it runs:
  `uv run --with mido --with python-rtmidi python -c "import mido; [print(m) for m in mido.open_input('Launchkey Mini MK4 25 MIDI Out')]"`
- If cymbals play their choke in SD3, the pads' polyphonic aftertouch is triggering SD3's
  Mute Tail. Set Settings → Pad AT Threshold → High, or Pad Aftertouch → Off. See the pad doc.

## 4. Novation online help and references

Novation's help site blocks automated fetching, so these were found by web search
(2026-11-30) and only partly read. Open them in a browser.

- [Launchkey MK4 Components guide](https://support.novationmusic.com/hc/en-gb/articles/20229018847506):
  the main Components how-to for the MK4.
- [Creating keyboard shortcuts with Launchkey MK4](https://support.novationmusic.com/hc/en-gb/articles/22952185856786-Using-Keystrokes-to-create-keyboard-shortcuts):
  Keystroke custom modes, and "Send to" a slot.
- [Custom Modes on Launchpad](https://support.novationmusic.com/hc/en-gb/articles/360009860380):
  Launchpad, not Launchkey, but it describes Save to account and SysEx export.
- [Using Novation controllers with Drum Mode in Ableton Live](https://support.novationmusic.com/hc/de/articles/360012386459-Using-Novation-controllers-with-Drum-Mode-in-Ableton-Live):
  Drum mode with Live's Drum Rack (MK3, MK4, SL MkIII).
- [Launchkey 25 hardware overview](https://userguides.novationmusic.com/hc/en-gb/articles/27611819967122-Launchkey-25-hardware-overview):
  the online user guide for the bigger Launchkey.
- [Launchkey MK4 Programmer's Reference Guide (v2, PDF)](https://fael-downloads-prod.focusrite.com/customer/prod/downloads/launchkey_mk4_programmer_s_reference_guide_v2_en.pdf):
  MIDI and SysEx for controlling the Launchkey from software, including setting pad LED
  colours live. Not yet mirrored here.
- [Melodics × Novation Launchkey finger drumming](https://melodics.com/partners/novation/launchkey/fd):
  finger-drumming lessons for the Launchkey.

## 5. Open questions

- ❓ Installed firmware version, and whether to update to v2.0.
- ❓ Is there SysEx export of a Custom mode for the Launchkey, so a copy can be kept in the
  repo?
- ❓ Is note 1 (C♯-2, used by pads 15–16 of SD3 Default) sent correctly?
- ❓ Is the Drum mode note order row by row?
