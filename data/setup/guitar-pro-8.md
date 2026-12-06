---
unit: guitar-pro-8
apps: ["Guitar Pro 8", "GuitarPro"]
tags: [guitar-pro, gp, gp8, gpx, tab, notation, transcription]
---

# Guitar Pro 8 setup

This is Tim's setup of Guitar Pro 8, the tab and notation app. Tim uses it to open the tabs and
transcriptions of the songs he learns. Agents read its files to work out keys, chords and parts,
and can open a file in the app and play from a section.

- **Unit:** `guitar-pro-8` ([inventory](../inventory/software.toml)), Guitar Pro 8.1.5 (build 31) on the Mac Studio. Guitar Pro 7 is also installed
- **Product:** Arobas Music Guitar Pro 8. Manual: [Guitar Pro 8 User Guide](../manuals/daw-video/Guitar-Pro-8-user-guide.md)
- **Control:** UI scripting of its menus (§3); it has no AppleScript dictionary. Summary of every control path: [agents/control.md](../../agents/control.md)
- **Agents:** [scripts/gp_read.py](../../scripts/gp_read.py) reads `.gp`, `.gpx` and `.gp3`–`.gp5` files; [agents/theory/](../../agents/theory/README.md) (`key`, `part`, `sources`) works out keys, chords and parts from them
- **Related:** [Scaler 2 setup](scaler-2.md) (chords from a GP file into Scaler)

Claims are marked by how much to trust them: ✅ documented (manual) · 👁 observed · 🔶 inferred ·
🧪 tested (with date) · ❓ to test.

## 1. Files

Each song's Guitar Pro file sits in its song folder (`music/<project>/<song>/*.gp`), next to the
song doc. These are mostly tabs from Ultimate Guitar or mySongBook, so they're someone else's
transcription. Check them against the chart and by ear (see
[key analysis, Sources](../../docs/theory/key-analysis.md#sources)).

| Format | Version | Readable by script |
|---|---|---|
| `.gp` | Guitar Pro 7 and 8 (a zip holding `Content/score.gpif`, XML) | 🧪 `gp_read.py` |
| `.gpx` | Guitar Pro 6 (a compressed container holding `score.gpif`) | 🧪 `gp_read.py` |
| `.gp3`–`.gp5` | Guitar Pro 3–5 (binary) | 🧪 `gp_read.py`, through the PyGuitarPro library (2026-12-04, I'm Not Your Steppin' Stone). It also prints the file's chord names |

Opening a file in GP8 doesn't change it. Once Tim edits a file and saves it, GP8 writes it in its
own format, even if it came from Guitar Pro 7 (👁 2026-12-04: Some Might Say, after Tim added
lyrics). The zip gains stylesheets and a `meta.json`, and `score.gpif` gets much smaller, but the
music is the same: `gp_read.py` gave identical output for both versions. The git history keeps
the original. An agent never saves from GP8 (§3).

The things in a file that matter most to an agent:

- **Track names** say what each part is, and the scripts use them. A track named "bass" or tuned
  below C2 counts as bass. One named piano, keys or organ counts as keys. One named lead, solo or
  vocals counts as a melody line. Tabbers name tracks freely (Def Leppard's bass track is "Sav"),
  so check the tuning.
- **Sections** (markers such as Intro, Verse, Chorus) let the scripts compare a file with the
  chart section by section. Some files have none (Bringin' On the Heartbreak).
- **The key signature** is weak evidence. Tabbers often leave it at the default.
- **Chord names** are rare in these files. When present, they rank with a chart (source 1).
- **A MIDI file can be an export of the GP file.** The Steppin' Stone MIDI has the same French
  track names, markers, pickup bar and tempo as its GP5, so it's the same transcription, not a
  second opinion 🧪 2026-12-04. Compare track names and markers before counting two sources.

## 2. Playing a file from an agent

An agent can open a file and play it from any section 🧪 2026-12-04 (Some Might Say, bridge). It
works through the menus, so it doesn't matter which pane has focus. Opening and playing doesn't
change the file; never save from a script.

## 3. Control from an agent

🧪 2026-12-04, Guitar Pro 8.1.5 (`com.arobas-music.guitarpro8`). It has no AppleScript dictionary
(no `.sdef`, no `NSAppleScriptEnabled`). The process is named **`GuitarPro`** in System Events, not
"Guitar Pro 8". Its menus are readable and clickable through Accessibility.

The window's top-level elements are readable in one bulk call (`role` and `description of every
UI element of window 1`, 🧪 2026-12-04). There are 355 of them: the toolbar, the transport, a mixer
row per track and the editing palette. Fetching them one by one, or with `entire contents`, times
out. Element numbers depend on the track count, so find an element by its description.

| Capability | Status | Method |
|---|---|---|
| Open a file | 🧪 | `open -a "Guitar Pro 8" "<file>.gp"`; the window title is the file name |
| List tracks | 🧪 | names of the items in the **Track** menu (`1 Drums`, `2 Bass`…), or the mixer rows' static texts |
| List sections | 🧪 | names of the items in the **Section** menu (`[A] Intro` … `[J] Coda`). A `.gp5` file's items have no letters and can repeat (`Chorus` three times in Steppin' Stone, 2026-12-04); click a repeated one by its index, not its name |
| Go to a section | 🧪 | click its item in the **Section** menu (jumped to `[E] Bridge`, bar 57) |
| Play and stop | 🧪 | click **Sound > Play**, or the toolbar checkbox "Play (Space)". Its `value` says whether it's playing (1) or stopped (0). The Sound menu label doesn't refresh |
| Solo or mute a track | 🧪 | each track's mixer row has checkboxes **Mute** and **Solo** after its name; `value` reads back. Bass solo 0 → 1, then **Reset solo** → 0 |
| Track volume and pan | 🔶 | the row's slider (description = level, e.g. `-2.5dB`) and pan group |
| Bar by bar | 🔶 | toolbar buttons "Go to previous / next / first / last bar" (⌘← ⌘→ ⌘↖ ⌘↘) |
| Go to a bar number | ✗ | the bar-position button and **Edit > Go to…** open a dialog that Accessibility doesn't expose. Use a section jump plus "Go to next bar" |
| Loop, count-in, metronome | 🔶 | toolbar checkboxes "Enable loop (F9)", "Activate/Deactivate count-in", "…metronome". Looping plays the selection (✅ manual) |
| Playback speed | 🔶 | toolbar checkbox "Relative speed (⌘F9)"; `+` / `−` while playing change it in 5% steps (✅ manual) |
| Transpose playback | 🔶 | toolbar "Enable/Disable relative tonality" and "Increase / Decrease relative tonality by one semitone". This could match the record's pitch (Some Might Say sounds about E♭) |
| Edit notes, effects, lyrics | 🔶 possible, not tried | the editing palette (every note value, effect and articulation is a checkbox) and the Note, Effects and Bar menus. It edits blind until the screen is visible, and any edit changes the score. Don't, unless Tim asks for a specific edit |
| See the score | 🧪 2026-12-04 | `screencapture -x -o -R <x,y,w,h>` of the window's frame (System Events `position` and `size` of window 1). Needs Screen Recording for Visual Studio Code, which the agent runs in, and a VS Code restart. The toolbar display reads back the current track, bar (`61/150`), time and tempo, and the page shows the cursor. Read notes from the file (`gp_read.py`), not from pixels; use the screen to confirm where GP8 is and what it shows |

The process for playing a section:

```applescript
tell application "System Events" to tell process "GuitarPro"
    set frontmost to true
    click menu item "[E] Bridge" of menu 1 of menu bar item "Section" of menu bar 1
    click menu item "Play" of menu 1 of menu bar item "Sound" of menu bar 1
end tell
```

Things to watch:
- 🧪 `entire contents` on a GP window or dialog hangs. Work through the menus.
- Playing sends audio to the studio monitors. Say what will play before pressing Play.
- Never save from a script: Save would overwrite the transcription.
