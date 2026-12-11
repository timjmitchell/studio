# Logic control log

This log keeps the dated tests, failures and research behind the
[Logic Pro setup](../../data/user-notes/logic-pro.md). On 2026-12-05 the user note was cut down to
the methods we use. The whole earlier doc is archived below, unchanged: sections 1–3 as of the
last commit, sections 4–6 as of 2026-12-05. Paths and anchors inside the archive point at the
old layout.

## Conclusions (2026-12-05)

These are the decisions the tests led to. The user note holds the methods themselves.

- MIDI goes into a session through a copy of the midi-import template: import at bar 1, move
  each region onto its template track, then fix the tempo, time signatures, markers and the bass
  region's +12 transpose. Opening a MIDI file as a new project can't choose instruments, so it's
  only a way to read a file's tempo and markers.
- Drum MIDI is converted with `sd3.py remap-mid` for the "Yamaha for midi" kit, and doubled hits
  are removed with the Piano Roll's Delete MIDI Events > Duplicates.
- An agent acts on Logic with key commands first (after its focus checks), then menu clicks,
  then by setting Accessibility values. It types text only after a screenshot shows the field.
  Every step is read back.

## Dead ends

These were tried and are not used. The archive has the detail.

- Typing a track name into its inline editor: Accessibility can't confirm the editor is open,
  and four blind renames ran as key commands.
- Setting the locators by their sliders: they move one step or overshoot. Set the playhead and
  press the Control Bar's Set Left / Right Locator by Playhead buttons instead (🧪 2026-12-05),
  or select a marker row or region and press U.
- A System Events `click at` in the Tracks area: it only deselects.
- Setting a track header's `AXSelected`, pressing Has Focus or the Mixer's Setting button to
  move the track focus: none of them moved it, nor did a System Events `click at` on the header.
  ↑/↓ moves it one track at a time, and a real Quartz click on the header jumps straight to a
  track (🧪 2026-12-05: Track 1 → 2 → 11, no undo step, region selection unchanged).
- Editing `MetaData.plist`: Logic ignores it. Same-length name edits in `ProjectData` worked on a
  copy but were dropped as a method (Tim, 2026-12-05): rename in Logic or in the MIDI file.
- OSC, Scripter and MCU/HUI surfaces as a general API: OSC only accepts Bonjour-advertised
  surfaces, Scripter sees only its own track, and MCU hasn't been set up.
- The "copy the current environment" choice the manual describes for opening a MIDI file: it
  never appeared in Logic 11.2.2.
- Adapt mode to take a MIDI file's tempo on import: the tempo stayed at the project's.
- Naming markers without typing by hand (2026-12-05, Mama, 13 markers). In the List Editors'
  Marker tab (View > Show List Editors; **D** did nothing while the Tracks area lacked focus),
  the name cells are plain `AXCell`s with no settable value, and a real double-click only
  selected the row. With a marker selected, ⇧' opened the marker text pane, an `AXTextArea`
  ("Marker ##") whose value isn't settable; `set focused` didn't focus it, a real click did,
  but ⌘A and typed text left it unchanged and deselected the row. No other state changed.
  Creating markers with ⌥' at the playhead works; one of nine silently failed (bar 45), so
  read the Marker List back after creating them.

## Archive

### 1. Slowing down playback with Varispeed or Flex & Follow

These are two different tools. Pick one by intent:

| Goal | Use | Touches tracks/regions? |
|---|---|---|
| Practice or record at a slower speed; hear the song faster/slower | **Varispeed** (Speed Only) | No. It's global and switches off cleanly |
| Actually change the song's tempo | **Project tempo + Flex & Follow** on audio regions | Yes. Audio gets time-stretched |

#### Varispeed

- ✅ Speeds up or slows down the **entire project**, audio and MIDI together, from −50% (half tempo) to +100% (double). It's meant for "checking how a project might sound at a faster or slower tempo, and for practicing or recording a performance at a lower speed" (UG § Use Varispeed in Logic Pro for Mac, line 16650).
- ✅ Modes (click the **upper** part of the Varispeed display):
  - **Speed Only** pitch-shifts the master output to cancel the pitch change. *Speed changes, pitch doesn't.* ← the practice mode
  - **Varispeed (Speed and Pitch)** is tape-style; pitch follows speed.
  - **Varispeed and MIDI** is tape-style and also transposes *External* MIDI tracks to match (quantized to semitones).
- ✅ Units (click the **lower** part of the display): % · resulting bpm · detune (st) · tuning reference (Hz). Drag vertically on the value, or double-click to type.
- ✅ The control bar's Tempo display keeps showing the **original** tempo while Varispeed is on.
- 🔶 Speed Only works by pitch-shifting the whole mix, so expect some artifacts at large settings. −10 to −20% is usually fine for practice.

##### Showing the Varispeed button

Varispeed is **hidden by default**. It isn't in the standard control bar LCD display.

🧪 Tested by Tim (2026-10-08):
1. Click the **drop-down menu in the display** (the LCD in the middle of the control bar).
2. Choose **Customize Control Bar and Display…**
3. Under the **Display** checkboxes, choose **Custom**. Only then do Varispeed and the other optional display items become available to tick.
4. Tick **Varispeed**.

✅ The manual's wording of the same path: "Control-click the control bar, choose Customize Control Bar and Display from the shortcut menu, choose Custom from the LCD pop-up menu, then select the Varispeed checkbox."
The non-obvious part is step 3. With the display on a preset (e.g. *Beats & Project*), the extra checkboxes aren't available.

##### Varispeed with a tempo map

- ✅ In **bpm** units, the readout is "the resulting tempo, dependent on the current tempo, which changes along with any tempo changes in the project."
- 🔶 So Varispeed **doesn't flatten or override a tempo map**. It scales the whole map by the same ratio (e.g. −20%: 122 → ~97.6, 130 → 104, 150 → 120). Bars, beats, markers, regions and the click all stay lined up.
- 🔶 Use % units with a tempo map. A bpm value only matches one point in the song; a percentage means the same thing everywhere.
- 🔶 The tempo map itself isn't edited. Turning Varispeed off returns everything to normal.

#### Flex & Follow

- ✅ Per audio region, in the Region inspector's **Flex & Follow** pop-up (UG § Choose how Flex Time and Follow Tempo adjust individual regions, line 16010):
  - With **Off**, the region does **not** follow project tempo changes.
  - **On** follows tempo changes and manual Flex edits.
  - **On + Align Bars** also conforms to the project tempo at every downbeat, using Smart Tempo beat markers.
  - **On + Align Bars and Beats** does the same at every beat.
- 🔶 MIDI follows tempo changes automatically. Audio only follows if Flex & Follow is on, so check every audio region before changing the tempo or the tempo map.
- ✅ The defaults for new recordings and imported audio are set in **Smart Tempo project settings** (UG line 38827).
- 🔶 Time-stretching artifacts depend on the Flex algorithm and the material (drums, vocals). Varispeed is safer when the goal is only to listen or practice.

---

### 2. Project alternatives

- ✅ "Workspace" in the manual just means the editing area of a window (e.g. the Tracks area). It isn't a versioning concept (UG line 1107).
- ✅ **Project alternatives** are named versions of a project with their own settings: different cuts, mixes, etc. They're **saved inside the same project and share the same assets**. Find them under File > Project Alternatives (UG § Use project alternatives and backups, line 4163).
- ✅ **Main** always exists and can't be removed. New Alternative creates one; Edit Alternatives renames or removes them.
- ✅ Switching alternatives prompts you to save unsaved changes first. Only one is open at a time.
- ✅ Backups are per alternative. Each ⌘S saves one, up to 10 per alternative, listed newest first under File > Revert to.
- 🔶 Arrangement and mix edits stay in their alternative, but the audio files are shared, so destructive audio edits and File > Project Management > Clean Up affect **all** alternatives.
- 🧪 The window title shows the open alternative: `<project> - <alternative> - Tracks` (2026-10-06).
- 🧪 On disk: `<project>.logicx/Alternatives/000, 001, …`. Each has its own `ProjectData`, `Project File Backups/`, `Autosave/`, and `MetaData.plist` (key, signature), but **no name field**. The names only come from Logic's File menu (2026-10-08).

---

### 3. Key commands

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


### 4. Logic and the studio's audio setup

How to script Logic (UI scripting, what's readable, gotchas) is in §6.1.

#### 4.1 Reading Logic's audio setup (read-only, 2026-10-11 🧪)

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

### 5. MIDI onto a Smart Tempo map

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
- 🧪 *Opening* an SMF (`open -a "Logic Pro" <file>.mid`, the same as File > Open) makes a new
  untitled project with the file's tempo, time signatures (a 3/8 pickup bar stays bar 1, so
  Logic's bars match the transcription's), **markers**, and one track per MIDI track, named
  from the file and given a General MIDI–mapped patch. The key stays C major when the file has
  none. Logic labelled the bass region "Basse (+12)" ❓ (a region transpose?). Nothing is saved
  until you save (I'm Not Your Steppin' Stone, Logic 11.2.2, 2026-12-04).
- 🧪 Second file, predicted before opening and then checked (Mama I'm Coming Home, a commercial
  SUPMIDI file, 2026-12-04): tempo 72, 4/4 with a 2/4 bar at 62 (Signature List), key C major,
  tracks in file order, four markers at their bars. **Unnamed markers stay unnamed**, and
  unnamed tracks give unnamed regions. Region names come from the file's track names, even
  junk ones ("SUPMIDI(C)2014", the song title).
- 🔶 The bass region was "(+12)" in both files: Logic seems to transpose General MIDI bass
  regions up an octave on import. Check the region's Transpose before playing along.
- ✅ The guide: opening a MIDI file "automatically creates software instrument tracks for each
  MIDI track, and assigns an appropriate GarageBand instrument to each"; holding **Option** while
  opening makes external MIDI tracks instead. A copyright mark becomes marker text (UG § Open a
  MIDI file, line 10145). It doesn't say how "appropriate" is decided.
- 🔶 Track names are Logic patch names chosen from the General MIDI program, but not from the
  program alone: program 29 (overdriven guitar) became "British Stack Synth Lead" on a track
  named "Lead" and "Hard Rock" on a track named after the song. Seen so far: 25 → Steel String
  Acoustic, 27 → Classic Clean, 33 → Simple Foundation, 52 → Classical Ensemble, 66 → Saxophone,
  3 → Before Talkies, drums → SoCal.
- 🧪 A prepared file (Mama I'm Coming Home, 2026-12-04: tracks reordered and renamed, the four
  blank markers named, an E♭ key signature added, notes untouched) opened with: **track order
  as in the file** (Tim's order, Drums Bass Guitars Keys/other Vox), **key E♭ major**, **named
  markers**, and **regions named from the file's track names**. Track names still came from the
  patches (SoCal, Simple Foundation, Steel String Acoustic, Classic Clean, Hard Rock, Classical
  Ensemble). The bass region was "Bass (+12)" again.
- 🧪 The track name doesn't steer the patch: program 29 named "Lead Gtr" still became "Hard
  Rock". Why Steppin' Stone's program-29 "Lead" became "British Stack Synth Lead" is ❓ (its
  channels were 7/8 rather than 3/4).
- So prepare the MIDI file for order, key, markers and region names; track names and sounds
  are set in Logic afterwards (rename, Library, or a saved channel strip setting).
- 🧪 The file can't pick third-party instruments (SD3, EZbass), and an open project doesn't
  help (2026-12-04, a copy of the One Man template open). *Opening* the MIDI file only asked
  "close the current project before opening a new project?" (Close / Don't Close / Cancel). With
  Don't Close it made a new untitled project with the same GarageBand patches. The guide's
  "create a new environment or copy the current environment" choice (UG line 10139) never
  appeared in Logic 11.2.2.
- 🧪 *File > Import > MIDI File* into the template added six new tracks with the same
  GarageBand patches below the template's tracks. It didn't use the template's SD3 Drums track,
  even though the names match. The project kept its own tempo (110, Keep mode), so the file's
  72 bpm didn't come in. The Go to Folder field (⌘⇧G) in the Import dialog takes a typed path;
  it was focused and read back before Return.
- 🧪 **The midi-import template route works** (2026-12-04, Mama on a scratch copy of
  `~/Music/Audio Music Apps/Project Templates/midi-import.logicx`). The template's tracks are Drums
  (Superior Drummer 3), Bass (EZbass), Piano (EZkeys 2), Electric Piano (UADx Electra),
  Organ (VOX Continental), Strings 1 (Solina V2) and Strings 2 (Mellotron V). The steps:
  1. Import the prepared file (File > Import > MIDI File, ⌘⇧G path, Import). The parts land on
     new GarageBand tracks below the template's, with regions named from the file's track names.
  2. Select one region by setting `AXSelected` on its `AXLayoutItem` (Tracks contents > the
     track's `AXLayoutArea` > the region). The inspector then reads "Region: Drums". A System
     Events `click at` in the Tracks area only deselects.
  3. **Edit > Cut**, move the track focus to the target track with ↑/↓ (only with Logic in
     front and its single window open), and read back the header's **Has Focus** radio button.
     Setting `AXSelected`, pressing Has Focus or the mixer's Setting button didn't move the
     focus.
  4. **Edit > Paste at Original Position.** The region keeps its bar. The Mixer must be closed:
     with it open, the Edit menu is the Mixer's and has no Paste at Original Position.
- 🧪 The template route doesn't fix everything. Adapt mode didn't take the MIDI file's tempo
  on import (it stayed 110), and the 2/4 bar and markers didn't come in either. The bass region
  still carried Transpose +12 after the move.
- 🧪 Those can all be fixed through Accessibility without typing (2026-12-05, same scratch
  project). Each step was read back:
  - Region Transpose is the `AXSlider` in the Region inspector row whose text field reads
    "Transpose:". Setting its value to 0 worked in one step.
  - Tempo is the Control Bar slider with description "Tempo". Each `set value` moves it only 1
    bpm toward the target and `AXDecrement` moves 10, so loop `set value` until it reads back.
  - The playhead is the Control Bar group "Playhead Position", with sliders "bar", "beat",
    "division" and "tick". Loop `set value` on each (the tick field takes up to ~240 steps).
    `AXDecrement` on tick wraps into the previous beat.
  - A signature change goes in through Window > Open Signature List. Put the playhead on the
    bar and press **Create new Time/Key Signature Change** with the type pop-up on Time. The new
    row's numerator is `slider 1` of its third cell (it came in as 5/4), so set it there.
  - Markers come from Navigate > Create Marker at the playhead. They're named Marker 1, 2…;
    renaming them takes typing. Check them in Navigate > Open Marker List.
  - ⚠️ Edit > Delete goes to whichever area has key focus. With the Piano Roll open, it deleted
    the region's notes and left an empty region (undone). Close the editor (View > Editor
    toggles it) before deleting a region, and check that the track's region count drops.
  - File > Import > MIDI File puts the regions at the **playhead**, not at bar 1. Set the
    playhead to 1 1 1 1 first. In the Import dialog's Go to Folder field (⌘⇧G), `set value` of
    the focused text field works, so the path needn't be typed.
  - To delete one track, move the focus with ↑/↓ (as above), read back Has Focus, then use
    Track > Delete Track. Track > Delete Unused Tracks would also remove the template's empty
    instrument tracks.
- 🔶 Routes left to try: copy the template's channel strip onto the opened file's track
  (Setting > Copy / Paste Channel Strip Setting, UG line 21071), File > Import > Logic Projects
  (Track Import can bring plugins onto existing tracks, UG line 4297), or MusicXML import, which
  puts parts on tracks with the same name (UG line 29184). Templates: One Man has SD3 on
  Drums (Bass is an audio track); Fog-new has EZbass.

---

### 6. Control from an agent

🧪 Probed on Logic 11.2.2. It has no AppleScript dictionary (no `OSAScriptingDefinition`). No project was open at probe time.

#### 6.1 Accessibility (UI scripting)

🧪 UI scripting is proven for the control bar and track list. It reads back state, so it closes the loop for
transport. What was read from Logic's audio setup and the Console Recall test are in §4.1.

- 🧪 Logic has almost no AppleScript dictionary of its own. Everything works through **System Events / Accessibility** (UI scripting). VS Code needs **Accessibility** permission, plus **Automation** permission for each app it controls.
- 🧪 `open "<path>.logicx"` opens a project. It can't choose an alternative; that takes a File > Project Alternatives menu click.

| Capability | Status | Method |
|---|---|---|
| Which project is open | 🧪 | window title, or `AXDocument` attribute of window 1 (file URL) |
| Loop a section | 🧪 2026-12-04 | Navigate > Open Marker List; `select row N` of its table; keystroke `u` (Set Rounded Locators by Selection and Enable Cycle). The locators go from that marker to the next one, and Cycle turns on, even when the marker is one tick long. Then Navigate > Go To > Left Locator and keystroke space. Played and looped the Steppin' Stone bridge, bars 30–40 |
| Read markers | 🧪 2026-12-04 | Marker List table: each row's cell 2 holds an `AXGroup` whose description is the position (`30 1 1 1`), cell 3 an `AXCell` whose description is the name, cell 4 the length |
| Read locators and playhead | 🧪 2026-12-04 | with the LCD set to **Custom**, the Control Bar's inner group has the playhead (bar, beat, division, tick sliders) and two groups whose descriptions are the left and right locators (`0030  1  1  001`) |
| Set locators by their sliders | ✗ 2026-12-04 | the locator sliders say they're settable, but setting a value moves one step and `AXIncrement` overshoots unpredictably. Use a selection plus U instead |
| Read track headers | 🧪 2026-12-04 | Tracks group > split group > split group 2 > scroll area 1 > `Tracks header`: one `AXLayoutItem` per track (`Track 1 “Saxophone”`) with Has Focus, Mute, Solo, Record Enable, Input Monitoring, pan and Volume sliders, and the name as an `AXTextField`. A track made from a MIDI file is named after its patch, not the file's track; the file's name goes on the region |
| Rename a track | 🧪 once, unreliable (2026-12-04) | `AXPress` on the track's name `AXTextField` opens the inline editor with the name selected; typing and Return renamed Track 6 to "1 Drums". Accessibility never reports the editor as focused, and on the next four tracks the press opened nothing, so the typed names ran as key commands. Only type after a screenshot of that track's header shows the editor open. Setting the field's value, setting the row's `AXSelected`, and Track > Rename Track without a selected track do nothing |
| Mixer channel strips | 🧪 2026-12-04 | with the Mixer open (X, or View > Show Mixer), the Tracks window has an `AXLayoutArea` "Mixer" with one `AXLayoutItem` per strip (Stereo Out and Master included). Each holds: name field, mute and solo buttons (value on/off), volume fader and pan sliders, peak meter ("signal clipping on/off"), the automation group (described by its mode and state, "Read, automation enabled" or "Read, automation disabled" after the strip's automation button is turned off, with an `automation` checkbox true/false; Tim turned it off on all six tracks and it read back 2026-12-04), output, send and empty plug-in slots, and **one `AXGroup` per loaded plug-in, named after it** (Channel EQ, Amp, Pedalboard, Sampler…) |
| Bypass a plug-in | 🧪 2026-12-04 | in the plug-in's group, `AXPress` the checkbox described "bypass"; its value reads back (false = active). Saxophone's Channel EQ: false → true → false. The instrument (Sampler, Sculpt…) has the same checkbox; bypassing it silences the track |
| Channel strip Setting menu | 👁 2026-12-04 | the strip's button whose help starts "Setting button" opens, on `AXPress`, a menu that Accessibility doesn't expose (see it by screenshot; Escape closes it). Items: Next / Previous Channel Strip Setting, Copy / Paste Channel Strip Setting, Paste Plug-ins Only, Paste Sends Only, **Bypass All Effect Plug-ins**, Remove Bypassed Plug-ins, Remove Empty Insert Slots, Remove All Effect Plug-ins, Remove All Sends, Reset Channel Strip, Save Channel Strip Setting as…, Save as Performance…, Delete Channel Strip Setting (Tim: "where a lot of functions are"). Pressing it also **selects that track** (inspector "Track: Saxophone") |
| Control Bar buttons by name | 🧪 2026-12-04 | each button's `help` names it: "Cycle …", "Record …", "Play …", "Stop …", "Metronome Click …". Find them with `whose help starts with`, not by index (the order changes with the layout) |
| Audit what changed | 🧪 2026-12-04 | Edit > Undo History lists each edit with its time; screenshot it. Mixer and plug-in changes appear only with its Mixer / Plug-In filters on, so read mute, solo, pan and volume from the track headers too |
| Restore the window layout | 🧪 2026-12-04 | the screenset menu (the menu-bar item named by its number, e.g. "1") > Revert to Saved |
| Region Loop and Mute | 🧪 2026-12-04 | Inspector > list > group 1 > outline rows: row 1 Mute, row 2 Loop, each a checkbox that applies to all selected regions and reads back. Logic kept no undo step for a Loop change made with the L key |
| Track order, colour | ❓ | Track > Sort Tracks by (Track Name, Instrument Name, Creation Date…) and Track > Assign Track Color… exist; untested |
| Transport checkboxes | 🧪 2026-12-04 | on Logic 11.2.2 they're described only as "checkbox"; by order, checkbox 1 is Cycle and 4 is Play (value 0/1) |
| New project from a MIDI file | 🧪 2026-12-04 | `open -a "Logic Pro" <file>.mid` → "Untitled N - Tracks", no dialog when no project is open. See §5 for what comes in |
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
- 🧪 `entire contents` on the whole window is slow. Scope it to the Tracks split group. On the
  Undo History it hung past two minutes (2026-12-04).
- ⚠️ Never type text after a menu click until a text field is confirmed to have focus. On
  2026-12-04 a failed Rename Track sent ⌘A and "Vocal" to Logic as key commands: Select All,
  then V, O (Loop Browser), C (Cycle off), A (automation view) and L (Loop on all six regions),
  and Return stopped playback and went to bar 1. The Loop change had no undo step; it was put
  back through the region inspector. Check `AXFocusedUIElement` of the process first.
- ⚠️ Logic's inline editors (track names) don't show up as `AXFocusedUIElement`, so that check
  can't prove an editor is open. On 2026-12-04 four blind renames sent "2 Bass", "3 Rhythm Gtr"…
  as key commands: number keys switched screensets, Y, E, P and X opened the Library and editors,
  R asked for a record track, and Space started playback. Undo History showed no edits and the
  track headers were unchanged. Rule: screenshot before every typed entry. Also make sure Logic
  is still frontmost at the moment of typing; when Tim types in VS Code, keystrokes land there.
- 🧪 In a project made from a MIDI file, the Tracks group returned no `AXLayoutItem` track
  headers (2026-12-04). The Control Bar reads fine: its inner group has `Tempo`,
  `Time Signature`, `Key Signature` and `Playhead Position` (bar, beat, division, tick). Use a
  window screenshot to read tracks and markers.
- 🧪 Submenus that Logic fills in when opened (e.g. File > Project Alternatives) read as empty until they're opened.
- 🧪 Finder aliases to `.logicx` projects couldn't be resolved by script. Store real paths.

Key bindings read from the menus (stock U.S. set, 🧪 2026-12-04): ⌘U Set Locators by Selection
and Enable Cycle · U Set Rounded Locators by Selection and Enable Cycle · / Go To Position… ·
⌥/ Go To Marker Number… · space Play/Stop. Left and Right Locator, Next and Previous Marker have
no binding; click their menu items under Navigate > Go To.

Tim's idea (2026-12-04): put the sections on a MIDI track, one region per section, named. It
loops by the same path (select the region, press U; Auto Set Locators is already "By Region
Selection"), and a MIDI file carries it into Ableton, AbleSet or LUNA, where Logic markers
don't go. ❓ To build and test.

#### 6.2 MIDI in → Controller Assignments

🧪 MIDI ports present: **`Logic Pro Virtual In`** (Logic's own virtual input, no IAC needed),
`IAC Driver Bus 1`, `IAC Driver StreamDeck UAD`. 🧪 Logic's controller file
`~/Library/Preferences/com.apple.logic.pro.cs` (binary, 75 KB, updated 2026-10-12) has
~380 assignment records and names: VE-500, Launchkey Mini MK4 25, IAC Driver, StreamDeck
UAD, UM-ONE, MPK249, iPad, Network DAW Control Session, plus control surfaces **HUI**,
**TouchOSC**, **Logic Remote**. ❓ What each assignment does: read it in Logic's Controller
Assignments window (Expert view), since the file isn't parsed.

With Learn, any key command can be bound to a note or CC on `Logic Pro Virtual In` and
triggered without focus. It's one-way: there's no confirmation that it fired.

#### 6.3 Key commands

🧪 Active set: the stock **U.S.** set, untouched (`lastSelectedKeyCommandsPath`,
`lastSelectedKeyCommandsTouched = 0`). The 856 live bindings are in `com.apple.logic10.plist` →
`KeyCommands`, keyed by numeric command ID (`{Modifier, Key, CharCode}`). The plist has no
command names. To get names: Key Commands window > *Copy Key Commands to Clipboard*, or read
menu items' `AXMenuItemCmdChar` (§6.1).

Use key commands where there is one (Tim, 2026-12-05): **E** opens the editor (Piano Roll for
a MIDI region), **X** the Mixer. Double-clicking a region also opens its editor (Tim). For an
agent, E on a region selected with `AXSelected` is the surer route, because a System Events
`click at` in the Tracks area only deselected (§5). Keystrokes go to the focused pane and the frontmost window, so
check both first: Logic frontmost, its main window the only one open (close plugin windows),
and the right pane focused. Then read the result back as before. Menu clicks are the fallback
when there's no key command or the focus can't be confirmed.

🧪 Read from the menus' `AXMenuItemCmdChar` / `AXMenuItemCmdModifiers` (2026-12-05, U.S. set):

| Menu | Command | Key |
|---|---|---|
| View | Show/Hide Editor (Piano Roll, Score, … for the selected region) | E |
| View | Show/Hide Mixer | X |
| View | Show/Hide Inspector | I |
| View | Show/Hide Library | Y |
| View | Show/Hide Smart Controls | B |
| View | Show/Hide List Editors | D |
| View | Show/Hide Browsers | F |
| View | Show/Hide Loop Browser | O |
| View | Show/Hide Note Pads | ⌃⇧P |
| Window | Open Main Window / Mixer / Step Sequencer / Piano Roll / Score / Audio File Editor / Event List / Project Audio / MIDI Transform | ⌘1 … ⌘9, in that order |
| Window | All Plug-in Windows (show/hide) | V |
| Window | Event Float / Region Inspector Float | ⌥E / ⌥⇧R |
| Navigate | Create Marker / Rename Marker | ⌥' / ⇧' |
| Navigate | Set Rounded Locators by Selection and Enable Cycle | U |
| Track | Delete Track | ⌘⌫ |
| Track | New Software Instrument Track | ⌥⌘S |
| Track | Hide/Show Selected Tracks / Toggle Hide View | ⌃H / H |

The manual gives **D** as Delete Duplicated Events in the Piano Roll (UG line 14578). In the
Tracks area, D shows the List Editors, so D depends on the focused pane. ❓ Test it with the
Piano Roll focused.

🧪 Piano Roll edits without relying on its key focus (2026-12-05, Mama drums):
- The Piano Roll's own menus are `AXMenuButton`s "Edit", "Functions" and "View" in the
  editor's group (window `UI element 9` > group 2 > group 1 here; the Tracks area's are under
  element 8). Click the button, then its `menu 1` items.
- Edit > Delete MIDI Events > Duplicates removed 19 doubled kicks (718 → 699). The main undo
  read "Undo Delete Duplicated MIDI Events".
- Edit > Select > All shows the count in the editor's label ("699 Notes (…)"). Use Select >
  Deselect All before any arrow key, because ↑/↓ moves selected notes.
- The View menu kept saying "Show Editor" while the editor was open, so read the state from
  a screenshot, not the menu name. **E** closed it.
- **⌘⌫** deleted the focused empty track.
- Deep Accessibility walks are very slow with the Piano Roll open (one timed out at 240 s).
  Skip `AXLayoutItem`, `AXLayoutArea`, `AXRow` and `AXCell` children when searching.

🧪 Sections and markers in the Car project (2026-12-06):
- The sections file was imported (File > Import > MIDI File) at bar 11, the song's bar 1 on
  Tim's tempo map, with the LCD on Keep Tempo. The tempo map didn't change. This replaces the
  12-05 route of opening the file as a new project and moving its regions across, which
  ended with Delete Unused Tracks, a step that also removes a template's empty tracks.
- The Project Tempo pop-up has no Accessibility value; a screenshot read "Keep Tempo".
- With the Marker List window in front, the main Edit menu had no Select submenu. Closing the
  list fixed it. The list's own Edit menu button is found by description, not by name.
- With the Mixer open, the track list showed only a few tracks, so a header click on track 20
  missed. ↓ from a visible track reached it, scrolling the view. A header click gave the
  Tracks area focus even with the Mixer open, and Paste at Original Position then worked.
- Navigate > Other listed "Create Marker for Region Selection" with 8 regions selected. It made
  8 markers with the regions' names and lengths.

#### 6.4 Control surface protocols and OSC

🧪 Logic listens on **UDP 7000** (OSC, used by Logic Remote / TouchOSC) and TCP 49828, and
Bonjour advertises `_osc._udp`. MCU/HUI emulation over a virtual port would give **track
names, fader positions, transport state as feedback**. See [uad-midi-ai](../../docs/research/uad-midi-ai.md).

- 🔶 OSC is fragile. Logic accepts it only from Bonjour-advertised TouchOSC/Lemur surfaces,
  and OSC learn reportedly broke years ago ([cycling74 thread](https://cycling74.com/forums/controlling-logic-pro-x-through-osc)).
