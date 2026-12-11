# What an agent can control

This page lists what an agent can *act on* in the studio (Console, Logic, MIDI gear, files)
and how far each path has been proven. It is a summary: how to control each device is in its
user note in [data/user-notes/](../data/user-notes/README.md). This expands the execution-surfaces table in
[inventory.md §8](../docs/studio/inventory.md#execution-surfaces). Investigation started 2026-10-12. Everything
here was found by **read-only** probing. No write has been tried yet, except the Logic click
toggle (2026-10-06).

Confidence: ✅ documented · 🔶 inferred · 🧪 tested (with date) · ❓ to test.

## 1. Summary

| Target | Path | Read | Write | Feedback | Verdict |
|---|---|---|---|---|---|
| **Console** | UA Mixer Engine TCP 4710 | 🧪 | ❓ `set` and 74 commands advertised | ❓ subscribe | **Primary.** Self-describing, full mixer + sessions |
| Console | MIDI (Console's MIDI panel) | — | ✅ tap tempo, Plug-In Scenes only | none | Narrow; useful for live scene recall |
| Console | Keyboard shortcuts | — | ✅ a few (monitor vol/mute, windows) | none | Fallback only |
| Console | Files (`.uadmix`, `.uadio`, `UA Mixer Engine.ini`) | 🧪 | via engine `OpenSession` / I/O preset load ❓ | — | For saved state, not live moves |
| **Logic** | Accessibility / System Events UI | 🧪 | 🧪 transport, click; loop a section (Marker List row + U, 2026-12-04) | reads back | Main path. Key commands first, then menus, then Accessibility values, each read back ([setup §6](../data/user-notes/logic-pro.md#6-control-from-an-agent)) |
| Logic | MIDI into `Logic Pro Virtual In` / IAC + Controller Assignments | — | ❓ | none (one-way) | Robust trigger path for any key command |
| Logic | Control surface protocol (MCU/HUI over IAC) | ❓ | ❓ | ✅ track names, faders, transport | Best for state feedback |
| Logic | OSC (UDP 7000, Logic Remote / TouchOSC) | ❓ | ❓ | ❓ | Already listening; not used as an API ([setup §6.4](../data/user-notes/logic-pro.md#64-other-control-paths)) |
| Logic | Open a MIDI file (`open -a "Logic Pro" file.mid`) | 🧪 tempo, time sig and position from the Control Bar; tracks and markers from a screenshot | 🧪 new untitled project with tempo, time sigs, markers, named tracks (2026-12-04) | window title, Control Bar | Only for checking what a file holds: GarageBand patches, no instrument choice. Sessions are built in the midi-import template ([setup §5.2](../data/user-notes/logic-pro.md#52-import-into-the-midi-import-template)) |
| Logic | Key commands (keystrokes) | 🧪 bindings readable | 🧪 E, X, ⌘X, ⌘⌫, ↑/↓, U (2026-12-05) | read back via Accessibility or screenshot | **Preferred** (Tim): after checking Logic is frontmost with one window and the right pane focused ([setup §3](../data/user-notes/logic-pro.md#3-key-commands)) |
| Logic | Project files (`.logicx`) | 🧪 metadata, plugin names, track, region and marker names | ✗ not used: `MetaData.plist` edits are ignored, and `ProjectData` name edits were dropped (2026-12-05) | — | Read-only ([setup §6.4](../data/user-notes/logic-pro.md#64-other-control-paths)) |
| **Guitar Pro 8** | Accessibility / System Events (menus, toolbar, track mixer) + screen capture | 🧪 tracks, sections, play state, bar position | 🧪 open file, go to section, play/stop, solo | play-button value, screenshot | Works for playback and practice controls; no bar-number jump yet; `.gp5` section names can repeat, so click by index ([setup §3](../data/user-notes/guitar-pro-8.md#3-control-from-an-agent)) |
| **Song PDFs** | Preview (`open -a Preview`) + System Events keys | 🧪 page from the window title | 🧪 open, go to page | window title | Use this to show Tim a chart, not the IDE (§5) |
| **ES-8** | ES-8 Editor (via UM-ONE) + Librarian export (`.bel` JSON), screen capture | 🧪 all patches via `agents/es-8/es8.py`; current patch from a screenshot (2026-12-04) | ✗ not attempted (Editor WRITE / PC over MIDI) | screenshot | Read path works; see [ES-8 setup §5](../data/user-notes/boss-es-8.md#5-reading-and-controlling-from-an-agent) |
| **TONEX Pedal** | USB MIDI port `ToneX`, channel 1 | ✗ sends nothing back | 🧪 program change and CC 12 on/off (2026-12-05) | Tim looks at the pedal | Write-only; restore the prior preset after a test ([setup §3](../data/user-notes/ik-tonex-pedal.md#3-control-from-an-agent)) |
| **MIDI gear** | VE-500, Launchkey, UM-ONE (DIN) | ❓ | ❓ | VE-500 SysEx ❓ | Ports present (§4) |
| **Files** | Repo, Samsung_X5, RAID, Drive | 🧪 | ✅ repo; ❓ external drives (confirm first) | — | §5 |

## 1a. macOS permissions

Agents run inside the Claude Code extension in Visual Studio Code, and macOS grants permissions
to the app at the top of that chain. Here that is **Visual Studio Code**, not the terminal, the
`claude` binary or the app being controlled (🧪 2026-12-04, from the process chain of the
agent's shell). A newly granted permission takes effect only after VS Code restarts, which ends
the agent's session.

| Permission (System Settings > Privacy & Security) | What it allows | Status |
|---|---|---|
| Accessibility | UI scripting through System Events: menus, buttons, keystrokes (Logic, LUNA, Console, Guitar Pro 8, Preview) | 🧪 granted |
| Automation | AppleScript to each app; macOS asks the first time per app | 🧪 granted for System Events |
| Screen Recording | `screencapture` of app windows, so an agent can see what it controls. Without it, captures show only the desktop and menu bar | 🧪 granted 2026-12-04, after a VS Code restart |

Restarting the controlled app (e.g. Guitar Pro 8) doesn't apply a new permission (🧪 2026-12-04).
To look at one window, capture its frame: read `position` and `size` of the app's window 1 via
System Events, then `screencapture -x -o -R x,y,w,h <file>.png`.

## 2. UAD Console

The details are in the [UAD Console setup, Control](../data/user-notes/uad-console.md#control): the UA
Mixer Engine's settable properties and commands (with their risk), the wire protocol, Console
MIDI and keyboard shortcuts.

## 3. Logic Pro

The details are in the [Logic Pro setup §6](../data/user-notes/logic-pro.md#6-control-from-an-agent):
the order of methods and the checks before each key press, where things are in Accessibility,
and tested recipes. Dead ends and dated tests are in the
[Logic control log](../docs/research/logic-control-log.md).

## 3a. LUNA

🧪 2026-10-12, LUNA 3.1.0. LUNA has no AppleScript dictionary. Its windows and menus (File, Track, Mixing,
Assistant, Transport, Navigation…) are readable via Accessibility. ✅ It supports MCU control surfaces
(up to six) and key commands ([LUNA 3.0 manual](../data/manuals/plugins/LUNA-3.0-Manual.md)).
Sessions are in `~/Music/LUNA Sessions`. `LUNAPrefs.json` shares Console's prefs keys (shared code base 🔶).

LUNA drives the same UA Mixer Engine. It holds two connections to 4710, and the engine
reports `OverridingApp = "LUNA"`. LUNA also listens on 4715, 4717, 4718, 4740, 4743 (the
`_uapaneld`, `_uadevice`, `_uamixerd` services in the prefs folder). These aren't probed.

**Console Tracking Mode** (snapshots `ua-console/2026-10-12_2221` on → `_2226` off):

- 🧪 With it on, the Console mix is untouched. Only `Session` goes blank (dirty), and `Tempo` = LUNA's (110).
  ✅ Console works as before; LUNA doesn't mute or unmute Console channels on record-arm.
- 🧪 With it off, LUNA takes over. It **muted 8 inputs** (A1, A3, A7, A8, x8 VIRTUAL 1/3, B1, Twin X VIRTUAL 1)
  and **set their sends to −144** (off), including monitor-mix sends to CUE 2 (in-ears) and CUE 3 (wedge) and to AUX 1.
  Monitor level −43 → −35.5 dB on both units (❓ LUNA, or the knob).
- ⚠️ Turning Console Tracking off **empties the in-ears and wedge mixes** for those inputs.
- ❓ Does turning it back on restore them?

## 4. MIDI gear

🧪 Ports (CoreMIDI, via mido): in/out `VE-500`, `VE-500 CTRL`, `UM-ONE` (DIN out to ?),
`Launchkey Mini MK4 25` (MIDI + DAW ports), `Network Daw Control Session`, software
instruments `Superior Drummer 3`, `EZkeys 2`. Sending MIDI is a write (CLAUDE.md): confirm
first. VE-500 patch / parameter control: [MIDI Implementation](../data/manuals/boss-roland/Boss-VE-500-MIDI-Implementation.md).

## 5. File system

🧪 2026-10-12, all readable without extra permissions:

| Location | What | Free | Spotlight |
|---|---|---|---|
| `/Volumes/Samsung_X5/Hot Fog/` | Logic projects (~117 `.logicx` on the drive) | 1.2 TB | on (`mdfind` works) |
| `/Volumes/RAID/` | Rehearsals, `Hot Fog`, `Band Stuff`, `MP3s`, Davinci caches | 2.3 TB | on |
| `~/Library/CloudStorage/GoogleDrive-sasakimitchell@gmail.com/My Drive/Hot Fog/` | Bounces (`New- 3rd Album`), art | — | — |
| `~/Documents/Universal Audio/` | Console `Sessions`, `IOPresets`, `Presets`, `Volt Sessions` | — | — |
| Internal disk | system | **62 GB free of 460** ⚠️ | |

- 🧪 `Hot Fog/` holds a Finder alias (`alluminum-sister alias`); aliases don't resolve by script ([Logic setup §6.1](../data/user-notes/logic-pro.md#61-accessibility-ui-scripting)).
- ❓ No file watcher installed (`fswatch` absent). Python `watchdog` via `uv` would do it,
  e.g. to notice new bounces or Logic saves.
- Moving files on external drives is a write: confirm, dry run, keep a manifest to undo.

To show Tim a chord chart or lyrics PDF, open it in **Preview**, not the IDE 🧪 2026-12-04:
`open -a Preview "<song folder>/<file>.pdf"`. Preview reopens a file on the page last viewed.
The window title says which page is showing ("some might say official.pdf – Page 2 of 3").
**Home** (key code 115) goes to page 1 and **End** to the last page, sent to process "Preview"
via System Events; **Go > Go to Page…** opens a dialog. Preview has no AppleScript dictionary
beyond the standard one.

## 6. Next tests

Each test is one write, done with Tim watching.

1. Do an engine `set` round trip: set one harmless value (e.g. an unused input's `Name`, or `ClipHold`), read it back, and restore it.
2. Run `ToXML` on one input, to see whether it's a usable backup format.
3. Subscribe to a fader and move it in Console, to confirm change notifications.
4. Test a Logic MIDI trigger: Learn one key command (e.g. Metronome) to a note on `Logic Pro Virtual In`, send it, and read the Control Bar back.
5. Get the key command names: Copy Key Commands to Clipboard → `data/manuals/daw-video/logic-key-commands.md`.
6. Find out what the existing ~380 Controller Assignments do: screenshot or list them (StreamDeck UAD especially).
