# DAW vocabulary survey: LUNA 3.0 (Universal Audio)

Source: `data/manuals/plugins/LUNA-3.0-Manual.md` (LUNA 3.0 Manual v260914). All citations are `LUNA-3.0-Manual.md#L<line>`. Quotes are the manual's words; 🔶 marks my inference.

**Glossary:** none for DAW terms. The only "Glossary" in the manual is the *Glossary of Articulations* for the Spitfire instruments (#L12897). The closest thing to a concepts section is **"LUNA Concepts"** (#L247–#L560).

---

## 1. Views and windows

| Term (as written) | Cite | Meaning (manual's words) | What the UI represents |
|---|---|---|---|
| **Timeline** / **Timeline view** | #L1085, #L1033 | "Timeline view shows you a visual layout of your tracks. On the Timeline, you can record, edit, and arrange audio and MIDI clips." | Tracks as rows; "the tall vertical cursor … is called the _playhead_" (#L1097), so time runs horizontally 🔶 (the manual never says "left to right" or "horizontal lanes" in words). |
| **Edit workspace** (synonym in passing) | #L1027, #L4319, #L5371 | "the LUNA Mix and Edit workspaces"; "the bottom of the Edit workspace" (zoom buttons) | Means the Timeline 🔶 (used for the Timeline's zoom/track-height controls). It's not a named view, and **"edit view/edit window" doesn't appear**. |
| **Mixer** / **Mixer view** | #L1039, #L6831 | "Mixer view allows you to view the track channel strips for a session, to set up inputs for tracks to record, and to mix a session." "Mixer view presents an **analog console-like layout** of your audio, instrument, and bus tracks, and the main track." | Each track = one channel strip, in two sections: "the **Mixer rows** and the **Fader section**" (#L1039). Rows are horizontal bands across all strips (Preamp, Inserts, Sends, Cues, Output, Utility, Tape, Console rows…). Top-to-bottom signal flow isn't stated as a rule. The nearest statement is that bounce "processing follows the flow in the Mixer channel strip" (#L8285), and the bounce-point list runs instrument → tape → console → inserts 1–8 (#L8291–#L8299). 🔶 So the strip is read top to bottom. |
| **Mix workspace** | #L1027 | "LUNA Mix and Edit workspaces" | = Mixer view 🔶 |
| **LUNA Play** (view) | #L1033, #L915 | One of "three main views: LUNA Play, Timeline, and Mixer". LUNA Play "provides a simplified layout that keeps your focus on one track at a time". "Tracks appear in the center of the screen as circular tiles" (#L923). | Tracks as tiles, not lanes. |
| **Control Bar** | #L1007, #L1011 | "At the top of the screen is the Control Bar, which you use in both Timeline and Mixer views." | Transport, global controls, BPM, key, click, counter. |
| **Focus Channel** | #L1491–#L1497 | "allows you to use a channel's Mixer channel strip without leaving Timeline view." | A single mixer strip docked in the Timeline. |
| **Focus Browser(s)** | #L515, #L1675 | "many operations open in a Focus Browser at the left of the screen"; "With a Focus Browser, you typically make a choice" (#L523). Default tabs: **Tracks, Plug-Ins, Presets** (#L1705). | A sidebar that changes with context: input, insert, send, output, tape, etc. are each "the Input Focus Browser", "Send Routing Focus Browser", "Output Focus Browser" (#L2293, #L2487, #L2469). |
| **Tracks Browser**, **Plug-Ins Browser**, **Presets Browser** | #L1709, #L1769, #L1835 | Tracks browser: "change a track's color or name, select, rearrange, and show or hide tracks" (#L1711). | — |
| **MIDI Clip Editor** | #L5279–#L5281 | "a separate, independently resizable **piano roll** view docked at the bottom of the LUNA timeline." | Piano roll. |
| Track **views** on the Timeline: **Clips**, **Notes**, **Warps**, **Volume**, **Pan** | #L5315, #L6715, #L6723, #L9159, #L9605 | "The two main editing views on a MIDI (Instrument) track are Clips and Notes." Track view type, e.g. "from Clips to Volume". | Per-track display modes inside the Timeline lane. |
| (audio editor) | — | **None found.** Audio is edited in the Timeline lane (Clips/Warps views). There's no separate waveform/sample editor. | — |
| **Workflows** (toolbars): **Record**, **MIDI**, **Edit**, **Mix** workflow | #L541, #L1509–#L1667 | "Workflows provide common editing, arranging, and navigation commands on a toolbar that you can open under the main LUNA control bar." | Toolbars, not views. |
| **Monitor strip**, **Control Room strip**, **Talkback strip** | #L1241, #L10799, #L10831, #L10863 | The Monitor strip "shows the audio meters for the session, and allows you to configure control room settings, cues, ALT speakers…". | A strip at the right of the window. |
| **Mixer Navigation panel** | #L1369 | "navigate between sections of the mixer, expand or close mixer rows…" | — |
| **Universe View** | #L1661 | "Shows a visual overview of your session." | — |
| **Rulers** (Bars and Beats, All Tracks, Loop, Minutes and Seconds, Samples, Click, Tempo, Signature, Key Signature, Markers, Chords) | #L2771–#L3099 | "Rulers allow you to track timeline data and add markers, time signatures, chords, keys, click level changes, and tempo changes". | — |

**Console/tape analogies for the views.** The manual explicitly calls the mixer console-like: "Mixer view presents an analog console-like layout" (#L6831). It **never describes the Timeline or tracks as tape**. "Tape" in LUNA always means the tape-emulation Extensions (sound processing in a mixer slot), not the timeline metaphor. See (c) below for the Extension quotes.

## 2. The project container

| Term | Cite | Meaning |
|---|---|---|
| **session** (LUNA session) | #L475–#L477, #L2207 | "A LUNA session consists of tracks." "all audio is embedded in the LUNA session file", and changes are written "to a database file that is embedded within the LUNA session file." |
| **session file** / **session folder** | #L477, #L9957 | "A new session is created in a parent folder of the same name. When you export files, an Exported Files folder is created in this folder." |
| **Create page** / **Create Session panel** | #L755, #L9949 | Start screen for new/open sessions. |
| **session template** | #L9977–#L9985 | "Use templates to create starting points for new sessions". A template contains "Tracks Plug-ins Instruments LUNA Extensions Send and routing information Session Tempo Meter Markers Ruler configuration Timeline information" and optionally "Audio and MIDI data". |
| **Version**, **Bookmark**, **Automatic backups** (session level) | #L479–#L485, #L10055–#L10063 | No "traditional Save". A version "is like saving a new session, without actually creating a new session"; bookmarks "recall a state of the session, below a specific version" (e.g. "a test mix, a mix with the vocals up and down 3 dB"). |
| **Import Session Data** | #L3963–#L3965 | "copy audio and MIDI, plug-ins, instruments, and buses from one session file to another". |
| "project" | — | **Not used** for the container. |

## 3. Tracks

| Term | Cite | Meaning |
|---|---|---|
| **track** | #L2207 | "A track contains audio or MIDI information, and audio and MIDI control automation information." |
| track types: "LUNA has **four track types**" | #L2207–#L2217 | The list actually names five 🔶 (inconsistent): |
| **audio track** | #L2209 | "record audio, and arrange audio files" |
| **instrument track** | #L2211 | "record MIDI … play sound from a UAD Instrument or an instrument plug-in". Also called "MIDI (Instrument) track" (#L5315). |
| **Bus track** | #L2213, #L2387 | "sum (mix) audio sources … route audio for Aux-style plug-in processing". "Use a bus to submix, or for any purpose that requires the grouping or routing of audio streams." |
| **Folder track** | #L2215, #L9425–#L9447 | "special container tracks for other tracks". "Folder tracks allow you to instantly create a bus track with all tracks routed to the bus"; "Because a folder is a bus track, you can add summing Extensions". |
| **Main Output track** (also "Main track", "Main") | #L2217, #L2539, #L2551 | "The Main Output track is the **master fader or stereo output bus channel** for your LUNA session." It "is the only default track". "You cannot delete the Main Output track, and you cannot create a new Main Output track." |
| **multi-output track** | #L7939 | Tracks for plug-in multi-outs. |
| **aux track** | — | **None found** as a track type. "Aux" means Aux-style processing on a bus (#L2213), an output destination "an Aux" (#L7365), or the two Apollo **ARM Aux** buses (#L2535, #L10299). |
| **VCA** | — | **None found.** The only hits are compressor-circuit descriptions (#L13987, #L14273). |
| **Track groups** (Editing / Mixing / Inserts / Sends properties), **All Tracks group**, **Selection group** | #L9137–#L9213 | "Track groups provide a way to make edits, mix changes, and add and control inserts across multiple tracks". |
| Track ↔ channel | #L2225 | "When you create a new track, a **channel strip** is also created. The new track appears in the Tracks Browser, the Timeline, and the Mixer." So it's one object shown in all views. The Mixer shows "the track channel strips" (#L1039). Prose uses "track" and "channel" almost interchangeably ("Record enable, mute, and solo a channel", #L6855). |
| **Track Controls** (area) | #L2559–#L2609 | Controls shared by the Timeline and the Mixer/Focus channel. Some are view-specific (Timeline only: warp, Clips Follow Tempo, editing. Mixer/Focus only: plug-ins, instruments, Extensions, preamp). |
| **Deactivate** tracks | #L2653 | — |

## 4. Things on the timeline

| Concept | Term | Cite | Meaning |
|---|---|---|---|
| region/clip | **clip** (audio clip, MIDI clip) | #L4347 | "An audio clip is a self-contained section of audio that is either recorded, imported, pasted, or duplicated on an audio track." **"Region" isn't used** (only generic "silent or muted regions", #L8477). |
| take | **Take** | #L6001, #L2957 | "A Take is the same as a version, but the name is prepended with a T". Takes come from loop recording (#L1135). |
| playlists/lanes | **Track Versions** (V1, V2…) | #L5987, #L2957 | "Track Versions are similar to what other applications may refer to as versions, playlists, or lanes." |
| comping | **comp** / **compilation track** | #L5987 | "_comp_ or create a compilation track … The comping workflow in LUNA uses Track Versions." |
| marker | **Markers**, **Markers ruler** | #L6291, #L3089 | "mark locations such as verses, choruses, or any other sections". |
| arrangement/sections | — | — | **None found** as a feature (no arrangement track, sections or song parts). Sections are marked with markers. "Arrangement" appears only as a common noun (#L3053, #L4569). |
| chords | **Chords ruler** | #L3099 | "add and edit chord symbols". |
| key | **Key**, **Key Signature ruler** | #L1267, #L3053 | — |
| tempo | **BPM**, **Tempo ruler**, **tempo lane**, **Clips Follow Tempo mode** / **Unsynced mode** | #L1271, #L3027, #L6193, #L501–#L507, #L5783–#L5793 | Clips Follow Tempo: "conforms clips to the session tempo". |
| meter | **time signature**, **Signature ruler** ("meter changes") | #L6229, #L3037 | — |
| loop/cycle | **Loop Playback / Loop Record** mode, **Loop ruler** | #L3751–#L3761, #L2967 | "In loop playback/record mode, you play or record over a selection repeatedly." "Cycle" isn't used. |
| punch in/out | **punch-in recording** ("record in a selection") | #L3699, #L3899, #L315 | Manual punch: "enable and disable recording on tracks while the transport is running, so you can punch in manually" (#L311–#L313). **"Punch out" and an auto-punch range aren't named**; punch is done with a selection. |
| pre/post-roll | **Pre Roll / Post Roll** | #L1525–#L1531, #L2825 | — |
| count-in | **Count In** | #L1333–#L1337, #L3727 | "play 1, 2, or 4 bars of clicks before recording starts." |
| metronome | **Click** (metronome icon), **Click ruler**, **Click to Cue** | #L1283–#L1291, #L2989, #L1521 | "Click on the metronome icon to enable the click". |
| playhead | **playhead** | #L1097 | "the tall vertical cursor that indicates where LUNA is currently playing from and recording to". |
| selection | **selection**, **Link Edit/Play Selections** | #L2813 | — |
| automation lane | **automation lane**, **MIDI CC lane** | #L9531, #L5697 | — |
| lyrics | **lyrics lane** | #L3217 | — |

## 5. Channel strip and mixer

| Part | Term | Cite | Meaning |
|---|---|---|---|
| strip | **channel strip**, **channel**, "Mixer channel strip" | #L1039, #L2225, #L8285 | — |
| sections | **Mixer rows**, **Fader section** | #L1049–#L1061 | Rows: "assign audio and MIDI inputs, set trim and polarity, configure plug-ins, and assign sends, cues, buses, bus returns, and outputs." Fader section: "levels and panning, enable tracks for recording or input monitoring, solo and mute… automation… monitor the levels". |
| named rows | **Input row**, **Preamp row**, **Unison row**, **Inserts row**, **Sends row**, **Cues row**, **Output row**, **Utility row**, **Tape row**, **Console row**, **Extension row** | #L3347, #L7393, #L13225, #L7389, #L7253, #L7327, #L7361, #L1475, #L12331, #L2259, #L13117 | Utility row: trim, polarity, track delay, sidechain (#L7025, #L8571). |
| slot | **slot** ("send slot", "tape slot", "Summing slot", "tape deck slot") | #L7231, #L12183, #L9447, #L12207 | — |
| input | **Input** (track input), **Input Focus Browser** | #L2289–#L2293 | "The type of input you select determines the options that appear." |
| inserts | **Standard inserts**, **Unison insert**, **Record FX** inserts (DSP and native) | #L7387–#L7399 | Standard: "not recorded to disk". Record FX: recorded. "eight standard inserts" and "four available Record FX slots" (#L317). |
| extensions | **LUNA Extensions** (Tape, Master Tape, Summing, API Vision Console, ARP) | #L365, #L12035 | "Extensions provide processing that is built in to the fabric of LUNA." Shown in their own rows/slots, not as inserts. |
| fader | **volume fader**, **channel fader**, "main fader" | #L6883, #L7257 | — |
| pan | **Pan** knob, "Simple pan" | #L6931, #L1853 | — |
| mute / solo | **Mute**, **Solo** (Latch / X-Or solo mode) | #L6967–#L6969, #L1653–#L1657 | Mute: "temporarily removed from the mix"; solo: "temporarily played alone without the mix" (#L1171). |
| record arm | **Record enable** (also once "Record Arm", #L9175) | #L3611–#L3613 | — |
| input monitoring | **Input enable** | #L3625–#L3627 | "When an audio track is input-enabled, you can monitor the input to the track at all times". |
| meters | **volume meter**, **Clip overload (OL) indicator**, **Clip Hold**, **Peak Hold**, **Pre-/Post-Fader metering** | #L6891, #L1167, #L10741–#L10747, #L10735 | — |
| trim / polarity / delay | **Channel Trim**, **Polarity Invert**, **Track Delay** | #L1473, #L7025 | "trim the track after console summing, and before tape, plug-ins, or channel faders". |
| automation | **Automation**; modes **Off, Read, Touch, Latch, Trim (Read T), Touch Trim, Latch Trim** | #L9485–#L9503 | "writing changes to various controls in your session over time". |
| bypass | **Bypass** (Monitor strip: Extensions / Inserts / All Processing); plug-in **IN** (soft bypass) and **Power** | #L7211, #L7415–#L7417 | — |
| bus spill | **Bus Spill** | #L6973 | "see only the bus track and all the bus sources". |

## 6. Routing

| Concept | Term | Cite | Meaning |
|---|---|---|---|
| bus | **bus** / **Bus track** | #L2387 | "use bus tracks to route audio through the mix system. A bus track can carry more than one signal." |
| two kinds of busing | **Direct busing** (output busing), **Send busing** | #L2459–#L2463 | Direct: "the bus functions as the track's output". Send: "sends audio from the track to a bus, without changing the output of the track". |
| send | **Send** (send slot, send level, Pre-fader button **P**, Mute **M**), **Large sends** | #L7231, #L7247, #L7257 | Sends go to "a bus track, the main output, or any available physical output on your Apollo". The default is post-fader 🔶 (P must be clicked to go pre, #L7257). |
| return | **bus returns** (Mixer rows), hardware-insert **Input** "also known as a Return" | #L1051, #L8067 | No separate "return" track. The bus track is the return 🔶. |
| subgroup/submix | **submix** (verb/noun via bus); **Folder track** | #L2393, #L9435 | "to combine multiple signals that you want to submix or create 'stems'". "Subgroup" isn't used. |
| VCA | — | — | **None found.** Track groups (Mixing property) give relative fader linking (#L9173). |
| master/main | **Main Output track**, **Main** (output destination), "main mix" | #L2539, #L7365, #L7259 | "master fader or stereo output bus channel". |
| output assignment | **Output** / **Output row** / **Output Focus Browser**; "Multiple" | #L7357–#L7375 | "route a track's output to Main, an Aux, or a hardware or virtual output or output pair." |
| input assignment | **Input**, **cascading inputs** | #L2289, #L3831 | — |
| sidechain | **Sidechain source / destination**, **sidechain input** | #L8565–#L8571 | "the sidechain source is a track, but the sidechain destination is a plug-in or extension on a track". Source is "post-plug-in, post-extension, and pre-fader". |
| hardware insert | **Hardware Insert** plug-in (Output = "Send", Input = "Return") | #L8049–#L8067 | Outboard gear as a latency-compensated plug-in. |
| cue / monitor mix | **Cue**, **cue mix**, **cue mix bus**, **Cue Sends**, **Cue Outputs**, **Cue Bus Count** | #L7311, #L10569–#L10583, #L3923–#L3927 | "up to four custom stereo mixes that are separate from the **main monitor mix**". Cue sends are "pre-fader by default". |
| monitor section | **Monitor strip**, **Control Room strip** (Sources, Dim, **Alt** monitors, Alt Trims), **Talkback** | #L10799–#L10869, #L10591 | — |
| I/O | **I/O Matrix** panel | #L10723 | "configure custom I/O routings for Core Audio that are managed at the driver level". |
| Apollo integration | **Apollo mode** / **Core Audio mode** (labelled **VOLT mode** with a Volt) / **ASIO mode** | #L255–#L279 | Apollo mode: "all of your available hardware inputs and outputs are automatically configured… including Cues and routing matrix features". |
| | **Accelerated Realtime Monitoring (ARM)** | #L295–#L301, #L10221–#L10223 | "eliminates the need to use the UAD Console app to track and input monitor through UAD plug-ins". "If you are familiar with UAD Console software, ARM eliminates the need to use UAD Console altogether". |
| | **ARM Aux** (Aux 1 / Aux 2) | #L2533–#L2535, #L10299–#L10303 | Two bus tracks can use "the UAD Console DSP-accelerated auxes". "ARM Aux buses are not phase-aligned", so use them only for parallel effects. |
| | **Realtime UAD Processing**, **Unison** inserts | #L211, #L7393 | — |
| | **LUNA and UAD Console** | #L335–#L341 | "You never need to use UAD Console when you are using LUNA in Apollo mode." Console settings "are removed when LUNA starts, and restored after you quit LUNA". |
| | **Isolate** (Console Isolate feature) | #L343–#L347 | "Isolated channels are also not controlled by LUNA… the channel or channel pair is always live." |
| | **Console Tracking Mode** | #L353–#L361, #L3889–#L3897 | "use UAD Console or your device's hardware mixer for live channel inputs, and prevents LUNA from automatically muting and unmuting UAD Console channels". |
| | **Digital Mirror** | #L10509–#L10511 | Mirrors Monitor 1–2 to S/PDIF (x8) or AES/EBU (x16). "When Digital Mirror is ON, the Monitor Level knob controls both the digital output level and the analog monitor output level (these digital outputs are post-fader when mirrored)." |
| | **Input Delay Compensation (IDC)** | #L10517–#L10519 | — |
| | **Flex Routing** (configured in UAD Console) | #L341 | — |
| | Apollo bus structure | #L10539 | "the main monitor stereo mix bus and the two auxiliary stereo mix buses, Apollo features up to four stereo cue mix buses". |

## 7. Recording and output

| Concept | Term | Cite | Meaning |
|---|---|---|---|
| record | **Record** (transport), **Record enable** | #L1131, #L3611 | — |
| take | **Take** (loop record) | #L1135, #L6001 | "LUNA records multiple 'takes' of audio or MIDI data". |
| MIDI overdub | **MIDI Merge / MIDI Replace** | #L5019, #L1551 | — |
| export the mix | **Mixdown** (File > Export > Mixdown; Mixdown pane/browser), **Real-Time Mixdown** | #L7107–#L7163, #L1663 | "export any combination of raw tracks and bus outputs". "Export" is the menu; "mixdown" is the operation. |
| export clips | **Export Clip(s)** | #L7185–#L7193 | — |
| stems | **stems** (mixdown of tracks/buses; bus submix) and **Stem separation** (AI split into new tracks) | #L1663, #L2393, #L2673–#L2675 | Two different meanings. |
| bounce | **Bounce** ("Mix down in place") | #L8177–#L8183, #L8209 | "Convert tracks to audio files with all effects and extensions baked in"; "commit it permanently"; "archives the original tracks". **Bounce points** = partial bounce up the strip (#L8285). |
| freeze | **Freeze** ("temporary mix"), snowflake button | #L8201–#L8209, #L8353 | "Use Freeze for temporary CPU or UAD DSP plug-in relief". |
| render | — | — | Not a feature name. Only a verb ("Quickly renders tracks as audio", #L8203) and CPU meters "Render" / "Render IO" (#L1223). |
| consolidate | **Consolidate** (clips; bounce option) | #L4693, #L8271 | — |
| archive | **archived tracks** | #L8183, #L8339 | — |

## 8. Presets and saved settings

| Term | Cite | Meaning |
|---|---|---|
| **Track Preset** (Audio, Instrument, Bus, Multi-Track) | #L1837–#L1867 | "settings that you save in LUNA, which you can use to create new tracks, or apply settings to existing tracks." It holds mute/solo/level/pan, sends, inserts, instrument and MIDI FX plug-ins, tape, console, summing, format, phase, delay, sidechain, "Track input and output routing". This is LUNA's channel-strip preset 🔶. **"Channel strip preset" isn't a term.** |
| **Multi-track presets** | #L1869–#L1871 | Instrument + multi-output mixer configuration. |
| **Bus Presets** | #L2421 | Choose one when creating a bus. |
| **Preset Assign mode** | #L1911–#L1927 | Apply a track preset to existing tracks. |
| **Plug-in presets** (favourite, default plug-in preset) | #L7637–#L7641, #L7695 | Shared across Standard/Record FX/Unison for UAD; "UADx plug-ins have their own presets". |
| **Extension presets** (with Tags) | #L13097–#L13099 | — |
| **Hardware insert presets** | #L8113–#L8115 | — |
| **Session template** | #L9977 | (see §2) |
| **Bookmark** (save a mix state) | #L10061 | Session-level recall of mixes, not a preset. |

---

## (a) False friends with ordinary studio language

1. **ARM** means *Accelerated Realtime Monitoring* (#L295), **not record arm**. LUNA's record-arm is "Record enable"; the manual even writes "Record Arm" once (#L9175) next to ARM elsewhere. This one collides the most.
2. **Version** has two meanings. *Session Versions* are save points of the whole session (#L10059). *Track Versions* are playlists/lanes on one track (#L5987). The manual admits Track Versions are what others call "versions, playlists, or lanes".
3. **Take** is a Track Version auto-made by loop recording, prefixed "T" (#L6001). It's narrower than the everyday sense of "take".
4. **Bounce** means "Mix down in place": it replaces tracks inside the session and archives the originals (#L8177–#L8183). It doesn't mean exporting a file. Exporting a stereo file is **Mixdown**.
5. **Cue** is UA's word for a *monitor mix* (headphone mix). The manual uses "main monitor mix" for the Apollo monitor bus (#L7311, #L10541), which is separate from the **Main Output track** (#L2539).
6. **Main** has two meanings. The *Main Output track* is the DAW master (#L2539). The "main monitor mix"/Monitor outs are on Apollo (#L10801). The manual warns that UAD Console's output meters "may not match the level on LUNA's Main track" (#L10803).
7. **Console** has three meanings. *UAD Console* is the app. *API Vision Console* is an emulation Extension in a "Console row". *Console Tracking Mode* lets UAD Console handle inputs. Also "Console Summing" (#L391).
8. **Aux** isn't a track type. It means Aux-style processing on a bus (#L2213), the two Apollo **ARM Aux** DSP buses (#L10299), or an output destination "an Aux" (#L7365).
9. **Clip** can mean an audio/MIDI clip (#L4347) or clipping: "Clip overload (OL) indicator", "Clip Hold" (#L1167, #L10741).
10. **Trim** has four meanings: channel trim gain (#L7025), clip edge trimming (#L4585), automation **Trim** mode (#L9497) and **Warp Trim** (#L6711).
11. **Input enable** means input monitoring (#L3627). It's not an input on/off switch.
12. **Folder track** is a bus with all member tracks routed to it (#L9435), so it changes the signal path. It's more than a visual folder.
13. **Track Delay**, **Track group** vs **Selection group** vs **Bus**: grouping in LUNA means linked controls (#L9139), not a summing subgroup. The manual uses "submix" for the bus (#L2393).
14. **Workflow** means a toolbar (Record/MIDI/Edit/Mix workflow, #L541), not a process.
15. **Focus** means the single-strip Focus Channel / sidebar Focus Browser. It's not keyboard/window focus.
16. **Stems** can mean bus/track mixdown files (#L1663) or AI **stem separation** (#L2675).
17. **Isolate** means protecting a UAD Console channel from LUNA control (#L345). It's not soloing.
18. **Tape** always means an emulation Extension (saturation in a mixer slot), never the recording medium or timeline (#L12171).
19. **Session** means the whole document, including embedded audio and a database (#L477). Note there is no Save; saving is automatic.

## (b) Concepts with no LUNA term (none found)

- **VCA** fader/group: none found.
- **Aux track** as a track type: none (bus track covers it).
- **Region**: none (clip is used).
- **Arrangement track / sections / song parts**: none (markers only).
- **Punch out / auto-punch range**: not named (punch-in via a selection; manual punch while running).
- **Cycle**: not used (Loop).
- **Edit window / Edit view** as a named view: none (Timeline view; "Edit workspace" appears only in passing).
- **Separate audio/sample (waveform) editor**: none. Audio is edited in the Timeline track views.
- **Subgroup**: not used ("submix" via bus).
- **Channel strip preset**: not a term (Track Preset covers it).
- **Render** as a feature: none (Bounce/Freeze/Mixdown).
- **Return track** as a type: none ("bus returns" row; bus track serves).
- A stated direction for **signal flow in the strip** or **time in the timeline**: not stated outright. Inferred from the bounce-point order (#L8285–#L8317) and the vertical playhead (#L1097).
- **Glossary** for DAW terms: none.

## (c) Design explained by analogy with analog gear

- Mixer: "Mixer view presents an **analog console-like layout** of your audio, instrument, and bus tracks, and the main track." (#L6831)
- Main track: "The Main Output track is the **master fader or stereo output bus channel** for your LUNA session." (#L2539)
- Monitoring: ARM gives "**analog-style tracking and overdubbing workflows** using Apollo's onboard DSP acceleration" (#L199). The same phrase is at #L209.
- Extensions are built into the mixer, not inserted: "Extensions provide processing that is **built in to the fabric of LUNA**. LUNA extensions allow you to process with **analog-style tape and summing**" (#L12035). Console Summing extensions "impart the sound and feel of meticulously modeled consoles **into the fabric of the LUNA mixer**… change the behavior and appearance of the LUNA buses and Main track to display accurate **fader tapers**" (#L393).
- Neve Summing "emulates the entire summing circuit of an iconic Neve 80 series console — including its coveted 1272 bus amplifiers" (#L405). It "will transform a clean, sterile mix to sound as if it was mixed on a classic Neve desk" (#L13071).
- API Summing "emulates the 2520 op-amp and custom output transformers found in legendary API consoles" (#L417).
- API Vision: "The API Vision Console Emulation Bundle **turns LUNA into a full API console**. Track in real time through API preamp and channel modules… then mix with API's illustrious analog summing and bus compression" (#L423, #L13197). Heading: "Transform LUNA Recording System into API's flagship analog console" (#L13193). Section heading: "Unlock Analog Sounds and Workflows" (#L13061).
- Multitrack tape: "LUNA's Multitrack Tape sounds… give you the rich warmth, punch, and texture of magnetic tape on any audio or instrument track" (#L371). "LUNA integrates classic multitrack tape sound directly into your workflow. Tape processing can be enabled on any audio or instrument track" (#L12171). "LUNA allows you to run up to **four virtual tape machines per session**. Each machine acts as a global template for your tracks" (#L12179), and these are configured in "tape deck slots" (#L12207). This tape-machine analogy is about **sound per channel**, not the timeline.
- Master tape: the ATR-102 "provides the final 'analog polish'… turning your recordings into records" (#L12275). It can be inserted "pre fader or post fader" on buses/Main (#L12319).
- Hardware inserts use patch language without saying "patchbay": "Output… This is also known as a Send"; "Input… This is also known as a Return" (#L8065–#L8067). "Patchbay" appears **nowhere** (0 hits).
- Persistent inputs vs UAD Console: "a LUNA session includes persistent inputs… each track in the session will continue to retain the settings that were last used for it" (#L337). This contrasts LUNA with the Console app rather than with analog gear.
