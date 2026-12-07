---
unit: logic-pro
apps: ["Logic Pro"]
tags: [logic, logic-pro, daw]
---

# Logic Pro setup

This is Tim's setup of Logic Pro, the main DAW in this studio. It is the starting point for an
agent working in Logic, and it keeps only the methods we use. The dated tests, failures and
dead ends behind them are in the [Logic control log](../../docs/research/logic-control-log.md).

- **Unit:** `logic-pro` ([inventory](../inventory/software.toml)), Logic Pro 11.2.2 on the Mac Studio
- **Product:** Apple Logic Pro. Manuals: [User Guide](../manuals/daw-video/logic-pro-mac-user-guide.md), [Instruments](../manuals/daw-video/logic-pro-mac-instruments-user-guide.md), [Effects](../manuals/daw-video/logic-pro-mac-effects-user-guide.md) (the `logichelp` skill searches them)
- **Control:** §6. Summary of every control path: [agents/control.md](../../agents/control.md)
- **Hosts:** [Superior Drummer 3](superior-drummer-3.md), [MIDI Guitar 3](midi-guitar-3.md), UAD plugins
- **Templates:** `~/Music/Audio Music Apps/Project Templates/` (midi-import, One Man, Fog-new, Logjams Template, Writing Template 1, logjams_talk_guitar)

The User Guide is cited as **UG § Heading (line N)**. Each claim is marked with how much to
trust it: ✅ stated in the manual, 🔶 inferred, 🧪 tested on this machine (with date), ❓ to test.

---

## 1. Slowing down playback with Varispeed or Flex & Follow

These are two different tools, so pick one by intent:

| Goal | Use | Touches tracks or regions? |
|---|---|---|
| Practice or record slower; hear the song faster or slower | **Varispeed**, Speed Only mode | No. It's global and switches off cleanly |
| Actually change the song's tempo | Project tempo + **Flex & Follow** on audio regions | Yes. Audio gets time-stretched |

### Varispeed

- ✅ Varispeed changes the speed of the whole project, audio and MIDI together, from −50% to
  +100% (UG § Use Varispeed in Logic Pro for Mac, line 16650). Speed Only mode keeps the pitch,
  so it's the practice mode; the other modes are tape-style and change the pitch too.
- ✅ Click the upper part of the Varispeed display for the mode and the lower part for the units
  (%, bpm, semitones, Hz). The Tempo display keeps showing the original tempo while it's on.
- 🧪 Varispeed is hidden by default (Tim, 2026-10-08). To show it, open the LCD's drop-down menu,
  choose Customize Control Bar and Display…, set the Display to **Custom** (the extra checkboxes
  only appear then), and tick Varispeed.
- 🔶 With a tempo map, Varispeed scales the whole map by the same ratio and leaves it unedited,
  so use % units: a bpm value only matches one point in the song. −10 to −20% is usually clean
  enough for practice.

### Flex & Follow

- ✅ Each audio region has a Flex & Follow setting in the Region inspector (UG line 16010). With
  **Off**, the region doesn't follow tempo changes. **On** follows them, and the Align Bars and
  Align Bars and Beats options also conform the region at each downbeat or beat.
- ✅ MIDI always follows the tempo (UG line 27794); audio only follows with Flex & Follow on.
  Check every audio region before changing the tempo or the tempo map.
- ✅ The defaults for new recordings and imported audio are in the Smart Tempo project settings
  (UG line 38827).

---

## 2. Project alternatives

- ✅ Project alternatives are named versions of a project (different cuts or mixes) saved inside
  the same project and sharing its assets, under File > Project Alternatives (UG line 4163).
  **Main** always exists. Only one alternative is open at a time, and switching asks to save
  first.
- ✅ Backups are per alternative: each ⌘S keeps one, up to 10, listed under File > Revert to.
- 🔶 Audio files are shared, so destructive audio edits and File > Project Management > Clean Up
  affect every alternative.
- 🧪 The window title shows the open alternative (`<project> - <alternative> - Tracks`). On disk
  each one is `<project>.logicx/Alternatives/000, 001, …`, and the names come only from Logic's
  File menu.

---

## 3. Key commands

The active set is Logic's stock **U.S.** set, unchanged (🧪 2026-10-06, from
`com.apple.logic10`). Open the Key Commands window with **⌥K**; Control-clicking a menu command
opens it on that command (UG line 40138).

These are the bindings read from Logic's menus (🧪 2026-12-04 and 2026-12-05). Menu items show
their key in `AXMenuItemCmdChar`, with `AXMenuItemCmdModifiers` as a bitmask (0 = ⌘, +1 ⇧,
+2 ⌥, +4 ⌃, +8 no ⌘).

| Command | Key |
|---|---|
| Play / Stop | Space |
| Record / Cycle | R / C |
| Metronome Click / Count In | K / ⇧K |
| Show or hide the editor (Piano Roll for a MIDI region) | E |
| Show or hide the Mixer | X |
| Show or hide the Inspector / Library / Smart Controls | I / Y / B |
| Show or hide the List Editors (in the Tracks area) | D |
| Show or hide the Browsers / Loop Browser / Note Pads | F / O / ⌃⇧P |
| Open Main Window, Mixer, Step Sequencer, Piano Roll, Score, Audio File Editor, Event List, Project Audio, MIDI Transform | ⌘1 … ⌘9, in that order |
| Show or hide all plug-in windows | V |
| Event Float / Region Inspector Float | ⌥E / ⌥⇧R |
| Create Marker / Rename Marker | ⌥' / ⇧' |
| Set Rounded Locators by Selection and Enable Cycle | U |
| Go To Position… / Go To Marker Number… | `/` / `⌥/` |
| Delete Track | ⌘⌫ |
| New Software Instrument Track | ⌥⌘S |
| Hide or show the selected tracks / Toggle Hide View | ⌃H / H |

Double-clicking a region also opens its editor. ✅ The manual gives **D** as Delete Duplicated
Events when the Piano Roll has focus (UG line 14578), so D depends on the focused pane; ❓ not
yet tested there. Left and Right Locator and Next and Previous Marker have no binding.

---

## 4. Logic and the studio's audio setup

These settings were read from Logic's preferences and project files (🧪 2026-10-11, read-only):

| What | Where | Value |
|---|---|---|
| Audio device | `defaults read com.apple.logic10 AudioHardwarePreferences` | "Universal Audio Thunderbolt" (in and out) |
| Main output | `StereoOutputPair` in `com.apple.logic10` | **19**, a 0-based pair: driver outputs 39–40 = **B VIRTUAL 1/2** (Twin X virtual 1/2) |
| Main output mirroring, Low Latency Mode | `StereoOutputMirroring`, `LowLatencyMode` | both 0 (off) |
| Project sample rate | `<project>.logicx/Alternatives/NNN/MetaData.plist` `SampleRate` | 48000 |
| UAD plugins | `/Library/Audio/Plug-Ins/Components/` | 224 `UAD …` (DSP) components and no `UADx` Native ones, so UAD plugins in Logic run on DSP. The midi-import template's Electric Piano is UADx Electra, an exception |
| New-track defaults | `InputIndex`, `OutputIndex`, `InputMonitoring` per track type in `com.apple.logic10` | e.g. Vocals: input index 34 = B MIC/LINE/HIZ 1 (Twin X input 1) |

- Logic shows only the driver names for inputs and outputs, never Console's labels (Tim).
- ⚠️ A project with **Console Recall** (SYNC on) can change Console's global monitor-mix mirrors
  when it opens (🧪 2026-10-11). After opening such a project, check the monitor mixes (in-ears,
  wedge) before playing. The test is in the log.
- 🧪 Software Monitoring's state is readable from its Control Bar checkbox (off, 2026-12-05).

---

## 5. MIDI into a session

### 5.1 Prepare the MIDI file

A MIDI file carries a song's order, key and region names into Logic, but not its instruments
or track names. Its markers come in only when the file is opened as a project (§5.2); in a
session, markers are made from section regions (§6.3). Prepare a copy before importing (🧪
2026-12-04):

- Put the tracks in Tim's order (Drums, Bass, Guitars, Keys/other, Vox), name them, and add
  the key signature.
- Convert the drum track for SD3 with `sd3.py remap-mid` (§5.3).
- Expect Logic to transpose a General MIDI bass region up an octave on import ("Bass (+12)").
  Reset the region's Transpose to 0 afterwards.

### 5.2 Import into the midi-import template

This is the default route (🧪 2026-12-04 and 2026-12-05, Mama, I'm Coming Home). The
**midi-import** template has its instruments loaded on named tracks (Tim updated it
2026-12-05):

| # | Track | Instrument |
|---|---|---|
| 1 | Song | Scaler 3, for the song's sections and chords (§6.3, Bring in named sections) |
| 2 | Drums | Superior Drummer 3, with the SD3 user preset **Yamaha for midi** (§5.3) |
| 3 | Bass | EZbass |
| 4 | Guit Clean | Kontakt 8: Shreddage, All-around Rhythm patch |
| 5 | Guit Lead | Kontakt 8: Shreddage, American Lead patch |
| 6 | Piano | EZkeys 2 |
| 7 | Electric Piano | UADx Electra |
| 8 | Organ | VOX Continental |
| 9 | Strings 1 | Solina V2 |
| 10 | Strings 2 | Mellotron V |

The Song track sits above the usual Drums, Bass, Guitars, Keys order as the session's guide
track. Parts without a template track stay on the GarageBand patch Logic picks. The template
opens at 110 bpm in C major, so set the tempo and key for the song.

1. Copy the template into the song's working location and open the copy.
2. Set the playhead to 1 1 1 1. Import puts regions at the playhead, not at bar 1.
3. Use File > Import > MIDI File. In the dialog, ⌘⇧G opens the Go to Folder field; set its
   value to the file's path, check it, press Return, then click Import. Each part lands on a new
   GarageBand track below the template's, with its region named from the file's track name.
4. Move each part onto its template track: select the region, ⌘X, move the track focus to the
   target with ↑/↓, then Edit > Paste at Original Position (§6.3).
5. Import doesn't bring in the file's tempo, time signatures or markers, even in Adapt mode.
   Set the tempo, add each signature change in the Signature List, and make the markers from
   the section regions (§6.3).
6. Reset the bass region's Transpose to 0, then delete the empty GarageBand tracks one by one
   (focus the track, ⌘⌫). Track > Delete Unused Tracks would also delete the template's empty
   instrument tracks.

Opening a MIDI file (File > Open, or `open -a "Logic Pro" file.mid`; answer **Don’t Close** to
keep the current project open) makes a new project with the file's tempo,
signatures, markers and track order, but only on GarageBand patches; Logic picks them from the
file's General MIDI programs and offers no choice. Use it to check what a file holds, not to
build the session.

### 5.3 Drums for SD3

Drum MIDI is converted to the notes of the SD3 user kit preset **Yamaha for midi** (Tim,
2026-12-05). The kit has the toms on 47, 45 and 43 (rack 1, rack 2, floor), crashes on 49 and
57, and the ride on 51 with the bell on 53. Convert the file, then load that kit in SD3 on the
Drums track (library menu: SL-SUPERIOR_DRUMMER_3, then User presets).

```bash
uv run agents/sd3/sd3.py remap-mid IN.mid             # what each note will play
uv run agents/sd3/sd3.py remap-mid IN.mid OUT.mid     # write the converted copy
```

The map and its rules are in [agents/sd3](../../agents/sd3/README.md). After import, open the
region in the Piano Roll and run its Edit > Delete MIDI Events > Duplicates, which removes notes
doubled at the same position and pitch (§6.3). Mama's file had 19 doubled kicks.

### 5.4 Onto a Smart Tempo map

This route is for playing along with a recording (🧪 *Some Might Say*, 2026-10-12). Make a
Smart Tempo map from the record's **drum stem**, then bring in the transcription, which follows
the map.

1. In File > Project Settings > Smart Tempo, set **Set Imported Files To = On** and tick **Trim
   start of new regions**, so the imported stem starts at its first downbeat.
2. Put the playhead on the bar where the song's bar 1 should be, and import the stem.
3. Set the LCD's Project Tempo pop-up to **Keep** (it reads "Keep Tempo"), then import a copy
   of the MIDI file with its tempo events stripped (`scripts/sections_mid.py` writes none). Adapt mode would overwrite the drum map (UG line 27894).
4. Import at the bar of the band's first full downbeat, not at bar 1, because intros are often
   free-time: `import bar = (Logic bar of that downbeat) − (MIDI bar of that downbeat − 1)`.

- ✅ MIDI regions always follow the project tempo (UG line 27794).
- 🔶 If the MIDI drifts from one section on, the tempo map has a wrong bar there. Fix it in the
  Smart Tempo Editor with downbeat hints, not by moving the MIDI.

---

## 6. Control from an agent

Logic has no AppleScript dictionary and no CLI (🧪 Logic 11.2.2), so an agent drives it through
System Events and Accessibility. VS Code needs Accessibility permission, and Automation
permission for each app it controls. Everything is read-only by default: before a change,
confirm it with Tim, keep the prior state, and read the result back. An agent doesn't save
projects; Tim does.

### 6.1 Accessibility (UI scripting)

An agent acts on Logic in this order of preference (Tim, 2026-12-05):

1. A **key command** (§3), sent only after these checks pass at that moment: Logic is the
   frontmost app, its main window is the only window open (no plug-in, list or float windows),
   and the right pane has focus. When Tim types in VS Code, keystrokes land there instead.
2. A **menu click** by name, when there's no key command or the focus can't be confirmed. Menus
   follow the focused pane or window: with the Mixer or a list window (the Marker List)
   focused, the Edit menu is its own. A click on a track header gives the Tracks area focus
   again, even with the Mixer open (🧪 2026-12-06).
3. **Setting an Accessibility value** for sliders and fields: tempo, playhead, region transpose,
   a signature numerator, the Go to Folder path.
4. **Typing text**, only after a screenshot shows the right field open. Logic's inline editors
   never report as focused, and blind typing runs as key commands.

Read back every step: from Accessibility values where they exist, otherwise from a screenshot.
Edit > Undo History lists each edit with its time; turn on its Mixer and Plug-In filters to see
those changes. Kontakt's and other plug-ins' internal state isn't recorded there, and Logic's
autosave doesn't keep plug-in data, so screenshot plug-in windows before track edits.

These are the traps found so far:

- Edit > Delete goes to the focused area. With the Piano Roll open it deletes the region's
  notes, not the region. Close the editor first and check the track's region count drops.
- With notes selected in the Piano Roll, ↑/↓ moves the notes. Deselect them before using arrow
  keys to move the track focus.
- The View menu can say "Show Editor" while the editor is open. Read the editor's state from a
  screenshot.
- A System Events `click at` in the Tracks area does nothing useful: it deselects regions and
  doesn't select tracks. Select regions through `AXSelected`, and select tracks with a real
  Quartz click on the header (§6.3). Real clicks move Tim's mouse pointer, so use them only for
  clicks with no Accessibility equivalent, and never double-click a header (that opens the
  rename editor).
- Deep Accessibility walks are slow, worst with the Piano Roll open. Scope the search, and skip
  `AXLayoutItem`, `AXLayoutArea`, `AXRow` and `AXCell` children.
- Finder aliases to `.logicx` projects don't resolve by script. Store real paths.

### 6.2 Where things are

These paths hold in Logic 11.2.2 (🧪 2026-12-04 to 2026-12-06). `tw` is
`first window whose name ends with "Tracks"`.

| Element | Path | What it gives |
|---|---|---|
| Control Bar display | `group of tw whose description is "Control Bar"` > `group 1` | Tim's custom display (2026-12-05), in order: Display Mode pop-up; `Playhead Position` (bar, beat, division, tick); a second `Playhead Position` (hour, minute, second, frame, sub frame); the left and right locators (groups described by their position, `0001  1  1  001`, with bar … tick sliders); Sample Rate and I/O Buffer Size pop-ups; Varispeed mode pop-up, `Varispeed` group (three sliders) and unit pop-up; `Tempo` slider; Project Tempo pop-up (KEEP / ADAPT / AUTO; it has no Accessibility value, so read it from a screenshot); `Time Signature`, `Key Signature` and Division pop-ups |
| Control Bar buttons | the Control Bar group's own buttons and checkboxes | each `help` starts with the name and shortcut ("Cycle   C", "Metronome Click   K", "Count In   ⇧K"); find them with `whose help starts with`. Transport (Play, Record, Cycle, Go to Beginning, Forward, Rewind, Play from Left Locator, Go to Selection Start, Go to Left / Right Locator, Go to Position), Replace, Autopunch, Set Punch In / Out Locator, Software Monitoring, Low Latency Monitoring, **Set Left / Right Locator by Playhead**, Set Left / Right Locator Numerically, Varispeed on/off, Solo, Count In, Metronome Click, Master Volume |
| Track headers | `group of tw whose description is "group"` > `group 2` > `UI element 1` > `UI element 2` > `UI element 1` > `UI element 1` | one `AXLayoutItem` per track (`Track 1 “Drums”`); its `UI element 1` is the Has Focus radio (value 1 = focused), plus Mute and Solo checkboxes |
| Regions | same group 2 > `UI element 1` > `UI element 2` > `scroll area 2` > `UI element 1` | one `AXLayoutArea` per track, holding an `AXLayoutItem` per region (description = name, ", muted" when muted); `AXSelected` is settable; `position` x gives the start |
| Tracks area menu bar | `UI element 8 of tw` > `UI element 1` | `AXMenuButton`s Edit, Functions and View; checkbox "Waveform Zoom"; group 12 with checkboxes "Vertical Auto Zoom" and "Horizontal Auto Zoom"; sliders "Vertical Zoom" and "Horizontal Zoom" |
| Region inspector | `group of tw whose description is "Inspector"` > `list 1` > `group 1` | `text field 1` = region name; outline rows: 1 Mute, 2 Loop (checkboxes), 5 Transpose (slider) |
| Piano Roll menus | `UI element 9 of tw` > `UI element 2` > `UI element 1` (when the editor is open) | `AXMenuButton`s Edit, Functions and View; click one, then its `menu 1` items. Its note-count label ("699 Notes") is read from a screenshot |
| Mixer | with X on, the `AXLayoutArea` "Mixer" in `tw` | one strip per track: name, mute, solo, fader, pan, automation, and an `AXGroup` per plug-in, named after it, with a "bypass" checkbox |
| Signature List | Window > Open Signature List: `group "Signature"` | button "Create new Time/Key Signature Change"; table rows with the position in cell 1's group description and the numerator in `slider 1` of cell 3 |
| Marker List | Navigate > Open Marker List: `group "Marker"` | its own `AXMenuButton`s Edit, Options and View (find them by description); table rows with the position, name and length (`12 0 0 0`); "Number of Items" text ("8 Markers") |

### 6.3 Recipes

Each recipe was run and read back on the dates given.

| Task | Method |
|---|---|
| Select one region (🧪 12-04) | Set `AXSelected` true on its `AXLayoutItem`, then check it's the only selected region |
| Jump to a track by name (🧪 12-05) | Read the track headers, find the name (e.g. "Bass" → `Track 2 “Bass”`), take its header's `position`, and post a **real** mouse click (Quartz `CGEventPost`, via `uv run --with pyobjc-framework-Quartz`) at the header's left edge (x + 9, y + 28), on the track number, away from the name field. Read Has Focus back. It adds no undo step and leaves the region selection alone. The header must be on screen: check its position is inside the visible track list, which the Mixer shortens. If it isn't, focus a visible track and step with ↑ / ↓ (below). A System Events `click at` there does nothing |
| Move the track focus one step (🧪 12-04, 12-06) | ↑ / ↓ (key codes 126 / 125), reading Has Focus after each press. The view scrolls to follow, so this reaches tracks out of view |
| Move a region to another track (🧪 12-04 to 12-06) | Edit > Select > Deselect All, select the one region and check it is the only one selected, ⌘X, focus the target track with a header click, Edit > Paste at Original Position. The header click keeps the Edit menu the Tracks area's, even with the Mixer open. The region keeps its bar. Move regions **one at a time**: a cut from several tracks pastes back onto their own tracks. Setting `AXSelected` false doesn't reliably deselect, so use Deselect All |
| Delete a region (🧪 12-05) | Editor closed, region selected, Edit > Delete; check the track's region count |
| Delete a track (🧪 12-05, 12-06) | Check it has no regions, focus it, ⌘⌫ |
| Set the tempo (🧪 12-05) | `set value` on the Tempo slider moves 1 bpm per call; loop until it reads the target |
| Set the playhead (🧪 12-05) | Loop `set value` on the bar, beat, division and tick sliders until each reads back (tick can take ~240 calls) |
| Add a time signature change (🧪 12-05) | Set the playhead to the bar, open the Signature List, press Create new Time/Key Signature Change with the type pop-up on Time, then set the new row's numerator slider |
| Create a marker (🧪 12-05) | Set the playhead, then Navigate > Create Marker (⌥'). Markers are named Marker 1, 2…; naming them means typing, so make named markers from section regions instead (below) |
| Bring in named sections (🧪 12-06, Car) | Write the file with `scripts/sections_mid.py` (one MIDI track per section, no tempo events). With a tempo map, check the LCD reads Keep Tempo (§5.4). Set the playhead to the bar of the song's bar 1, then File > Import > MIDI File (§5.2). Each section lands as one region, named after it, on its own new track. Move the regions onto the Song track one at a time, delete the empty tracks one by one, then make the markers from the regions (below). The tempo map is untouched |
| Empty the section regions (🧪 12-06, Car) | Section regions carry no notes: the Song track hosts Scaler 3, and the chords live in Scaler (Tim, 2026-12-06). Select the Song track's section regions, open the editor on its **Piano Roll** tab (it reads "All Regions selected (N)"), then use the Piano Roll's own Edit menu button: Select > All, then Delete. Edit > Undo reads "Undo Delete"; the regions stay, empty |
| Export the tempo map (🧪 12-06, Car) | Write a MIDI file with one note held from bar 1 past the song's end (no tempo events), set the playhead to 1 1 1 1, import it (it lands on its own new track), select only that region, File > Export > **Selection as MIDI File…** (⌥⌘E). In the "Save MIDI File as:" sheet, ⌘⇧G sets the folder and `text field 1` the name. The file is type 0 at 480 ticks a beat and holds every tempo event of the Global Tempo track (Car: 39, Smart Tempo), the time signature, and the project's markers from the global Marker track as marker meta events (start points only: marker lengths are dropped). Other tracks' regions aren't exported, so the section regions' names don't appear. Then delete the region (editor closed, Tracks area focused) and the track |
| Markers from section regions (🧪 12-05, 12-06) | Clear old markers with the Marker List's own **Edit** menu button (`first menu button … whose description is "Edit"`: Select All, then Delete; read "Number of Items"). Close the Marker List, give the Tracks area focus (click a visible track header; the main Edit menu changes with the focused area), select the section regions, then Navigate > Other > **Create Marker for Region/Marquee Selection** (that name on 12-05 and again on 12-06 at 14:45; one 12-06 run recorded "Create Marker for Region Selection"). Edit > Undo then reads "Undo Markers from Regions"; if it doesn't, nothing was made. Each region becomes a marker with its name and real length |
| Set the key signature (🧪 12-05) | Signature List: row 2's Key pop-up (`pop up button 1` of the row's third cell) takes `AXPress`, and its menu items are readable and clickable (`E♭ Major`) |
| Load an instrument plug-in (🧪 12-05) | Focus the track; in the Inspector's left channel strip (`AXLayoutItem` named after the channel), press the instrument slot group's **list** button. The plug-in menu isn't in Accessibility and typing only type-selects, so walk it with real mouse moves (AU Instruments > developer > plug-in > Stereo), screenshotting each level, and click the last item. A new Software Instrument Track may come with the previous instrument (SD3 here), on its own new channel; check the Channel row before replacing it |
| Load a plug-in preset (🧪 12-05) | Click the plug-in window's header preset field; `.aupreset` files in `~/Library/Audio/Presets/<developer>/<plug-in>/` are listed by name. The track takes the preset's name. Close the window with its close button, not ⌘W |
| Region transpose, mute, loop (🧪 12-05) | Region inspector rows; the transpose slider takes its value in one call |
| Open or close the editor (🧪 12-05) | Select the region, then E |
| Delete doubled notes (🧪 12-05) | Piano Roll Edit > Delete MIDI Events > Duplicates; count with Edit > Select > All, then Deselect All |
| Set the locators exactly (🧪 12-05) | Set the playhead with its sliders, press **Set Left Locator by Playhead**; repeat for the right. Read them back from the locator groups' descriptions. Turn Cycle on with its checkbox |
| Loop a section (🧪 12-04) | Marker List: select the marker's row, press U (locators to the next marker, Cycle on), Navigate > Go To > Left Locator, Space |
| Bypass a plug-in (🧪 12-04) | Mixer (X): `AXPress` the plug-in group's "bypass" checkbox; it reads back |
| Fit all tracks and regions in view (🧪 12-05) | Press the Tracks area's **Vertical Auto Zoom** and **Horizontal Auto Zoom** checkboxes on, then off again; the fitted view stays. This does what Tim does by double-clicking each zoom slider's knob (✅ "fill the available space", UG line 2011). The zoom sliders' values don't update in Accessibility, so check the result from a screenshot. Zooming moves the track headers, so read header positions again before a header click |
| Restore the window layout (🧪 12-04) | The screenset menu (named by its number) > Revert to Saved |

### 6.4 Other control paths

These paths exist but aren't used yet. The research is in the log.

- With Learn New Assignment (Key Commands window), any key command can be bound to a note or CC
  on **Logic Pro Virtual In** and triggered without focus. It's one-way, with no confirmation.
- An MCU/HUI control surface over a virtual port would report track names, faders and
  transport state. It isn't set up.
- Project files are for reading only. `Alternatives/NNN/MetaData.plist` gives the tempo, key,
  signature at bar 1, track count and sample rate, and `strings` on `ProjectData` lists plug-in,
  track, region and marker names. Logic ignores edits to `MetaData.plist`.

---

## Tests to run

- [ ] Varispeed Speed Only at −20% on a song with a tempo map: does every section scale and the click stay in time?
- [ ] Set the Varispeed value through its Control Bar sliders (they read 0.0 with Speed Only and Percentage, 2026-12-05).
- [ ] D as Delete Duplicated Events with the Piano Roll focused.
- [ ] Copy Key Commands to Clipboard and save the output as the full key map.
- [ ] Carry a Song track's section regions to Ableton or LUNA as MIDI (Tim's idea, 2026-12-04). The regions and their markers work in Logic (Car, 2026-12-06), and U loops a section (§6.3).
