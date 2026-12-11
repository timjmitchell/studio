# DAW vocabulary survey: Ableton Live 12

This survey records Ableton's own terms for views, the project container, tracks, timeline
objects, the mixer, routing, recording and presets. Every citation `M#Lnnn` points to a line in
`data/manuals/daw-video/Ableton-Live-12-Manual.md` (e.g. `M#L1293` =
`Ableton-Live-12-Manual.md#L1293`). Citations reused from the earlier draft
(`docs/ontology/vocab/drafts/ableton-live.toml`) were re-read and confirmed. Quotes are short
phrases from the manual; anything inferred rather than read is marked 🔶.

## 1. Views and windows

Live has two main views of the same Set, which share one set of tracks and one mixer. It has no
single "edit window": the editor lives in a lower pane (Clip View), and the mixer is a section
shown inside either main view.

| Term (as written) | Cite | Meaning (manual's words) | What the UI represents |
|---|---|---|---|
| **Arrangement View** / the *Arrangement* | M#L1293, M#L3217 | "a layout of clips along a musical and linear timeline"; "The complete layout of a song or project is referred to as the *Arrangement*" | Tracks "stacked vertically, with time moving from left to right" (M#L1325). Each row is a track; clips sit in a track's *main lane* (M#L3255). This is Tim's "edit view". |
| **Session View** / the *Session* | M#L1293, M#L3743 | "a real-time-oriented 'launching base' for clips"; for when "the order of pieces ... is generally not known in advance" (M#L3747) | A grid: "In the Session View, the tracks are laid out in columns" (M#L1325); "The horizontal rows are called *scenes*" (M#L3811). No time axis: "The layout of clips does not predetermine their order; the Session grid offers random access" (M#L3771). |
| **Session grid**, **clip slot** | M#L3771, M#L2601 | the cells of the Session View; empty ones show Clip Record buttons when armed (M#L7921) | One slot = one track × one scene. |
| **mixer** / **Live Mixer** / "mixer section" | M#L1511, M#L7547–7563 | "As the Session and Arrangement share the same set of tracks, they also share the mixer. The mixer can be shown in both views" | In Session View "the mixer section appears below the track's scenes" (M#L7563), so each Session column is also a channel strip. In Arrangement View it is opened as a separate bottom panel (M#L3269, M#L3721). |
| **Mixer View toggle** / "mixer view control" | M#L1473, M#L7569 | shows or hides the mixer, bottom right of the window | A show/hide toggle, not a separate window. |
| **Arrangement Track Controls** | M#L3257, M#L3721 | "Volume, panning, I/O, and additional mixer controls" in each Arrangement track header; "Values and settings are shared between the mixer and Arrangement track controls" (M#L3739) | A second, compact mixer on the right of each Arrangement lane. Some controls exist only in the mixer: "Performance Impact indicators, track delays and crossfader" (M#L3739). |
| **Clip View** | M#L4011 | "where you can set and adjust clip properties, as well as view and edit clip content" | Lower pane: clip panels on the left, an editor on the right (M#L4043). |
| **Sample Editor** / **MIDI Note Editor** | M#L4043 | the editors inside Clip View for audio and MIDI clips | 🔶 time runs left to right in both, as in the Arrangement. |
| **Device View** | M#L1429, M#L8467 | "shows the track's device chain"; "where you insert, view, and adjust the devices for a selected track" | Lower pane; devices left to right in signal order (M#L9147). Can be stacked with Clip View (M#L8473). |
| **Detail View** | — | **none found.** The term does not appear in the Live 12 manual (0 hits). The bottom area is described only as Clip View and Device View. | |
| **browser** | M#L1245 | "the place where you interact with your library of musical assets" | Left-side pane; toggled from the Control Bar. |
| **Control Bar** | M#L1203 | "transport and tempo controls ... and toggle between the Session and Arrangement View" | The top strip; nine sections (M#L1209). |
| **Overview**, **beat-time ruler**, **scrub area**, **time ruler** | M#L3227–3267 | the Arrangement's zoom strip, bars-beats-sixteenths ruler, click-to-play strip, and minutes-seconds-ms ruler | |
| **Second Window** | M#L4001, M#L1305 | Session and Arrangement can be shown in two windows; Tab swaps them | |
| **Scene View** | M#L3855 | (§7.2.2, scene settings) | not read in detail |

The manual says the Arrangement works like "all traditional sequencing programs, [where]
everything happens along a fixed song timeline", and calls this "a limiting paradigm"
(M#L3745). It does **not** compare the Arrangement to tape, and it does **not** describe the
mixer as modelled on a hardware console. The only console-like descriptions are about parts of
the mixer: the In/Out section is Live's "patchbay" and the crossfader is a DJ crossfader (see
(c)).

**How this differs from a single timeline-plus-mixer DAW.** 🔶 In Logic-style DAWs the edit
window is the only place clips live and the mixer is a separate window of channel strips. In
Live, two views hold "individual collections of clips" (M#L1311) on the same tracks. A track
plays either a Session clip or an Arrangement clip, "but never both. Session clips take
precedence" (M#L1333), and *Back to Arrangement* restores the timeline (M#L1335). The Session
View is clip grid and mixer in one screen, with tracks as columns. So in Session View a column is
at once a clip lane and a channel strip, which is close to a console layout, even though the
manual never says so.

## 2. The project container

| Term | Cite | Meaning | Holds |
|---|---|---|---|
| **Live Set** (`.als`) | M#L1281 | "The type of document that you create and work on in Live" | "everything it contains, including all clips, their positions and settings, and settings for devices and controls" (M#L1639). Both views and the mixer are in one Set. |
| **Live Project** / project folder | M#L1281, M#L2969 | "a folder containing Live-related files that belong together" | One or more Live Sets (e.g. versions) plus a `Samples/Recorded` folder (M#L2985), and by default new presets (M#L3025). Versions of a song go in the same Project (M#L3191). |
| **Current Project** | M#L1287 | the Project of the open Set, shown under Places in the browser | |
| **Default Set** / "default template" | M#L2911 | "Save Live Set As Default Set…": "the initialized, default state for new Live Sets" (I/O setup, preset devices, key and MIDI mappings) | |
| **template Sets** | M#L2927 | "Save Live Set As Template…": templates "for different types of projects" in the User Library Templates folder | |
| **Collect All and Save** | M#L1639 | copies each referenced sample into the project folder | |
| **Live Clip** (`.alc`) | M#L1657 | a clip saved with "the corresponding track's instruments and effects chain" | |

False friend: Live's "Project" is a folder of files, not a musical project (see (a)).

## 3. Tracks

| Term | Cite | Meaning |
|---|---|---|
| **track** | M#L1319 | "Tracks host clips and also manage the flow of signals, as well as the creation of new clips through recording, sound synthesis, effects processing and mixing." "The Session and Arrangement share the same set of tracks" (M#L1325). "A track can only play one clip at a time" (M#L1327). |
| **audio track** / **MIDI track** | M#L7629, M#L1437 | "for hosting and playing clips". An audio track holds only audio effects; a MIDI track holds MIDI effects, an instrument and audio effects. |
| **clip track** | M#L7707, M#L7717 | the manual's collective name for tracks that play clips, as opposed to return, group and Main tracks |
| **Group Track** | M#L7663 | "a special kind of summing container", which "cannot contain clips" but has "mixer controls and can host audio effects". It can also be "purely a 'folder' track" (M#L7669). |
| **return track** | M#L1525, M#L7701 | "Return tracks only contain effects, and not clips"; input comes "from the respective sends" (M#L7185) |
| **Main track** | M#L7701, M#L7721 | "the default destination for the signals from all other tracks"; "by definition, there is only one Main track". In Session View its column holds the Scene Launch buttons (M#L3811). |
| **track title bar** | M#L7637 | "A track is represented by its *track title bar*" |
| **main lane**, **take lanes**, **automation lane** | M#L3255, M#L8225, M#L9605 | sub-rows of an Arrangement track |
| **Chains** (Rack chains in the mixer) | M#L9497 | "Chains in the Session View mixer look similar to tracks, but they have no clip slots" |

**Track vs channel.** Live has **no separate channel-strip noun**. The mixer controls belong to
the track (M#L1525: "The mixer has controls for volume, pan position and *sends*", read
per track). "Channel" in Live means an interface input or output (Input/Output Channel chooser,
M#L7191), not a strip. "Channel" as strip appears once in passing, where a return track used
for submixing "will then act as a submixer channel" (M#L7459). So **the track is the channel.**
There is no "master": Live 12 says **Main** track (the Push hardware still labels a
"Master button" that "select[s] the Main track", M#L18299).

## 4. Things on the timeline

| Term | Cite | Meaning |
|---|---|---|
| **clip** | M#L1291 | "The basic musical building blocks of Live ... A clip is a piece of musical material" |
| **Session clip** / **Session View clip** | M#L1297, M#L3757 | "has its own play button that allows launching the clip at any time and in any order". No timeline position. |
| **Arrangement clip** | M#L1333 | a clip placed on the Arrangement timeline, in a track's *main lane* (M#L3255) |
| **audio clip** / **MIDI clip** | M#L1385, M#L1411 | an audio clip references a *sample*; a MIDI clip holds notes in the Set |
| **take**, **take lanes**, **Audition Mode** | M#L1575, M#L8225 | "Every take yields a new clip per track"; take lanes are "only audible when Audition Mode is enabled" |
| **Comping**, **comp** ("composite track") | M#L8221 | "pick the best moments of each recorded performance and combine them into a composite track (also known as a 'comp')" |
| **locators** (Set Locator, Previous/Next Locator) | M#L3239, M#L3343 | "launchable locators"; "useful for organizing a piece into launchable sections". There is no term "marker" for named points. |
| **insert marker** | M#L3297 | the flashing marker "on a track [that] determines where playback starts". This is a play-start cursor, not a named marker. |
| **scene** (Scene Launch button) | M#L1327, M#L3811 | "clips that should play together across tracks in rows, or what we call scenes"; useful for "organizing the live performance of a song with multiple parts" |
| **Scene Tempo**, **Scene Time Signature** | M#L3825 | per-scene tempo and meter that apply on launch |
| **tempo** (tempo field) | M#L4629 | "the playback tempo of your Live Set"; can be automated "along the song timeline" |
| **Song Tempo** automation | M#L9771 | tempo as an envelope on the Main track (draft citation, checked) |
| **time signature**, **time signature markers** | M#L3377 | "changed at any point in the Arrangement using time signature markers" |
| **Arrangement Position** fields | M#L3315 | the play position in bars-beats-sixteenths; keeps running during Session play ("song time", M#L3773) |
| **Arrangement Loop**, **loop brace**, Loop Start / Loop Length | M#L3417 | "To repeatedly play a section of the Arrangement" |
| **Punch-In** / **Punch-Out** switch | M#L7901–7903 | "The punch-in point is identical to the Arrangement Loop's start position" |
| **count-in** | M#L8039 | set from the metronome menu; displayed in blue as negative bars-beats-sixteenths (M#L8045) |
| **metronome** | M#L8001 | "the built-in metronome". Its volume is set by the mixer's **Preview Volume** knob (M#L8007), the same knob as Cue Volume (see §5). |
| **Clip Launch Quantization** / Global Quantization | M#L6993, M#L1589 | onset timing for launching clips, scenes and locators |
| **Warp Markers** | M#L4755 | lock points in a sample to the timeline (draft citation, checked) |

## 5. The mixer

The numbered mixer controls are listed at M#L7589–7603.

| Term | Cite | Meaning |
|---|---|---|
| **Meter** | M#L7589 | "shows both peak and RMS output levels for the track. While monitoring, however, it shows peak and RMS input levels" |
| **Volume control** | M#L7591 | "adjusts the track's output level". 🔶 The manual mostly avoids the word "fader", but "faders" occurs at M#L7375. |
| **Pan control** (Stereo Pan Mode / Split Stereo Pan Mode) | M#L7595 | positions the output in the stereo field, or each input side separately |
| **Track Activator** switch | M#L7597 | "To mute the track's output, turn off the Track Activator switch". **There is no "Mute" button.** |
| **Solo switch** | M#L7599 | "solos the track by muting all other tracks, but can also be used for cueing"; **Solo in Place** keeps returns audible (M#L7777); **Exclusive Solo** setting |
| **Arm Recording button** / Arm button | M#L7603, M#L1575 | "the track is record-enabled" |
| **Monitor** radio button: **In / Auto / Off** | M#L7199–7205 | "'Monitoring,' in the context of Live, means passing a track's input signal on to the track's output" (M#L7197). This is input monitoring. |
| **Send** control, **Pre/Post** toggle | M#L7717, M#L7719 | "how much of the track's output feeds the associated return track's input"; Pre/Post is set **per return track**, and taps "before or after the mixer stage (i.e., the pan, volume and track-active controls)" |
| **Crossfader**, **Crossfade Assign** A/B | M#L7729, M#L7763 | "works like a typical DJ-mixer crossfader", over any number of tracks |
| **Cue Out**, **Main Out**, **Solo/Cue Mode**, **Cue switch**, **Cue Volume** | M#L7791–7799 | DJ-style pre-listening (see §6 and (a)) |
| **Track Delay** | M#L7807 | delays or pre-delays a track's output in ms |
| **Performance Impact** indicators | M#L7837 | per-track CPU load |
| **Mixer Config Menu**, **Mixer Controls** submenu | M#L1517 | show or hide mixer sections |
| **device chain** | M#L1429, M#L9147 | "devices are connected serially in a device chain, passing their signals from one device to the next, left to right". The signal goes through the chain and "When the signal has passed through the device chain, it ends up in Live's mixer" (M#L1511). **This is Live's insert equivalent. There are no insert slots, and the word "insert" is used only as a verb** ("The vocoder is inserted as an audio effect", M#L7525). |
| **device**, **audio effect**, **MIDI effect**, **instrument**, **plug-in device** | M#L1437, M#L1445 | the kinds of device in a chain |
| **Rack** (Instrument / Audio Effect / MIDI Effect / Drum Rack), **chain**, **Macro Controls** | M#L9149, M#L9155 | parallel chains in one device; "can be thought of as a single device" |
| **automation**, **automated**, **breakpoint envelopes** | M#L1601 | "The changes to a control's value that happen across the Arrangement timeline or Session clip are called automation" |
| **Automation Mode**, **automation lane**, Device chooser / Automation Control chooser | M#L9601–9613 | an envelope's "vertical axis represents the control value and the horizontal axis represents time" (M#L9605) |
| **Automation Arm**, **Re-Enable Automation** | M#L1607, M#L1609 | arm recording of automation; restore overridden automation |
| **clip envelopes** | M#L1613 | per-clip envelopes that "automate or modulate device and mixer controls"; can be *unlinked* |
| **Lock Envelopes** | M#L3247 | ties envelopes "to the song position rather than to clips" |

The mixer order is device chain → mixer (pan, volume, activator) → output (M#L7375). Sends tap
Pre or Post that mixer stage.

## 6. Routing

| Term | Cite | Meaning |
|---|---|---|
| **routing** | M#L7169 | "In the context of Live, 'routing' is the setup of the tracks' signal sources and destinations (i.e., their inputs and outputs)" |
| **In/Out section** (track In/Out section) | M#L1557, M#L7169 | per-track source and destination choosers; "Live's 'patchbay'" |
| **Audio From / MIDI From**, **Audio To / MIDI To** | M#L7185, M#L7189 | "selects the track's input" and "selects the track's output" |
| **Input/Output Type chooser**, **Input/Output Channel chooser** | M#L7191 | the upper chooser picks the category (e.g. "Ext."), the lower one picks the channel |
| **Ext. In** / Ext. Out | M#L7217 | the audio interface's inputs and outputs |
| **Channel Configuration** dialogs | M#L7219 | set which interface inputs and outputs Live uses, mono or stereo; this "tells Live ... how the computer is connected to the other audio components in your studio" |
| **Internal Routings** (track-to-track) | M#L7357 | approach 1 (A outputs to B) for "many-to-one" (submixes); approach 2 (B takes input from A) for "one-to-many" |
| **Pre FX / Post FX / Post Mixer** tap points | M#L7377–7391 | where a track's signal is tapped when another track takes input from it; also per Rack chain (M#L7401) |
| **Sends**, **return tracks**, **Pre/Post** | M#L7717–7719 | as in §5. "Sends Only" output makes a return "act as a submixer channel" (M#L7459). |
| **Group Track** | M#L7669 | the contained tracks' Audio To "automatically assigned to their Group Track" |
| **submix** / "submix track" | M#L7449 | an ordinary audio track that others output to, or a Group Track, or a return |
| **Main track**, **Main output**, **Main Out chooser** | M#L7721, M#L7791 | the default destination and its interface output |
| **Cue Out** / cueing | M#L7781–7797 | "preview tracks as though you were cueing a record on a DJ mixer"; needs four interface outputs |
| **Resampling** | M#L7349 | "Live's Main output can be routed into an individual audio track and recorded" |
| **sidechain input(s)**, **Sidechain Parameters** | M#L7525, M#L8995 | fed by routing a track's Audio To to the device's sidechain input, or picked in the device's own sidechain chooser from "any of Live's internal routing points" (M#L9003) |
| **External Audio Effect** | M#L11409 | "use *external* (hardware) effects processors within a track's device chain"; has its own Audio To / Audio From |
| **External Instrument** | M#L14519 | "not an instrument itself, but rather a routing utility"; "sends MIDI out and returns audio" |
| **MIDI port** (Track / Sync / Remote) | M#L7237, M#L7243 | MIDI ports enabled per purpose in Settings |
| **Mono/Stereo Conversions** | M#L7225–7227 | "Signals in the track's device chain are always stereo"; a mono output sums L+R at −6 dB |
| **Track Delay**, **Device Delay Compensation** | M#L7807, M#L7817 | manual and automatic delay compensation |

## 7. Recording and output

| Term | Cite | Meaning |
|---|---|---|
| **Arrangement Record** button | M#L1575, M#L7895 | "every armed track records its input signal into the Arrangement" |
| **Session Record** button, **Clip Record** buttons | M#L1583, M#L7921 | record into Session slots "on the fly" |
| **MIDI Arrangement Overdub**, **overdubbing** | M#L7899, M#L1595 | "Note that overdubbing only applies to MIDI tracks" |
| **Record Quantization** | M#L8027 | quantize MIDI while recording |
| **automonitoring** | M#L7877 | armed tracks are monitored by default |
| **take lanes**, **comp** | M#L8237, M#L8221 | see §4 |
| **Capture MIDI** | M#L8093 | "retrieve the material you've just played" without having pressed Record |
| **Export Audio/Video**, **Rendered Track** chooser (Main / All Individual Tracks / Selected Tracks Only / single track), **Render Start / Render Length** | M#L2663, M#L2671–2693 | each option renders "the post-fader signal" at that point |
| **Include Return and Main Effects** | M#L2709 | "useful ... when providing stems to a mixing engineer". This is the only place the word "stems" means rendered parts. |
| **Real-Time Rendering** | M#L2771 | used when External Audio Effect or External Instrument is in the path |
| **Bounce Track in Place**, **Bounce to New Track**, **Bounce Group in Place** | M#L8145–8153, M#L8183 | "commit tracks, clips, or time selections into audio on new audio tracks" |
| **Freeze Track** | M#L20303 | creates "freeze files" per clip to save CPU. It still exists in §37.1.4. |
| **Flatten** | M#L8147 | **gone**: Bounce Track in Place "has superseded the Freeze and Flatten Track command (as well as the Flatten command for frozen tracks)". 🔶 The wording says Freeze was superseded too, but §37.1.4 still documents Freeze Track, so the two passages read inconsistently. |
| **Stem Separation**, "stems" | M#L8343 | splitting mixed audio into Vocals, Drums, Bass and Others (draft citation, checked) |
| **Export MIDI files** | M#L2809 | per MIDI clip |

## 8. Presets and saved settings

| Term | Cite | Meaning |
|---|---|---|
| **preset(s)**, **Live Device Presets** | M#L1551, M#L8663 | "Every Live device can store and retrieve particular sets of parameter values as presets"; stored "independently from Live Sets" in the User Library, or by default in the current Project (M#L3025) |
| **Default Presets** ("Save as Default Preset", **Defaults** folders) | M#L8783–8795 | load "in place of the generic device settings"; also preset devices on new tracks |
| **Racks** | M#L1553 | "allow saving combinations of devices and their settings as a single preset" |
| **Hot-Swapping Presets** | M#L8687 | (heading only) |
| **Device A/B Comparison** | M#L8603 | (heading only) two states per device |
| **VST Presets and Banks** | M#L9053 | (heading only) plug-in native presets |
| **Default Set**, **template Sets** | M#L2911, M#L2927 | see §2 |
| **default clip settings** (Save button in Clip Title Bar) | M#L1641 | stored with the sample |
| **User Library**, **Core Library**, **Packs** | M#L1245, M#L2405 | where presets and templates live |

## (a) False friends with ordinary studio language

1. **Cue** (M#L7781–7797). Confirmed: it means DJ-style **pre-listening**. A track's Solo switch
   becomes a Cue switch that sends the track to a separate Cue Out "as though you were cueing a
   record on a DJ mixer". It is not a blend and not a performer's monitor mix. (In UA Console,
   "Cue" *is* a monitor mix.)
2. **Monitor / monitoring** (M#L7197). Live's term means **input monitoring** ("passing a
   track's input signal on to the track's output"). It is not the main monitors (Tim's bare
   "monitor") and not a monitor mix. Live's own phrase for a performer mix is "a separate monitor
   mix for an individual musician", made from Pre sends into a return routed to another output
   (M#L7719). That matches the ordinary meaning, but it is not a named feature.
3. **Session / Session View** (M#L1293). A clip-launching grid, not a recording session; the
   session-level document is the **Live Set**.
4. **Arrangement** (M#L3217). The timeline view and its contents, not the musical arrangement.
5. **Live Project** (M#L2969). A folder, not a musical project or album.
6. **Track Activator** (M#L7597). This is the mute; "active" sounds like enable or arm.
7. **Main** (M#L7721). Live 12's name for the master bus and track; the Push hardware still says
   "Master" (M#L18299). An agent searching for "master" will miss it.
8. **Channel** (M#L7191). An interface input or output (Input/Output Channel chooser), not a
   mixer channel strip.
9. **Aux** (M#L7203). Live uses it for a track with Monitor set to **In** ("what is called an
   'Aux' on some systems: the track is not used for recording but for bringing in a signal"),
   not for an aux send or bus.
10. **Insert / insert marker** (M#L3297, M#L3623). "Insert" names the play-start cursor and
    Insert Time / Insert Silence / Insert Scene. It is never an insert slot.
11. **Preview Volume / Cue Volume** (M#L8007, M#L7799). The metronome and browser preview go to
    the cue path, so "Preview" is tied to Cue, not to a mix preview.
12. **Freeze** (M#L20303 vs M#L16851, M#L11057). Freeze Track (render for CPU) vs freezing a Max
    device (bundle its files) vs the Freeze buttons in reverb and delay devices (infinite
    sustain).
13. **Stems** (M#L8343 vs M#L2709). Mostly Stem Separation (AI de-mixing). Only the export
    option uses "stems" in the mixing-engineer sense.
14. **Scene** (M#L3811). A launch row of clips, not a section of the song, though the manual
    suggests using scenes for "a song with multiple parts".
15. **Tuning** (M#L6773). Microtonal tuning systems, not instrument or open-string tuning
    (draft finding).
16. **Locator** vs **marker** (M#L3239). Named song points are *locators*; "marker" means
    time signature markers, Warp Markers or the insert marker.

## (b) Concepts from the topics with no Live term

- **Detail View**: none found in the Live 12 manual (only Clip View and Device View).
- **Edit window / edit view**: none. The Arrangement View plays that role, but the manual does
  not call it an editor; editors are inside Clip View.
- **Mixer window** as a separate window: none. The mixer is a section toggled within each view.
- **Channel strip**: none (the track is the strip).
- **Insert / insert slot**: none (device chain instead).
- **Mute button**: none ("Track Activator").
- **Fader**: no control name ("Volume control"), though "faders" occurs in passing at M#L7375.
- **Bus** as a routable object: none. There is no aux bus; only "output bus" in passing (M#L7771)
  and "virtual MIDI bus" (M#L7249).
- **Master / master fader**: none in the software (Main).
- **Aux send / aux bus**: none (Send + return track).
- **Monitor mix / cue mix** as a feature: none. There is only the descriptive phrase "a separate
  monitor mix for an individual musician" (M#L7719).
- **VCA group**: none as a feature. The crossfader is compared to "an on-the-fly VCA group"
  (M#L7771), and multi-selected tracks move together (M#L7655).
- **Marker** (named): none; Live uses locators.
- **Punch range** separate from the loop: none ("The punch-in point is identical to the
  Arrangement Loop's start position").
- **Playlist / alternative track versions**: none. Take lanes can "store alternative versions of
  a clip arrangement" (M#L8221).
- **Flatten**: removed from Live 12 (M#L8147).

## (c) Places where the manual explains Live by analogy with analog or studio gear

- **Patchbay**: "The mixer's In/Out section is Live's 'patchbay.'" (M#L7169; also M#L1561)
- **Tape**: re-enabling automation returns "to the automation state as it is written 'on tape.'"
  (M#L9585). Clip envelope sample offset: "Imagine the audio is read out by a tape head"
  (M#L9871). Warping "can also be used to mimic the behavior of analog tape" (M#L4619).
  **The Arrangement itself is never likened to tape**; it is likened to "all traditional
  sequencing programs" (M#L3745).
- **Console / VCA**: "In studio parlance, you can think of the crossfader as an on-the-fly VCA
  group." (M#L7771)
- **Aux**: Monitor In "effectively turns the track into what is called an 'Aux' on some
  systems" (M#L7203).
- **External console**: Monitor Off is for when "using an external mixing console for
  monitoring" or interface "direct monitoring" (M#L7205).
- **DJ mixer**: crossfader "works like a typical DJ mixer crossfader" (M#L1527, M#L7729); cueing
  "as though you were cueing a record on a DJ mixer" (M#L7781).
- **Traditional mixing**: the extended meters "are tailored for use in traditional mixing
  settings" (M#L7615).
- **Monitor mix**: Pre sends "can be used to set up a separate monitor mix for an individual
  musician in a band" (M#L7719).
- **Device-level gear analogies** (not about Live's architecture): Channel EQ is "Inspired by EQs
  found on classic mixing desks" (M#L10709); Saturator can "simulate the analog nonlinearities
  of a mixer channel strip" (M#L10731); Glue Compressor is "based on the classic bus compressor
  from a famous 80's mixing console" (M#L11505); MIDI Timecode is "the standard means of
  synchronizing tape machines and computers" (M#L20173).
- **None found**: no statement that the mixer as a whole is modelled on a hardware console.
