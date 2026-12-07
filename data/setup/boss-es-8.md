---
unit: boss-es-8
apps: ["ES-8 Editor"]
tags: [es-8, boss, switcher, pedalboard, loops]
---

# Boss ES-8 setup

This is Tim's setup of the Boss ES-8 Effects Switching System, the switcher that every guitar
signal on the pedalboard runs through. It is the starting point for an agent working with its
patches, loops, outputs and MIDI control.

- **Unit:** `boss-es-8` ([inventory](../inventory/amps.toml)); editor app `es-8-editor` ([software.toml](../inventory/software.toml))
- **Product:** Boss ES-8. Manuals: [Owner's Manual](../manuals/boss-roland/Boss-ES-8-Switcher.md), [v2 supplement](../manuals/boss-roland/Boss-ES-8-Supplement.md), [Editor manual](../manuals/boss-roland/Boss-ES-8-Editor.md)
- **Control:** ES-8 Editor 1.01 over 5-pin MIDI through the Roland UM-ONE. The ES-8 has no USB port
- **Pairs with:** the KHE amp/cab switcher on OUT 1, the TONEX in loop 6 feeding OUT 2, and the Peterson tuner and JHS Clover on the TUNER out (see [overview](../../docs/studio/overview.md))

Claims are marked by how much to trust them: ✅ documented · 👁 observed · 📓 from Tim's
Obsidian notes (`Main Remote/Areas/`, undated, may be out of date) · 🔶 inferred ·
🧪 tested (with date) · ❓ to test.

---

## 1. Connection to the Mac

The Editor reaches the ES-8 through the UM-ONE over MIDI. When it was checked on 2026-12-04,
the Editor was open and showing patches read from the unit.

- ✅ The ES-8's only data connectors are MIDI IN and MIDI OUT/THRU, both 5-pin DIN
  ([OM specs](../manuals/boss-roland/Boss-ES-8-Switcher.md#L811)). The Editor needs both
  cables, MIDI interface IN to ES-8 OUT and interface OUT to ES-8 IN
  ([Editor manual](../manuals/boss-roland/Boss-ES-8-Editor.md#L93)).
- 👁 On 2026-12-04, the ES-8 didn't appear on USB or in CoreMIDI. The only DIN MIDI interface
  on the Mac was the Roland UM-ONE (CoreMIDI ports `UM-ONE` in and out).
- 🧪 The UM-ONE's DIN end is wired to the ES-8 in both directions (capture 2026-12-06). That answers inventory
  question I8.
- 👁 The Editor keeps its MIDI device choice somewhere other than its preferences file
  (`~/Library/Preferences/jp.co.roland.ES-8Editor.plist` holds only window positions).
- ✅ The Editor's own edits stay in the Editor until **[WRITE]**. Changing patch or using the
  Librarian without writing discards them ([Editor manual](../manuals/boss-roland/Boss-ES-8-Editor.md#L229)).

### When the Editor won't connect

The Editor sometimes fails with "MIDI Connection error." or "checksum error" (👁 2026-12-06).
The Mac side was fine both times: the UM-ONE was on USB and online in CoreMIDI.

- 🧪 On 2026-12-06, a passive capture of the UM-ONE input showed nothing from the ES-8 for a
  minute, not even the MIDI clock it sends all the time. Unplugging and replugging the UM-ONE's
  USB brought the link back, and the Editor connected and pulled everything.
- 🧪 A second capture the same day had all 140 data blocks with correct checksums and no stray
  bytes, so clean data does arrive when the link is up. The checksum error itself wasn't
  captured. ❓ Its cause is unknown.
- 🔶 The UM-ONE uses Roland's driver (`RDUSB012AMidi` 1.0.4, 2020), not Apple's built-in driver,
  and the Editor is an Intel-only 2016-era build running under Rosetta. Either could be why the
  link needs a replug.

Recover in this order, cheapest first:
1. Close the error and click **CONNECT** again.
2. Quit and relaunch the Editor.
3. Unplug and replug the UM-ONE's USB, then relaunch the Editor.
4. Reseat both MIDI plugs at the ES-8. The UM-ONE's plug marked IN goes into the ES-8's MIDI
   OUT.
5. Power-cycle the ES-8.

If it keeps happening, try another USB port (the UM-ONE shares Apple's internal USB2 hub with
the ToneX and iLok), or removing the Roland driver so Apple's driver takes over. Removing the
driver is a system change, so confirm first.

## 2. Patch naming code

Tim names patches with a code that spells out the loop chain, so the name on the display says
what a patch does. The code below is 📓 from his notes "Es-8 programming and code".

| Symbol | Meaning | Example |
|---|---|---|
| `-` before a loop | The loop is in the chain and on when the patch loads | `2-6-8`: loops 2, 6 and 8 on |
| `+` before a loop | The loop is in the chain but optional: off at load, switchable without changing patch | `3+7+8`: 3 on, 7 and 8 optional |
| `V` | The volume loop (SEND/RTN VOL) | `V-1+7+8` |
| `nb` after a loop | That loop's buffer is off | `1nb-7+8`: fuzz with no buffer |
| `i2` at the start | The patch uses input 2 (input 1 is the default and isn't written) | `i2-3-5` |
| `/ … /` | Where a parallel split starts and rejoins | |
| `O1`, `O2`, `O1,2` at the end | Which output the patch uses | `3-5-8-O2` |

The order of the symbols follows the chain order, input first. Loop LEDs follow the default:
for a loop that's on at load, LED on means on; for an optional loop, LED on means off 📓.

👁 Patch 02.3 on 2026-12-04 matched the code. Named `3-6+5+V+7+8-O2`, it had loops 3 and 6 lit,
output 2 selected, and a chain of L4 → L1 → L2 → L3 → L6 → L5 → V → L7 → L8 from input 1.
The patch puts 3, 6, 5, V, 7 and 8 in the same order as the chain.

## 3. Banks

👁 The export of 2026-12-04 (`~/Downloads/ES-8 Editor.bel`) has 83 patches in use, in banks
00–12 and at 16.7. All other patches are empty (`BOSS ES-8`). The current patch when exported
was 03.4. Run `uv run agents/es-8/es8.py` for the full list with chains.

| Bank | What's there (from the export) | Output |
|---|---|---|
| 00 | One patch per loop as the first effect: 00.1 = loop 1 first … 00.8 = loop 8 first | OUT1 |
| 01 | Alternates of bank 00 with other orders and loops 3/4 added | OUT1 |
| 02 | TONEX (loop 6) with one loop in front of it; 02.7–02.8 are tests | OUT2 |
| 03 | TONEX alternates, and V in the chain | OUT2 |
| 04 | 04.1–04.4 split to both outputs; 04.5–04.8 TONEX alternates and a test | mixed |
| 05 | 05.1–05.4 split to both outputs; 05.5–05.8 volume loop in parallel (`/V`) | mixed |
| 06 | TONEX and amp combinations, loops 6 and 7 in parallel | mostly OUT1&2 |
| 07 | Named experiments: volume swells, Mod 5 test, wet/dry/wet, two amps, wah | mixed |
| 08 | Loops 8 and 7 first (reverse order) | OUT1&2 |
| 09–12 | Parallel splits: loop 1 against V, two-chain splits with TONEX in one branch | mixed |
| 16 | 16.7 `4-3-1+7+8 prince` | OUT1&2 |

Most patches send program change 3 on channel 1 when selected (`PC3@ch1`); the bank 07
experiments send PC 1 or 2. 🔶 The amp/cab switcher listens here (Tim's notes: PC 1–3 pick its
presets), so most patches pick preset 3. ❓ Which amp is preset 3 now?

📓 Tim's older bank plan from "ES-8 Patches" (0 basic amps, 1 alternates, 2 basic TONEX to O2,
3 TONEX alternates, 4–5 both outputs, 6 volume split, 9 volume loop, 11 clean synth) has
drifted: banks 02–03 still match it, the rest only partly. The 2024-09-23 export on the Desktop
has bank 2's current patches in bank 1, so the banks were rearranged after it.

## 4. Patch 02.3 as the Editor showed it

This is a snapshot of one patch, 👁 2026-12-04, to show what the Editor exposes per patch.

- The input is IN 1 with its buffer on. The output is OUT 2, with the output buffer on at 0 dB.
- Mixer mode is AUTO, with M1 at 0 dB and M2 at −6 dB.
- The patch tempo is 120 BPM, and MIDI clock out follows the SYSTEM setting.
- The footswitches have their usual jobs: MEMORY/MANUAL, MUTE, BANK▼, BANK▲, and NUMBER1–6 as
  Num1–6. NUMBER7 and NUMBER8 are ticked and set to OFF: 🔶 the tick means an ASSIGN uses the
  switch (here, loops 7 and 8; see §6).
- CTL IN 1–4 are Ctl1–4, momentary, OFF/ON. EXP IN 1 and 2 are EXP1 and EXP2. EXT CTL 1–6 are
  all OFF.

## 5. Reading and controlling from an agent

These read-only paths need no confirmation.

- **Editor window:** a screenshot of the Editor window shows the current patch (👁 2026-12-04).
  Find the window id with Quartz `CGWindowListCopyWindowInfo` (owner `ES-8 Editor`), then
  run `screencapture -x -o -l <id> <file>.png`.
- **Librarian export:** the Editor's LIBRARIAN can export every patch to a file
  ([Editor manual](../manuals/boss-roland/Boss-ES-8-Editor.md#L263)). This is the way to read all
  banks at once, and [agents/es-8/es8.py](../../agents/es-8/es8.py) lists them (🧪 2026-12-04). 👁 The export is a `.bel` file of plain JSON: `system` holds 61
  `ID_SYSTEM_*` settings, and `patch` holds 800 patches in order (index = bank × 8 + number − 1).
  `ID_PATCH_NAME` is a list of 16 character codes, `ID_PATCH_LOOP_SW_LOOP` holds nine on/off
  flags (loops 1–8, then V), and unused patches are named `BOSS ES-8`.
  `ID_PATCH_LOOP_POSITION` is the chain as tokens read from the output end up to a `9`:
  0 is V, 1–8 are the loops, and 12/11/10 and 15/14/13 are the two split brackets
  (split, divider, merge, read from the input). 🧪 This matched the Editor on 02.3. 🔶 The
  split brackets are inferred from patch names such as `1/V`.
  `ID_PATCH_OUTPUT_SELECT` is 0 = OUT1, 1 = OUT2, 2 = OUT1&2. `ID_PATCH_MIDI_PC` and
  `ID_PATCH_MIDI_TX_CH` hold eight program-change slots (PC 0 = OFF).
- **Old export:** `~/Desktop/ES-8 Patches.bel` is from 2024-09-23 and is out of date. Its bank 1
  holds the patches that are in bank 2 on the unit now, so the banks have been rearranged since.
- **Passive MIDI listen:** CoreMIDI lets a second client read the `UM-ONE` input while the
  Editor is connected, so traffic from the ES-8 (patch changes, the Editor's data) can be
  logged without sending anything. ❓ Not tried yet.

These are writes. Confirm with Tim, show the change, read it back and keep the prior state.

- Program changes to the ES-8 select patches. The PC Map sets which patch each bank
  select MSB + program number reaches ✅ ([OM](../manuals/boss-roland/Boss-ES-8-Switcher.md#L573)).
- Changing banks or patches in the Editor changes the patch on the unit too 🔶.
- **[WRITE]** in the Editor stores edits on the unit. A bulk dump or factory reset from
  the unit's UTILITY menu overwrites data ✅ ([OM](../manuals/boss-roland/Boss-ES-8-Switcher.md#L583)).

## 6. Control from Logic

Logic can send MIDI to the ES-8 through the UM-ONE: program changes to select patches, and
control changes to switch loops inside a patch. ❓ None of this has been tested on the unit yet.

### Sending and receiving

The ES-8 has separate settings for MIDI it sends and MIDI it receives.

- The Editor's **MIDI** tab (Patch MIDI 1–8) is what the ES-8 *sends* when a patch loads: up to
  eight program changes and CCs, each with a channel ✅ ([OM p.10](../manuals/boss-roland/Boss-ES-8-Switcher.md#L517)).
  This is where most patches send PC 3 on channel 1 to the KHE.
- **Program changes** the ES-8 *receives* select patches. This is a system setting: the
  receive channel (MIDI Setting → RxCh) and the PC Map ✅ ([OM p.12](../manuals/boss-roland/Boss-ES-8-Switcher.md#L573)).
- **Control changes** the ES-8 *receives* do nothing unless an **ASSIGN** in the current patch
  has the CC as its source (Src = CC000–127, "control change number from an external MIDI
  device") ✅ ([OM p.10](../manuals/boss-roland/Boss-ES-8-Switcher.md#L517)).

### Program changes select patches

👁 The PC Map is the default (export of 2026-12-04), and RxCh is stored as 0, 🔶 which is
channel 1. Program change 1–128 with bank select MSB 0 selects patches 00.1–15.8 in order, MSB 1
selects 16.1–31.8, and so on. The program number is bank × 8 + patch number, counted across
banks: 02.3 is PC 19, 07.4 is PC 60, and 16.7 is MSB 1 + PC 7.

- ✅ The ES-8 ignores bank select LSB ([OM p.12](../manuals/boss-roland/Boss-ES-8-Switcher.md#L573)).
  Logic's bank field on a program change event sends CC 32, the LSB, so for banks 16 and up put
  a **CC 0** (MSB) event just before the program change instead
  ([Logic guide](../manuals/daw-video/logic-pro-mac-user-guide.md), "Program change events").
- ❓ Logic's Event List may number programs from 0. Check one change against the ES-8's display.
- In Logic, use an External MIDI track with its output set to UM-ONE, channel 1, and put the
  events in a short region in the Event List.

### Control changes switch loops: the ASSIGN convention

Tim decided (2026-12-05) that CC control follows the ASSIGNs the patches already have for the
footswitches. For every switch ASSIGN in a patch, the patch gets a matching CC ASSIGN with the
same targets: the loop, and the LED that shows it. A loop that a footswitch makes optional is
then also switchable from Logic, and the LED still shows its state.

These are the switch ASSIGNs in use now, 👁 from the 2026-12-04 export. Each switch has two
ASSIGNs, one for the loop and one for its LED.

| Switch (source) | Loop (target) | LED (target) | Patches |
|---|---|---|---|
| CTL IN 1, the Boss footswitch | Loop 5 | NUMBER5 🔶 | 50 |
| CTL IN 3, the MXR tap switch | Volume loop | BANK▲ | 45 |
| NUMBER7 | Loop 7 | NUMBER7 🔶 | 57 |
| NUMBER8 | Loop 8 | NUMBER8 🔶 | 56 |

BANK▲ is also the source of a third ASSIGN in 36 patches (target code 21). ❓ What it does
isn't decoded yet; Tim's notes use BANK▲ as tap tempo for the DD-200.

The CC ASSIGNs:

- ❓ The CC numbers are to be chosen. Avoid CC 126, which the KHE uses for mute.
- Slots will run short. Each patch has 12 ASSIGN slots, and each ASSIGN has one source, so a CC
  pair takes two more slots. 👁 In the export, 42 patches already use 8 or 9 slots, which
  leaves room for only one or two CC pairs, not all four. ❓ Decide which loops get CCs first.
- 🔶 With Min OFF and Max ON, a CC value of 127 should turn the loop on and 0 turn it off. ❓ Test
  whether the ASSIGN mode (momentary or toggle) changes this for CCs.
- The CC ASSIGNs would be added to every patch in one edited `.bel` file and imported through
  the Librarian. Import replaces all settings on the unit, so keep the latest export as the
  backup, diff the edited file against it, and export again after the import to check.

In the export, an ASSIGN is the same index across the `ID_PATCH_ASSIGN_*` lists (12 slots).
🔶 Source codes follow the manual's order: 0–3 = CTL IN 1–4, 4 = BANK▼, 5 = BANK▲, 6 =
MEMORY/MANUAL, 7 = MUTE, 8–15 = NUMBER1–8, 17 = EXP1. Target codes: 0–7 = loops 1–8, 8 = volume
loop; the LED codes seen are 29 (BANK▲), 34, 36 and 37 (🔶 NUMBER5, 7 and 8). These were
inferred from the patterns in the export and Tim's notes, not read from the Editor.

### Wiring to check first

❓ If the ES-8's MIDI OUT goes straight to the UM-ONE (for the Editor), how does the KHE get its
program changes? The wiring may be ES-8 → KHE → UM-ONE or something else. Until that's known,
turn off MIDI thru on the Logic track. Otherwise, MIDI the ES-8 sends back into Logic could be
echoed out to the UM-ONE again.

## 7. MIDI and switches to other gear

The patches control other gear on the board. These notes are 📓 and mention amps that may have
moved since, so check them against the [overview](../../docs/studio/overview.md) before relying on them.

- The KHE amp/cab switcher takes a program change from the ES-8 to pick an amp and cab
  preset (1, 2 or 3). The note maps them to Bassman, Marshall and Princeton. ❓ The overview's
  current amps are the Princeton, Maz 18 Jr. and OR15.
- The MUTE switch sends CC 126 on channel 1, which mutes all the KHE's amps.
- Loop 5 is modulation, made optional by CTL IN 1 from a Boss FS footswitch. The volume loop is
  made optional by CTL IN 3 from a small MXR tap switch, and the BANK▲ LED shows it's on.
- Bank Up worked as tap tempo for the DD-200. A dedicated tap tempo switch (patch 01.7) wasn't
  working yet.
- Loops 7 and 8 have stereo returns enabled in the preferences. Patches pick output 1, 2 or
  1&2 without summing problems, from Tim's tests.

## 8. Open questions

- ❓ Is the UM-ONE's DIN end wired to the ES-8, both ways (I8)?
- ❓ Which pedal is in which loop (I14)? The notes say loop 1 fuzz, loop 5 modulation, loop 6
  TONEX, loop 7 delays and loop 8 stereo tremolo/reverb, but the board may have changed.
- ❓ Is 07.4 (`mono test` in the current export) still the master patch, or is that note stale?
- ❓ Which amp/cab preset does PC 3 pick on the KHE now?
- ❓ Which CC numbers control which loops from Logic (§6)?
- ❓ How is the ES-8's MIDI OUT wired: to the UM-ONE, the KHE, or both in a chain?
- ❓ Where should exports be kept? A dated copy in the repo would let an agent compare banks over time.
