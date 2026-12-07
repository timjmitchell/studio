# Glossary (solution-layer terms)

> 🚧 This page is under construction, like everything in [docs/ontology/](README.md). This will become
> the **vocabulary**, with mappings in SSSOM terms (see the README).

This page lists developer terms, exact and manual-grounded, mapped to the reference concepts in
[model §4](model.md#4-vocabulary-and-ontology-method) per
[model §4.1a](model.md#41a-reference-and-solution-architecture-layers). The terms were moved here from the first-pass notes on 2026-12-04. The UA cue rules and Tim's
monitoring practice are in the [UAD Console setup §2](../../data/setup/uad-console.md#2-monitor-mixes).

| Term | Product | Meaning there | Maps to (relation) | Source |
|---|---|---|---|---|
| **MONITOR** | UAD Console | Control-room outputs and their level / mute / dim | main mix (same) | [Monitor Column](../../data/manuals/controllers-interfaces/UAD-Console/22-monitor-column.md) |
| **Cue** (CUE 1–4) | UAD Console | A cue mix bus plus its output assignment; 2–4 per system | monitor mix (close: with MIX on, the output carries the main mix) | [Cues](../../data/manuals/controllers-interfaces/UAD-Console/18-cues.md) |
| **HP**, **LINE 3/4** (cue names) | UAD Console, Apollo Twin | The Twin's two fixed cue buses | monitor mix (close) | [Hardware Settings](../../data/manuals/controllers-interfaces/UAD-Console/33-hardware-settings-panel.md) |
| **Cue Outputs** | UAD Console | Matrix routing cues to hardware outputs | monitor mix → output (implements) | [Cues](../../data/manuals/controllers-interfaces/UAD-Console/18-cues.md) |
| **MIX** (switch) | UAD Console | Per cue output: main monitor mix (lit) or the cue bus (dim) | chooses main mix vs monitor mix | [Cues](../../data/manuals/controllers-interfaces/UAD-Console/18-cues.md) |
| **MONO** (switch) | UAD Console | Per cue output: sums the cue to mono | mono sum (same, cue outputs only) | [Cues](../../data/manuals/controllers-interfaces/UAD-Console/18-cues.md) |
| **Cue Mirror to** | UAD Console, rack models | Copies a cue to a line pair; that output is no longer available to the DAW | monitor mix delivery (implements) | [Cues](../../data/manuals/controllers-interfaces/UAD-Console/18-cues.md) |
| **Digital Mirror** | Apollo / Console | Copies the monitor outputs to S/PDIF (AES on x16) | main mix (related) | [LUNA manual](../../data/manuals/plugins/LUNA-3.0-Manual.md#L10509) |
| **Virtual** (VIRTUAL 1–8) | UAD Console | Input strips fed from the computer's software outputs | virtual channel (same) | [Input Channel Strips](../../data/manuals/controllers-interfaces/UAD-Console/06-input-channel-strips.md) |
| **Aux** (AUX 1/2) | UAD Console | Two stereo aux buses; returns host plug-in inserts | return (same) | [Aux Returns](../../data/manuals/controllers-interfaces/UAD-Console/21-aux-returns.md) |
| **Flex Routing** | UAD Console, rack models | Input channel → any hardware output; not a mix bus | direct out (related) | [Output Flex Routing](../../data/manuals/controllers-interfaces/UAD-Console/19-output-flex-routing.md) |
| **ALT** (ALT 1/2) | UAD Console | Alt monitor outputs fixed to Line 1-2 / 3-4 | alt monitors (same) | [Hardware Settings](../../data/manuals/controllers-interfaces/UAD-Console/33-hardware-settings-panel.md) |
| **Summing Stack** | Logic Pro | Subtracks routed to a bus whose aux "functions as an audio subgroup" | submix (narrower) | [UG L6115](../../data/manuals/daw-video/logic-pro-mac-user-guide.md#L6115) |
| **Groups** | Logic Pro | Channel strips whose chosen parameters are "controlled for the entire group at once" | VCA group (close) | [UG L19865](../../data/manuals/daw-video/logic-pro-mac-user-guide.md#L19865) |
| **Group Track** | Ableton Live | "Serves as a submixer for the selected tracks" | submix (same) | [Live 12 L1567](../../data/manuals/daw-video/Ableton-Live-12-Manual.md#L1567) |
| **Patch** | Boss VE-500 (and other Boss units) | A saved set of effect settings, selected by number | preset (same) | [VE-500 Owner's Manual: Patch Structure](../../data/manuals/boss-roland/Boss-VE-500-Owners-Manual.md) |
| **Software Instrument** | Logic Pro | "A virtual instrument for which the sound is calculated by the computer processor"; played on instrument tracks, inserted in the Instrument slot | virtual instrument (same) | [UG L47331](../../data/manuals/daw-video/logic-pro-mac-user-guide.md#L47331) |
| **channel strip** | Logic Pro | "A virtual representation of a channel strip on a mixing console", with Input, Output, Send and Effect slots | channel (same) | [UG L46761](../../data/manuals/daw-video/logic-pro-mac-user-guide.md#L46761) |
| **aux channel strip** | Logic Pro | A channel strip that "can be used as a send/return (bus) and subgroup control" | return (close); submix (close) | [UG L46695](../../data/manuals/daw-video/logic-pro-mac-user-guide.md#L46695) |
| **channel strip setting** | Logic Pro | A channel strip's routing "including all inserted effects or instruments (plus their presets)", saved and recalled | preset (narrower: a whole channel's) | [UG L46763](../../data/manuals/daw-video/logic-pro-mac-user-guide.md#L46763) |
| **region** | Logic Pro | "A rectangular segment in the Tracks area that represents the recordings and added media files in a project, and acts as a container for audio or MIDI data" | region (same) | [UG L47221](../../data/manuals/daw-video/logic-pro-mac-user-guide.md#L47221) |
| **asset** | Logic Pro | Media files and other files a project uses: audio and video files, Sampler and Ultrabeat samples, Space Designer impulse responses; saved in the project or referenced | media file (close: includes video and IRs, not MIDI) | [UG L4229](../../data/manuals/daw-video/logic-pro-mac-user-guide.md#L4229) |
| **Arrangement track** | Logic Pro | A global track of arrangement markers, used to "organize a project into sections, then move or copy the sections to build an arrangement" | song structure (close: section order and lengths only) | [UG L969](../../data/manuals/daw-video/logic-pro-mac-user-guide.md#L969) |
| **Arrangement View** (the *Arrangement*) | Ableton Live | The linear timeline; "the complete layout of a song or project is referred to as the Arrangement" | arrangement (broader: the whole timeline, every track and clip) | [Live 12 L3217](../../data/manuals/daw-video/Ableton-Live-12-Manual.md#L3217) |
