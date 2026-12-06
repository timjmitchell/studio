---
unit: ik-tonex-pedal
apps: ["TONEX", "TONEX Editor", "TONEX Modeler"]
tags: [tonex, ik, amp-modeller, pedalboard, loop-6]
---

# IK TONEX Pedal setup

This is Tim's setup of the IK Multimedia TONEX Pedal, the amp modeller in loop 6 of the ES-8.
It is the starting point for an agent that selects its presets or switches it over MIDI.

- **Unit:** `ik-tonex-pedal` ([amps.toml](../inventory/amps.toml)); software `tonex-software` ([software.toml](../inventory/software.toml))
- **Product:** IK Multimedia TONEX Pedal. Manuals: [Pedal User Manual](../manuals/pedals/IK-TONEX-Pedal-User-Manual.md), [Quick Start](../manuals/pedals/IK-TONEX-Pedal-Quick-Start.md), [TONEX for Mac/PC](../manuals/plugins/IK-TONEX-User-Manual.md), [TONEX Editor](../manuals/plugins/IK-TONEX-Editor-User-Manual.md), [TONEX Modeler](../manuals/plugins/IK-TONEX-Modeler-User-Manual.md)
- **Control:** USB MIDI port `ToneX` on channel 1 (program change and CC tested 2026-12-05); TONEX app and Editor 2.3.1 as librarian
- **Pairs with:** the [ES-8](boss-es-8.md), whose loop 6 it sits in. Patches that route loop 6 only to OUT 2/R send just the TONEX to Twin X input 1 (see [overview](../../docs/studio/overview.md))

Claims are marked by how much to trust them: ✅ documented · 👁 observed · 🔶 inferred ·
🧪 tested (with date) · ❓ to test.

---

## 1. Connection to the Mac

The pedal is connected to the Mac Studio over USB, which gives it a class-compliant MIDI port.

- 👁 On 2026-12-05 the pedal showed on USB as `ToneX` (IK Multimedia, vendor ID 0x1963) and in
  CoreMIDI as the port `ToneX`, both in and out.
- 👁 The pedal's MIDI channel (Setup > **MIDI CH**) is 1 (Tim, 2026-12-05). The manual gives no
  default ([manual](../manuals/pedals/IK-TONEX-Pedal-User-Manual.md#L883)).
- 👁 The TONEX software was updated from 1.12.1 to 2.3.1 on 2026-12-05. The pedal's firmware
  version is not recorded ❓.

## 2. Presets and program numbers

The pedal holds 150 presets in 50 banks (00–49) of three (A, B, C). A program change selects
one ([manual](../manuals/pedals/IK-TONEX-Pedal-User-Manual.md#L1046)).

- ✅ The program number is bank × 3, plus 0 for A, 1 for B or 2 for C. Preset 00A is PC 0, 09B is
  PC 28 and 42B is PC 127.
- ✅ PCs 0–127 reach presets 00A–42B in MIDI patch bank 0, which the pedal always powers up in.
  Presets 42C–49C need **CC 0 = 1** before the program change. The manual also says "first 127
  PRESETs (00A-63B)", which contradicts its own table; 42B is the right limit.
- 🔶 Logic's bank field (Num in the Event List) sends CC 32, which the pedal doesn't list, so
  send CC 0 as its own event instead.
- ✅ CC 12 turns the preset on (127) or off (0), and CC 11 is the expression pedal.
- ❓ Which presets Tim uses, and what's in them, isn't recorded yet. 09B was loaded on
  2026-12-05.

## 3. Control from an agent

An agent sends MIDI to the `ToneX` port. The pedal sends nothing back over USB, so Tim has to
confirm each change by looking at the pedal.

- 🧪 2026-12-05: program change 0 (`C0 00`) switched the pedal to 00A. `CC 12 = 0` bypassed the
  preset, `CC 12 = 127` turned it back on, and PC 28 returned it to 09B. Tim confirmed each step
  on the pedal.
- 👁 The pedal sent no MIDI back on the `ToneX` input after any of these messages, so there's no
  read-back over MIDI. Ask Tim which preset is loaded before a test and restore it after.
- Sending a message with [mido](https://mido.readthedocs.io/) looks like this (channel 1 is
  `channel=0`):

  ```bash
  uv run --with mido --with python-rtmidi python -c "
  import mido
  with mido.open_output('ToneX') as out:
      out.send(mido.Message('program_change', channel=0, program=28))"
  ```

- ✅ From Logic, use an External MIDI track with MIDI Destination `ToneX`, channel 1. Put program
  changes in a region with the Event List, or set the Program checkbox in the Track inspector for
  one fixed preset. Turn on Project Settings > MIDI > Chase > Program Change so starting mid-song
  loads the right preset ([Logic UG](../manuals/daw-video/logic-pro-mac-user-guide.md#L17294)).
- ❓ Whether the ES-8 also sends the pedal program changes over DIN when a patch loads isn't
  known. If it does, a change from Logic could be overridden by the next ES-8 patch.
