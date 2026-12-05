---
unit: logic-pro
apps: ["Logic Pro"]
tags: [logic, logic-pro, daw]
---

# Logic Pro setup

This is Tim's setup of Logic Pro, the main DAW in this studio. It is the starting point for an
agent working in Logic: how Logic is set up here, how to read and drive it, and where its
sessions and settings live.

- **Unit:** `logic-pro` ([inventory](../inventory/software.toml)), Logic Pro 11.2.2 on the Mac Studio
- **Product:** Apple Logic Pro. Manuals: [User Guide](../manuals/daw-video/logic-pro-mac-user-guide.md), [Instruments](../manuals/daw-video/logic-pro-mac-instruments-user-guide.md), [Effects](../manuals/daw-video/logic-pro-mac-effects-user-guide.md) (the `logichelp` skill searches them)
- **Control:** §6 (UI scripting, MIDI, control surface, OSC, key commands, project files). Summary of every control path: [agents/control.md](../../agents/control.md)
- **Hosts:** [Superior Drummer 3](superior-drummer-3.md), [MIDI Guitar 3](midi-guitar-3.md), UAD plugins

These are practical notes on Logic Pro. They cover what the manual says, how it plays out in
this rig, and what can be scripted from Claude Code. These fill in the gaps the official
guide leaves out. They were written while working on Hot Fog sessions (see
[arbitrary-overlord session notes](../../music/hot-fog/arbitrary-overlord/session-notes.md)).

**Sources** (in data/manuals):
- [Logic Pro User Guide](../manuals/daw-video/logic-pro-mac-user-guide.md), cited as **UG § Heading (line N)**
- [Effects](../manuals/daw-video/logic-pro-mac-effects-user-guide.md) and [Instruments](../manuals/daw-video/logic-pro-mac-instruments-user-guide.md) guides

Each claim is marked with how much to trust it:
- ✅ **Manual**: stated in the manual text.
- 🔶 **Inferred**: worked out from the wording, but not stated directly.
- 🧪 **Tested**: confirmed in Logic on this machine (with date).
- ❓ **To test**: see the [test list](#tests-to-run).

---

## 1. Slowing down playback with Varispeed or Flex & Follow

These are two different tools. Pick one by intent:

| Goal | Use | Touches tracks/regions? |
|---|---|---|
| Practice or record at a slower speed; hear the song faster/slower | **Varispeed** (Speed Only) | No. It's global and switches off cleanly |
| Actually change the song's tempo | **Project tempo + Flex & Follow** on audio regions | Yes. Audio gets time-stretched |

### Varispeed

- ✅ Speeds up or slows down the **entire project**, audio and MIDI together, from −50% (half tempo) to +100% (double). It's meant for "checking how a project might sound at a faster or slower tempo, and for practicing or recording a performance at a lower speed" (UG § Use Varispeed in Logic Pro for Mac, line 16650).
- ✅ Modes (click the **upper** part of the Varispeed display):
  - **Speed Only** pitch-shifts the master output to cancel the pitch change. *Speed changes, pitch doesn't.* ← the practice mode
  - **Varispeed (Speed and Pitch)** is tape-style; pitch follows speed.
  - **Varispeed and MIDI** is tape-style and also transposes *External* MIDI tracks to match (quantized to semitones).
- ✅ Units (click the **lower** part of the display): % · resulting bpm · detune (st) · tuning reference (Hz). Drag vertically on the value, or double-click to type.
- ✅ The control bar's Tempo display keeps showing the **original** tempo while Varispeed is on.
- 🔶 Speed Only works by pitch-shifting the whole mix, so expect some artifacts at large settings. −10 to −20% is usually fine for practice.

#### Showing the Varispeed button

Varispeed is **hidden by default**. It isn't in the standard control bar LCD display.

🧪 Tested by Tim (2026-10-08):
1. Click the **drop-down menu in the display** (the LCD in the middle of the control bar).
2. Choose **Customize Control Bar and Display…**
3. Under the **Display** checkboxes, choose **Custom**. Only then do Varispeed and the other optional display items become available to tick.
4. Tick **Varispeed**.

✅ The manual's wording of the same path: "Control-click the control bar, choose Customize Control Bar and Display from the shortcut menu, choose Custom from the LCD pop-up menu, then select the Varispeed checkbox."
The non-obvious part is step 3. With the display on a preset (e.g. *Beats & Project*), the extra checkboxes aren't available.

#### Varispeed with a tempo map

- ✅ In **bpm** units, the readout is "the resulting tempo, dependent on the current tempo, which changes along with any tempo changes in the project."
- 🔶 So Varispeed **doesn't flatten or override a tempo map**. It scales the whole map by the same ratio (e.g. −20%: 122 → ~97.6, 130 → 104, 150 → 120). Bars, beats, markers, regions and the click all stay lined up.
- 🔶 Use % units with a tempo map. A bpm value only matches one point in the song; a percentage means the same thing everywhere.
- 🔶 The tempo map itself isn't edited. Turning Varispeed off returns everything to normal.

### Flex & Follow

- ✅ Per audio region, in the Region inspector's **Flex & Follow** pop-up (UG § Choose how Flex Time and Follow Tempo adjust individual regions, line 16010):
  - With **Off**, the region does **not** follow project tempo changes.
  - **On** follows tempo changes and manual Flex edits.
  - **On + Align Bars** also conforms to the project tempo at every downbeat, using Smart Tempo beat markers.
  - **On + Align Bars and Beats** does the same at every beat.
- 🔶 MIDI follows tempo changes automatically. Audio only follows if Flex & Follow is on, so check every audio region before changing the tempo or the tempo map.
- ✅ The defaults for new recordings and imported audio are set in **Smart Tempo project settings** (UG line 38827).
- 🔶 Time-stretching artifacts depend on the Flex algorithm and the material (drums, vocals). Varispeed is safer when the goal is only to listen or practice.

---

## 2. Project alternatives

- ✅ "Workspace" in the manual just means the editing area of a window (e.g. the Tracks area). It isn't a versioning concept (UG line 1107).
- ✅ **Project alternatives** are named versions of a project with their own settings: different cuts, mixes, etc. They're **saved inside the same project and share the same assets**. Find them under File > Project Alternatives (UG § Use project alternatives and backups, line 4163).
- ✅ **Main** always exists and can't be removed. New Alternative creates one; Edit Alternatives renames or removes them.
- ✅ Switching alternatives prompts you to save unsaved changes first. Only one is open at a time.
- ✅ Backups are per alternative. Each ⌘S saves one, up to 10 per alternative, listed newest first under File > Revert to.
- 🔶 Arrangement and mix edits stay in their alternative, but the audio files are shared, so destructive audio edits and File > Project Management > Clean Up affect **all** alternatives.
- 🧪 The window title shows the open alternative: `<project> - <alternative> - Tracks` (2026-10-06).
- 🧪 On disk: `<project>.logicx/Alternatives/000, 001, …`. Each has its own `ProjectData`, `Project File Backups/`, `Autosave/`, and `MetaData.plist` (key, signature), but **no name field**. The names only come from Logic's File menu (2026-10-08).

---

## 3. Key commands

- ✅ Key Commands window: **⌥K**, or Logic Pro > Key Commands > Edit Assignments. Control-click any menu command to open the window with that command selected (UG § Open the Key Commands window, line 40138).
- ✅ The **Action pop-up menu** is in the **top-left corner of the Key Commands window**, not in the menu bar. It holds Presets, Import, Save / Save As, Expand/Collapse All, and Copy Key Commands to Clipboard (UG line 40164).
- ✅ **Copy Key Commands to Clipboard** copies every command and its binding, ready to paste into a spreadsheet. If you search first, only the matching commands are copied (UG § Export key commands to a spreadsheet, line 40248).
- ✅ Saved key command sets go in `~/Music/Audio Music Apps/Key Commands/` by default.
- ✅ Default transport keys: **Space** = play/stop, **Return** = play/stop / go to start (UG line 3461), **R** = record, **C** = cycle (UG line 3797).
- ✅ "Most of these transport key commands have no default assignment, and need to be assigned manually." Examples are *Stop and Go to Left Locator* and *Play from Previous Bar* (UG § Use transport key commands, line 3565).
- ✅ With **Learn New Assignment** (Key Commands window, bottom right), select a command and send a MIDI message, and Logic binds that message to the command (UG § Learn a controller assignment, line 40328).
- ❓ Metronome = **K** is the long-standing Logic default but wasn't found in the manual text.

🧪 This machine (2026-10-06), from `defaults read com.apple.logic10`:
- The active set is the stock **U.S.** preset (`lastSelectedKeyCommandsPath`), and it's unchanged (`lastSelectedKeyCommandsTouched = 0`). So the manual defaults apply.
- The pref path still says `Logic Pro X.app`, but the installed app is `Logic Pro.app`. This stale path looks harmless.
- `~/Music/Audio Music Apps/Key Commands/` is empty, so no custom sets have been saved.
- `~/Library/Preferences/com.apple.logic.pro.cs` holds the controller/control surface assignments. Not inspected yet.

---

## 4. Logic and the studio's audio setup

How to script Logic (UI scripting, what's readable, gotchas) is in §6.1.

### 4.1 Reading Logic's audio setup (read-only, 2026-10-11 🧪)

| What | Where | Value now |
|---|---|---|
| Audio device | `defaults read com.apple.logic10 AudioHardwarePreferences` | "Universal Audio Thunderbolt" (in and out) |
| Main output (I/O Assignments, Stereo Output) | `StereoOutputPair` in `com.apple.logic10` | **19**, a 0-based pair: driver outputs 39–40 = **B VIRTUAL 1/2** (Twin X virtual 1/2) |
| Main output mirroring | `StereoOutputMirroring` | 0 (off) |
| Low Latency Mode | `LowLatencyMode` | 0 (off) |
| Project sample rate | `<project>.logicx/Alternatives/NNN/MetaData.plist` `SampleRate` | 48000 (both alternatives of arbitrary-overlord) |
| UAD plugins used | `strings` on `Alternatives/NNN/ProjectData` | alt 001: UAD Teletronix LA-2A Silver, UAD Pure Plate, UAD dbx 160 |
| UAD-2 DSP vs Native | `/Library/Audio/Plug-Ins/Components/` | 224 `UAD …` (DSP) components, 0 `UADx …` (Native): every UAD plugin in Logic runs on Apollo/Satellite DSP |
| Console Recall | the same scans | installed (`Console Recall.component`). Wasn't in the project at first 🔶 (no match in ProjectData strings); **Tim added it with SYNC on, 2026-10-11 ~23:40**. Console still showed session `Default-20261011` (SYNC acts only on save + reload ✅) |

- 🧪 Console Recall was tested on 2026-10-11 (snapshots `ua-console/2026-10-11_2331` → `_2332` → `_2334`).
  Baseline A7 −10.5 dB and CUE 3 mono on, mirror Line 3-4. Logic project saved 23:31:29. Then A7 → −31 dB and mono off, nothing saved.
  Closed without saving and reopened:
  - Console session became `../../../Library/Preferences/Universal Audio/extAppSyncSession`, so Recall loaded. That path held no file afterwards.
  - **A7 came back as −13.43 dB**, the `Default-20261011` value, not the −10.5 dB that was live at the save. 🔶 So Recall seems to capture Console's state when SYNC is switched on (Default at the time), not at each save. ❓ To retest: change something, save, reopen.
  - CUE 3's mirror was cleared (Line 3-4 → None), and mono was off. CUE 2's mirror (Line 7-8) survived. `UA Mixer Engine.ini` was rewritten at 23:34:32 with CUE 3 = −1. So a Recall load **can change the global cue mirrors**, even though Console sessions don't save them. ❓ Why only CUE 3?
  - ⚠️ In practice, after opening a project with Recall, check the monitor mixes (in-ears, wedge) before playing.
- Logic shows only the **driver names** (I/O Matrix) for inputs and outputs, never Console labels (Tim).
- The new-track defaults are stored in the same plist (`InputIndex`, `OutputIndex`, `InputMonitoring` per track type). For example, Vocals defaults to InputIndex 34 = driver input 35 = B MIC/LINE/HIZ 1 (the Twin X's input 1).
- ❓ **Software Monitoring** (Settings > Audio > Devices) wasn't found in the plist. Read it from the settings UI, or find its key.
- 🔶 The open alternative of arbitrary-overlord ("arb-overlord-feb") is `001`: its folder changed when the project opened (22:59), and it has 17 tracks.
- ⚠️ Counting tracks via `entire contents` of the Tracks splitter group failed this time; the query needs revisiting.

## 5. MIDI onto a Smart Tempo map

Tim's workflow is to stem the record → Smart Tempo map from the **drum stem** → bring in a MIDI
transcription. Then either (a) **the MIDI follows the tempo map** (what's used here) or
(b) the audio is flexed to the MIDI's grid. First case: *Some Might Say*, 2026-10-12.

**Setup before importing the recording** (Tim's steps 🧪, wording checked against UG § Smart
Tempo project settings, line 38843):
1. File > Project Settings > **Smart Tempo** > *Defaults for Flex & Follow Region Setting*:
   set **Set Imported Files To = On**, so Smart Tempo analyzes imported audio and places
   tempo markers.
2. Tick **Trim start of new regions** (the checkbox under *Set Imported Files To*). The
   imported region then starts at the file's **first downbeat**, which takes care of any
   silence or count-in before the music (the *Some Might Say* source has about 10 s).
3. Put the **playhead (cursor) on the first downbeat**, i.e. the bar line where the song's
   bar 1 should be, so the trimmed region lands there.

- ✅ MIDI regions always follow the project tempo. There's no Flex & Follow setting for
  MIDI (UG § The Flex & Follow audio region parameter, line 27794). So once the map exists,
  the MIDI rides it with nothing else to do.
- ⚠️ Set the LCD to Keep Project Tempo before importing. In Adapt mode "the project tempo
  does change to adapt to imported audio or MIDI files" (UG line 27894), which would overwrite
  the drum map. Auto should behave like Keep here (the stems count as a tempo reference,
  line 27902), but don't rely on it.
- ❓ The import sections (UG line 10119) don't say whether a MIDI file's tempo or markers
  come in on *import* (File > Open brings in both). To be safe, import a copy with the
  tempo events stripped (e.g. `music/one-man-band/some-might-say/midi/some-might-say_no-tempo.mid`).
- ✅ Import places the file at the playhead or drop point **rounded to the bar** (UG line 10121).
  Line up on the transcription's **first full-band downbeat**, not on bar 1, because intros
  (feedback, pickups) are often free-time on the record:
  `import bar = (Logic bar of the band's first downbeat) − (MIDI bar of that downbeat − 1)`.
- 🔶 If the MIDI drifts from a given section onward, the tempo map has a missing or extra bar
  there (or a bar Smart Tempo got wrong). Fix it in the Smart Tempo Editor with downbeat
  hints, not by moving MIDI.
- ❓ Untested: whether marker events in an *imported* SMF become Logic markers.

---

## 6. Control from an agent

🧪 Probed on Logic 11.2.2. It has no AppleScript dictionary (no `OSAScriptingDefinition`). No project was open at probe time.

### 6.1 Accessibility (UI scripting)

🧪 UI scripting is proven for the control bar and track list. It reads back state, so it closes the loop for
transport. What was read from Logic's audio setup and the Console Recall test are in §4.1.

- 🧪 Logic has almost no AppleScript dictionary of its own. Everything works through **System Events / Accessibility** (UI scripting). VS Code needs **Accessibility** permission, plus **Automation** permission for each app it controls.
- 🧪 `open "<path>.logicx"` opens a project. It can't choose an alternative; that takes a File > Project Alternatives menu click.

| Capability | Status | Method |
|---|---|---|
| Which project is open | 🧪 | window title, or `AXDocument` attribute of window 1 (file URL) |
| Tempo / time sig / key / position | 🧪 | Control Bar: `Tempo` slider, `Time Signature` / `Key Signature` pop-ups, bar/beat sliders |
| Transport state | 🧪 | Control Bar checkboxes (`Play`, `Record`, `Cycle`, `Metronome Click`, `Count In`…), value 0/1 |
| Press transport buttons | 🧪 | `click` the checkbox. Metronome Click 0 → 1 → 0 worked with Logic in the background (2026-10-06) |
| Track list + mute state | 🧪 | `AXLayoutItem` elements, description `Track N “Name”[, mute]`, in the Tracks split group |
| Read bound shortcuts | 🧪 | menu items' `AXMenuItemCmdChar` / `AXMenuItemCmdModifiers` (bitmask: 0 = ⌘, +1 ⇧, +2 ⌥, +4 ⌃, +8 no ⌘) |
| Set Varispeed | ❓ | Control Bar element, once the button is shown (see the summary in agents/control.md) |
| Edit regions, plugins, routing | ⚠️ | possible by clicking through the UI but fragile; use templates/screensets instead |

Order of preference for triggering commands:
1. Click the control bar button (transport). This doesn't need focus, and the button reports its state afterwards.
2. Click the menu item by name. This works regardless of key bindings or which pane has focus.
3. Use a keystroke only for commands that have neither. It goes to whichever pane has focus.
4. Use MIDI via IAC + Learn New Assignment. It's the most robust, but needs setup.

Gotchas:
- 🧪 `entire contents` on the whole window is slow. Scope it to the Tracks split group.
- 🧪 Submenus that Logic fills in when opened (e.g. File > Project Alternatives) read as empty until they're opened.
- 🧪 Finder aliases to `.logicx` projects couldn't be resolved by script. Store real paths.

### 6.2 MIDI in → Controller Assignments

🧪 MIDI ports present: **`Logic Pro Virtual In`** (Logic's own virtual input, no IAC needed),
`IAC Driver Bus 1`, `IAC Driver StreamDeck UAD`. 🧪 Logic's controller file
`~/Library/Preferences/com.apple.logic.pro.cs` (binary, 75 KB, updated 2026-10-12) has
~380 assignment records and names: VE-500, Launchkey Mini MK4 25, IAC Driver, StreamDeck
UAD, UM-ONE, MPK249, iPad, Network DAW Control Session, plus control surfaces **HUI**,
**TouchOSC**, **Logic Remote**. ❓ What each assignment does: read it in Logic's Controller
Assignments window (Expert view), since the file isn't parsed.

With Learn, any key command can be bound to a note or CC on `Logic Pro Virtual In` and
triggered without focus. It's one-way: there's no confirmation that it fired.

### 6.3 Key commands

🧪 Active set: the stock **U.S.** set, untouched (`lastSelectedKeyCommandsPath`,
`lastSelectedKeyCommandsTouched = 0`). The 856 live bindings are in `com.apple.logic10.plist` →
`KeyCommands`, keyed by numeric command ID (`{Modifier, Key, CharCode}`). The plist has no
command names. To get names: Key Commands window > *Copy Key Commands to Clipboard*, or read
menu items' `AXMenuItemCmdChar` (§6.1). Keystrokes go to the focused pane, so prefer
menu clicks or MIDI.

### 6.4 Control surface protocols and OSC

🧪 Logic listens on **UDP 7000** (OSC, used by Logic Remote / TouchOSC) and TCP 49828, and
Bonjour advertises `_osc._udp`. MCU/HUI emulation over a virtual port would give **track
names, fader positions, transport state as feedback**. See [uad-midi-ai](../../docs/research/uad-midi-ai.md).

- 🔶 OSC is fragile. Logic accepts it only from Bonjour-advertised TouchOSC/Lemur surfaces,
  and OSC learn reportedly broke years ago ([cycling74 thread](https://cycling74.com/forums/controlling-logic-pro-x-through-osc)).
  Logic Remote uses Apple's private Multipeer protocol. Neither is a practical API.
- ✅ **Scripter** (JavaScript MIDI FX) sees only its track's MIDI stream and plug-in parameters. It has no project or mixer access.
- ✅ No CLI. Logic 12 (Jan 2026) added no scripting API.
- An existing MCP, [MongLong0214/logic-pro-mcp](https://github.com/MongLong0214/logic-pro-mcp),
  combines CoreMIDI, Accessibility, CGEvent, a registered MCU surface (faders), a Scripter insert
  (plug-in params) and MIDI key commands, and reports each action as confirmed / uncertain / failed. It targets Logic
  12.3, but we're on 11.2.2. Worth reading for its layering even if we don't install it (its install uses Homebrew).

### 6.5 Project files

🧪 `.logicx` bundles: `Alternatives/NNN/MetaData.plist` (sample rate; ✅ also tempo, key,
time signature, track count, audio files), `ProjectData` (binary; `strings` finds plugin names;
[logicx-analyzer](https://github.com/geoffmyers/logicx-analyzer) decodes ~60%). Read-only:
never write into a bundle.

## Tests to run

- [ ] Varispeed Speed Only at −20% on a song with a tempo map: confirm every section scales and the click stays in time.
- [ ] Read and set the Varispeed value via Accessibility once the button is shown.
- [ ] Metronome = K with the stock U.S. set.
- [ ] Copy Key Commands to Clipboard and save the output here as the authoritative map.
- [ ] Inspect `com.apple.logic.pro.cs` for existing controller assignments.
- [ ] Import an SMF that has markers and a tempo into a project in Keep mode: do markers come in? Does a tempo dialog appear?
- [ ] `quit app` for non-session apps (Fastmail, Obsidian) via osascript.
