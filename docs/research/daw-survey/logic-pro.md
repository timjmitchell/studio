# DAW vocabulary survey: Logic Pro (Apple)

Source: `data/manuals/daw-video/logic-pro-mac-user-guide.md` (cited below as `L` + line, i.e. `logic-pro-mac-user-guide.md#L<n>`). The glossary runs from L46597. Read 2026-12-10, read-only. Everything here was read in the manual unless it is marked 🔶 (my inference).

## 1. Views and windows

| Term (as written) | Cite | Meaning (the manual's words) | What the UI represents |
|---|---|---|---|
| **main window** ("Logic Pro for Mac main window") | L47017, L1049 | "The primary working window of the app. The Tracks area and the Live Loops grid appear in the central area… In earlier versions… called the _Arrange window_." | It's a container of areas: Tracks area, control bar, toolbar, inspector, Smart Controls, Mixer, Editors, List Editors, Note Pad, Loop Browser, Browsers (L1057–L1083). |
| **Tracks area** (the edit view, in Tim's terms) | L47437, L10257 | "One of the primary working spaces… used to record, edit, and arrange the audio, MIDI, Session Player, and pattern regions… also used for recording and playback of automation. In earlier versions… called the _Arrange area_." | "shows a visual representation of time moving from left to right. You build your project by arranging regions in rows, called _tracks_" (L10257). A **track** is "A horizontal row in the Tracks area" (L47429). The ruler runs across the top (L10275), and the **playhead** is a vertical line (L47165). |
| **Mixer** | L47085, L19607 | "The area… that displays the audio, instrument and MIDI channel strips, and master channel strip… allow you to control all aspects of track output and processing, including level, panning, plug-in processing, routing". It "opens below the Tracks area or as a separate window" (L19607). | Columns are channel strips. The modes are **Single / Tracks / All** (L19649–L19653). The manual never states the top-to-bottom direction of signal flow. 🔶 That direction is implied by "move any inserted plug-ins down one slot" (L19837) and the list order in L19803–L19901. |
| **Live Loops grid** | L47009 | "a grid of cells that can be played back independently… The grid rows correspond to tracks in the project, and the columns correspond to scenes." | Rows are tracks and columns are **scenes**. It is a second, nonlinear arrange view beside the Tracks area. |
| **editor** (generic) | L46851 | "an area or window for editing MIDI or audio data… Piano Roll, Step, Event List, and Score Editors for MIDI event data, the Audio Track and Audio File Editors for audio data, and the Session Player Editor". | |
| **Piano Roll Editor** | L47155, L13768 | "displays note events in MIDI regions as horizontal beams". | "Horizontal lines show the time position and note length, and the vertical position indicates pitch" (L13768). |
| **Audio Track Editor** | L46671 | "a close-up view of part of an audio track, displaying the audio waveform of the regions on the track". | This view is non-destructive and region-based. |
| **Audio File Editor** | L46657 | "allows audio files to be destructively edited… formerly called the _Sample Editor_". | It is a file-level view, unlike the Audio Track Editor. |
| **Score Editor** | L47263, L29050 | "displays MIDI regions as standard musical notation". | "each track appears as a separate _staff_" (L29050). |
| **Step Editor** | L47357, L17460, L46979 | "a graphical editor… MIDI note and controller data… formerly called the _Hyper Editor_". | Events appear as "vertical beams—or steps—along a timeline" (L17460). Each event type gets its own horizontal **lane**, "similar to tracks in the Tracks area" (L46979). |
| **Step Sequencer** | L25017 | "inspired by classic hardware step sequencers"; it edits **patterns** in a **step grid**. | This is a separate thing from the Step Editor. |
| **Event List** / **List Editors** | L16712, L1077 | "shows MIDI events or regions as an alphanumerical list". | |
| **Browsers** (Project Audio Browser, All Files Browser) | L46739, L47187 | Browsers is "An area that appears to the right of the Tracks area… In earlier versions… called the _Media area_". The Project Audio Browser was "formerly the _Audio bin_". | |
| **Loop Browser** | L1081 | "access to the included Apple Loops library". | |
| **Library** | L46995 | "The workspace shown to the left of the Tracks area where you access patches and settings files for plug-in presets and channel strips". | The Library is a sound browser, not a media browser. |
| **inspector** | L46957 | "An area on the left side of the main window that contains the inspectors and channel strips for the selected track". | It shows the selected track's channel strip(s). |
| **Smart Controls** | L47319, L1071 | "a set of onscreen controls" that control "both channel strip and plug-in parameters". | |
| **screenset** | L47273 | "A layout of various windows, including all display parameters… much as you might swap between different computer monitors". | |
| **Environment** (legacy) | L46865, L44179 | "graphically reflects the relationships between hardware devices outside your computer and virtual devices within your computer". It "provides a virtual view of your MIDI studio" and is "a legacy feature" (L44181). | It is a patch-cable object graph (L44695, "Cabling objects"). |

The manual describes the mixer and the Tracks area in hardware terms in a few places:

- It calls a **channel strip** "A virtual representation of a channel strip on a mixing console" (L46761). That is the only place where the mixer as a whole is tied to a console.
- It never says the Tracks area is modelled on tape. 🔶 The tape analogy does appear for **track features**: Record Enable buttons are "Similar to corresponding buttons on a hardware multitrack recorder" (L5471), and varispeed is "similar to the original varispeed feature of tape machines" (L47461).

## 2. The project container

- **project**: "A Logic Pro for Mac file. It contains all MIDI regions and references to the audio files to be played back" (L47185). L3131 calls it a "document that contains all of your recordings, the location of media files you add, and all the changes you make".
- **project folder**: "A folder that contains a Logic Pro for Mac project as well as all media files used by the project" (L47189). A project can be saved "as either a single file (package) or as a project folder" (L3137).
- **assets**: these are "audio and video files, samples for the Sampler or Ultrabeat, and Space Designer reverb impulse response files" (L3133). They are saved in the project or referenced from elsewhere (existing TOML cites L4229).
- **project properties** and **project settings**: properties include "tempo, key and time signature" (L3135). Project settings are "specific to the current project" and differ from the app-wide "Logic Pro settings" (L47191).
- **alternative** (**project alternatives**): "A different version of a project, with a unique name and different settings… saved as part of the project, and share the same assets" (L46631).
- **template**: chosen in the **Project Chooser** (L3141). You use **Save As Template**, and your own appear under **My Templates** (L3309, L3351–L3353). Templates hold "frequently used instruments or Mixer configurations" (L3309).
- **backup** is a glossary entry (L46697).
- "**session**" is not the container name. It appears only as an everyday word ("any sound source you plan to use in your session", L7149) and in **Session Players**, a feature name (L47289).

## 3. Tracks

- **track**: "A horizontal row in the Tracks area that contains either audio, MIDI, Session Player, or pattern regions that can be played back over time. **Each track has a specified channel strip that data is routed to.**" (L47429).
- The manual states the track-to-channel-strip relation directly: "**Each track is assigned to a channel strip in the Mixer.**" (L4487). "When you create a new track, a corresponding new channel strip is also created and assigned to the track" (L4529).
- The relation is **not one-to-one**. Several tracks can share one channel strip: "only one channel strip is used for all tracks" (L4845, L4853). "all tracks in the project that use the same channel strip are also silenced" (L5325). There is a heading "Globally reassign multiple tracks that share the same channel strip" (L4881). Going the other way, some channel strips have no track: "Aux and output channel strips are examples of channel strips that don't have a corresponding track" (L19657), though you can create tracks for them (L21475). Folder tracks "are not assigned to a channel strip" (L4501).
- **Track types** (L4493–L4501, L1837–L1847):
  - _Audio tracks_.
  - _Software instrument tracks_. Their **default region type** is MIDI, pattern or Session Player (L4489).
  - _External MIDI tracks_.
  - _Folder tracks_.
  - _Track stacks_.
  - Tracks "that do not contain regions": **auxiliary (aux) and output tracks**, the **master track**, and **global tracks** (L1847).
  - **VCA tracks** are added "from the Mixer > Options menu" (L19677).
  - **Drummer tracks** are a legacy type: since 10.8 "Drummer tracks are converted to software instrument tracks with Drummer as the default region type" (L525). Some pages still say "Drummer tracks" (L6537, L6793).
- **track stack** has two types, **folder stack** and **summing stack**. Each has a **main track** and **subtracks** (L6093, L47435). L6091 says "master track" for the same thing, an internal inconsistency.
  - **folder stack**: it controls tracks "as one unit, without changing the audio routing". Its main track's channel strip is the **stack master**, "which functions as a VCA master fader" (L6099).
  - **summing stack**: subtracks are "routed to a bus. The destination aux of the bus is assigned to the main track, which functions as an audio subgroup" (L6115).
- **folder** is a region container: "a project within a project" (L46919). It is different from a folder stack.
- **track header** shows the track name and icon, Mute, Solo and Record Enable, plus Input Monitoring on audio tracks (L5261, L4503).
- **Track inspector**: track "playback parameters… These parameters do not alter the regions" (L47431).
- **track alternatives**: "Each alternative can contain different regions or arrangements, while sharing the same channel strip and plugins… like 'playlists' for individual tracks" (L5527).
- **global tracks** are covered in §4.

## 4. Things on the timeline

- **region** is the container on the timeline (Logic has no "clip"). It is "A rectangular segment in the Tracks area that represents the recordings and added media files… acts as a container for audio or MIDI data". There are five types: **audio, MIDI, Session Player, pattern, folder** regions (L47221). Regions are "the building blocks of a project" (L10613). An **audio region** is "aliases (or pointers) to portions of audio files" (L46667).
- **event** is "An individual MIDI command, such as a note on command" (L46877).
- **take**: "A term used to describe a recording… several takes, one after the other, without leaving record mode" (L47399). A **take folder** is "A container for multiple take recordings" (L47397). **Take recording** is "record multiple performances over the same section of a track" (L7133).
- **comping** / **comp**: "multiple recording takes are combined into a single composite take" (L46777). Comps are made in **Quick Swipe Comping** mode (L8399). The text also says "master composite take" (L7135).
- **marker**: "An indicator that is tied to a specific time position" (L47031). A **Marker track** (L47041) and a **Marker List** (L47037) hold them.
- **arrangement marker** / **Arrangement track**: arrangement markers "create different sections, such as an intro, verse, and chorus, and then move the sections" (L27010). They are contiguous: "Each additional arrangement marker you add starts at the end of the previous one, with no space between them" (L27012). **Section** is a plain word here, not a term.
- **global tracks**: "view, create, and edit markers, tempo events, and key changes" (L46929). The list is **Arrangement, Movie, Tempo, Chord, Marker, Signature, Beat Mapping** (L26442–L26454). They appear "below the ruler" in the Tracks area and the time-based editors (L26438).
- **Chord track** holds chords and **chord groups** that "Session Player regions can follow" (L26448, L12101). **region chords** live inside Session Player regions (L12107).
- **Tempo track** (L47405), **Signature track** for "time and key signatures" (L47315).
- **cycle area** / **Cycle mode** / **locators**: the cycle area is used "to repeatedly play a particular part of a project", shown as "a yellow strip in the upper part of the ruler" (L46805). The "left and right locators are the start and end points" (L3787). A **skip cycle** skips a passage (L3789).
- **loop** is a false friend. It is a *file*: "An audio or MIDI file that contains recurring rhythmic musical elements" (L47019), not the cycle. The **Loop function** is a separate glossary entry (L47023).
- **punch in, punch out** (L47195), the **Autopunch function** (L46689), and **Quick Punch-In mode** (L7329). Punch locators are shown in the ruler (L47245).
- **count-in**: "Several metronome beats sounded prior to the start of a recording" (L46799).
- **metronome** plays "a steady beat (like a 'click track')" (L8159). It uses the instrument **Klopfgeist** (L8161).
- **ruler** (L47245) and **playhead** (L47165).

## 5. The channel strip and Mixer

- **channel strip**: "A virtual representation of a channel strip on a mixing console… Mute button, Solo button, Volume fader, Pan/Balance knob, Input slot, Output slot, Send slots, Effect slots, and Channel Mode button… used to process audio or MIDI information that is routed from tracks" (L46761).
- **Controls ("components")**, in manual order (L19803–L19901):
  - Audio Device controls: input type, phantom power, filter, phase, input gain, **Direct hardware monitoring**.
  - Setting button.
  - Gain Reduction meter and EQ display.
  - **MIDI Effect slot**.
  - **Input/Instrument slot**.
  - **Audio Effect slot**.
  - Channel Mode button.
  - **Send slot** and **Send Level knob**.
  - **Output slot**.
  - **Group slot**.
  - **Automation Mode button**.
  - Track icon.
  - **Pan/Balance knob**.
  - **VCA slot**.
  - **Peak level display**.
  - **Volume fader**.
  - **Level meter**.
  - **Record Enable button** and **Input Monitoring button**.
  - **Bounce button** (output strips only).
  - **Mute**, **Solo** and **Dim** (output strips).
  - Track Name field.
- **Insert** vs **Effect slot**: the glossary says "In earlier versions… an Effect slot was called an _Insert slot_" (L46857). The body still uses "Insert slot" (e.g. L19835, L21423). The concept is called an **insert effect** (L21131).
- **Instrument slot** holds the software instrument (L47337, L19853).
- **Channel strip types** (L19687–L19705):
  - Audio.
  - Instrument (glossary: **software instrument channel strip**).
  - Aux.
  - Output.
  - VCA.
  - Master.
  - MIDI.
  - Bus and input channel strips are legacy "for compatibility" (L19705, L46743, L46953).
  - There is also a hidden **preview channel strip** (L46587).
- **fader**: written as **Volume fader** (L19879). **pan**: **Pan/Balance knob**, which is "balance" on stereo strips (L19871).
- **mute** (L47115) and **solo** (L47339). Solo can apply to "tracks, regions, or events".
- **record-enable** (L47217). Audio tracks "must be manually record-enabled". MIDI tracks are "automatically record-enabled when selected".
- **input monitoring**: "hear incoming audio when audio tracks are playing, record-enabled, or recording" (L46955). Compare **direct hardware monitoring** (L19827).
- **level meter** (L46991) and **peak level display** (L47151, L19875).
- **automation**: "record, edit, and play back the movements of all knobs, controls, and buttons" (L46679). The modes are Touch, Latch and Write (L22657).
- **Groups** (Mixer groups) give "a single control, while still maintaining the relative parameter values" (L21503). They are "used to control channel strip group properties, and not the signal flow" (L21317).

## 6. Routing

- **routing**: "the way audio is sent through channels… also used to describe specific input and output assignments" (L47243).
- **bus** is a *routing type*, not a strip: "A type of signal routing that sends audio to aux channel strips for processing or submixing tasks" (L46741). Bus channel strips are legacy (L46743).
- **aux channel strip**: "can be used as a send/return (bus) and subgroup control" (L46695). Its uses are "create subgroups, to submix, to route a signal to multiple destinations, and as additional destination channels for multi-output instruments" (L21295). An aux is auto-created when you assign a send (L21297).
- **send** is "Short for _aux send_" (L47283). The **Send slot** routes "(via a bus) some or all of the audio signal to an aux channel strip" (L47285). **Send effects** use a "parallel path, via a bus to an aux channel strip" (L21143).
- **Send modes**: **Post Pan**, **Post Fader** and **Pre Fader** (L21159–L21167, L21211–L21215). There are three modes, not the usual two. The glossary defines pre/post fader by the analog mixer (L47177, L47179).
- **Return** has no named term or object. The aux takes the role, described as "send returns" (L19691) and "send/return (bus)" (L46695).
- **Subgroup / submix**: **subgroup** and **mix subgroup** (L21305) use an aux. **summing stack** (L47371) is the track-side version. **submix** is used as a verb and noun (L21295, L21715). Output channel strips can also carry submixes (L21411).
- **VCA groups** / **VCA channel strip**: "Hardware mixing desks sometimes contain separate channels designed specifically to enable the engineer to _submix_… Analog mixing desks often utilize Voltage Controlled Amplifiers (VCAs)… hence the name" (L21715). The VCA channel strip "Represent[s] a VCA group, used to control the volume, or automate a submix" (L19695).
- **output channel strip** "Represent[s] the physical audio outputs of your audio interface" (L19693). It "controls the output level and pan/balance for each physical output" (L47139). The default is **Stereo Out** / **Stereo Output (Output 1-2)** (L21427, L6193).
- The **main output** is "the main output of any stereo project" (L34062). The text also says "main outputs (Stereo Out)" (L6193) and "main output (Output 1-2)" (L33200).
- **main mix** appears once as a plain phrase: "choose the output destination for the main mix" (L21331).
- **master channel strip**: "a separate (final) attenuator stage, changing the overall gain of all output channel strips" (L47045). It has only a Volume fader in stereo, "which functions as a VCA master fader" (L34064). It cannot take plug-ins, so "master effects" go on Stereo Out (L23099). The **master track** controls "the overall volume level of the project" (L1847).
- **Input / output assignment**: the **Input slot** chooses "an input channel of the selected audio device or bus" (L19853). The **Output slot** chooses "the channel strip's output destination" (L19863). **I/O Assignments** live in Settings > Audio (L21435). "Audio hardware inputs are now handled by audio channel strips" (L19705). Input channel strips are legacy and "represent the physical inputs" (L46953).
- **I/O Labels**: "define names for all channel strip Input, Output, and Send (Bus) menu items". They are set per device and "valid for all projects" (L22187, L22201).
- **side chain** is two words in the glossary: "An alternative input signal—usually routed into an effect—used to control an effect parameter" (L47311). There is a body heading at L20621.
- **Monitor mix**: no term found. A headphone mix is built from aux strips and is described only as "a separate headphone mix" (L21339).
- **Mirroring** on output pairs (L21439) is noted but not explored.

## 7. Recording and output

- **record** has two senses: "(1) …capturing a performance… (2) …the actual data… typically referred to using the words _region_ or _file_" (L47219).
- **multitrack recording** is "record multiple tracks at once" (L7133).
- **take**, **take folder** and **comp** are covered in §4.
- **bounce**: "To process MIDI or audio regions with any applied effects… combining (rendering) them into an audio file… real-time and offline" (L46727). A **project bounce** renders "a project to a single audio file or to multiple audio files" (L33188). "Output 1-2 is the default output channel strip used for bounces" (L33194). The **Bounce button** sits on output strips (L46729).
- **Bounce in Place** puts the results "at the same position as the originals" (L6517).
- **mixdown**: "either the bouncing or merging of tracks" (L47083).
- **export**: "create a version of a file… in a different format" (L46885). **Export … All Tracks as Audio Files** gives "one file per track" (L6793, L6853). Projects can also be exported as AAF or FCP XML (L33902, L33928).
- **Freeze function**: "individual offline bounces for each frozen track… rendered into a freeze file" (L46925).
- **render** is not a glossary entry. It is used as the verb that defines bounce (L46727, L33188) and Freeze (L46925).
- **stem**: no export term found. In Logic "stems" means **Stem Splitter** source separation: "separate a stereo audio file… into stems for vocals, bass, drums" (L455, L12935). The stem-export concept is "Export All Tracks as Audio Files".

## 8. Presets and saved settings

- **channel strip setting** (`.cst`): "the routing of a channel strip, including all inserted effects or instruments (plus their presets)… saved and recalled" (L46763, L21043). It is loaded from the **Setting button** (L19829).
- **patch**: "contains the instrument, effects, Smart Controls, and routing settings that control the sound of a track". "Patches can include one or more channel strip settings, and can also contain routing information (auxes)" (L5833–L5837). It is chosen in the **Library**. There are also **performance patches** (L5837).
- **preset**: "A set of plug-in parameter values" (L47181). Its synonym is **setting** in sense (2) (L47295). Channel strip settings can also be saved "as a performance" (L21047).
- **MIDI channel strip settings** (L21977).
- **Track settings**: no saved-file term found beyond patch. The Track inspector parameters are not saved separately.
- **Mixer settings**: no term found for a saved whole-Mixer state. The nearest are a **template** (Mixer configurations, L3309) and a saved "configuration of channel strip controls" (L19921, which is display only).
- **Groove template** (L13199) is a quantize item and unrelated.

---

## (a) False friends

- **loop** means an audio or MIDI *file* (Apple Loops, L47019). The repeat range is the **cycle area** (L46805).
- **bus** is a routing *path*, not a strip (L46741). The bus *channel strip* is legacy (L46743).
- **send** is "an output on an audio device" (L47283). It is not the receiving end.
- **folder** is a region container (L46919). It is different from a **folder stack** (L46921).
- **master track** / **master channel strip** is a VCA-like gain on all outputs with no plug-ins (L47045, L34064). The real "master bus" for processing is **Stereo Out**, an *output* channel strip (L23099). In stacks, "master" can mean the main track (L6091) or the **stack master** (L6099).
- **output channel strip** stands for a *physical* hardware output (L19693), not a channel's output section.
- **stems** means source separation (Stem Splitter, L455), not exported submixes.
- **Session** in **Session Players** / **Session Player region** names virtual players (L47289), not the document. The document is a **project**.
- **patch** is a sound and routing bundle for a track (L47147), not a patch cable or a patchbay setting.
- **setting** has two senses, a parameter value or a plug-in preset (L47295). **Project settings** vs **Logic Pro settings** adds a third use (L47191).
- **record** also means the data itself (L47219).
- **Editor view** is plug-in UI display (L46853), not an "edit view" of tracks. Tim's "edit view" is the **Tracks area**.
- **lane** is an event row in the Step Editor (L46979), not a playlist or comp lane. Takes live in **take folders**.
- **channel**: "MIDI channel" and audio "channel strip" share the word. "Channel Mode" is mono or stereo (L19857).
- **Insert slot / Effect slot** are both in use despite the rename (L46857 vs L19835, L21423).
- **Environment Mixer layer** is a second, legacy mixer (L46869).
- **Smart Controls**' "master effects" sit on Stereo Out, not on the master channel strip (L23099).

## (b) No term found

- **Clip**: none. Logic uses **region**.
- **Return** as a named object: none. The aux plays the role.
- **Monitor mix / cue mix**: none. It is only "a separate headphone mix" built from auxes (L21339).
- **Song / section** as entities: none. Arrangement markers stand for sections, and "section" is a plain word (L27010).
- **Stem export**: none. It is done with "Export All Tracks as Audio Files".
- **Saved mixer state / track preset**: none beyond templates, patches and channel strip settings.
- **Explicit signal direction in the Mixer** (top to bottom): not stated. 🔶 It is only implied by slot order.
- **"Edit view" / "arrange view"**: only the legacy names "Arrange window" and "Arrange area" (L47017, L47437).
- **"Insert"** as a current slot name is officially retired (L46857), though still used.

## (c) Analogies with analog gear

- **Console:** "**channel strip** A virtual representation of a channel strip on a mixing console." (L46761)
- **Console:** "Slide activation is similar to running your finger across several channel strip buttons on good hardware mixing consoles." (L5817)
- **Console / VCA:** "Hardware mixing desks sometimes contain separate channels designed specifically to enable the engineer to _submix_… Analog mixing desks often utilize Voltage Controlled Amplifiers (VCAs) in their circuitry for these submix channels, hence the name 'VCA groups'" (L21715)
- **Console:** "**pre fader** A send in an analog mixer that is positioned before the Volume fader in the signal flow…" and similarly **post fader** (L47179, L47177)
- **Console:** "**sequencer** A computer app used to record both audio and MIDI data and blend the sounds together in a software mixing console." (L47287)
- **Tape:** "Similar to corresponding buttons on a hardware multitrack recorder, Record Enable buttons have the following states" (L5471)
- **Tape:** "Varispeed provides a way to speed up or slow down the entire project, similar to the original varispeed feature of tape machines." (L16652, also L47461)
- **Tape:** "The Dolby Atmos plug-in can have up to 118 objects. Think of it as a multitrack tape machine that has 118 tracks to record on." (L34633)
- **Hardware sequencer:** "Step Sequencer is inspired by classic hardware step sequencers" (L25017)
- **Patchbay (🔶):** the Environment "graphically reflects the relationships between hardware devices outside your computer and virtual devices" and is a "virtual view of your MIDI studio" with cabled objects (L46865, L44179, L44695). The manual never uses the word "patchbay".
- **Playlists (not analog, but a cross-DAW analogy):** track alternatives "are like 'playlists' for individual tracks" (L5527). 🔶 This is a nod to Pro Tools.
