# UAD Console: deriving the developer vocabulary (blind run, 2026-12-07)

Inputs were `docs/ontology/concepts.toml` (90 concepts) and the UAD Console manual
(`data/manuals/controllers-interfaces/UAD-Console/`, 38 section files, about 6,300 lines). Output is
`uad-console.toml` next to this file: 63 terms, 76 mappings (15 same, 10 close, 25 narrower, 26 related),
confidence 34 high, 24 medium, 5 low. Sources below are short paths relative to the manual folder.

## (a) Triage

I triaged 34 concepts in and 56 out. One concept I triaged out (technique) came back in during the manual sweep.

The concepts triaged in are tempo, beat, file, format, studio, device, unit, plug-in, daw, function,
parameter, state, preset, emulation, scope, session, track, plug-in-instance, signal, port,
connection, bus, channel, insert, main-mix, monitor-mix, submix, vca-group, virtual-channel,
alt-monitors, mono-sum, direct-out, return and scenario.

The concepts triaged out, with a one-word reason:

| Concept | Reason |
|---|---|
| song, work, cover, arrangement-of, release, artist, project | music-side |
| recording | no-files (Console writes no audio; "print" is a routing switch) |
| performance, event | music-side |
| arrangement, song-structure, orchestration, section-kind, section, section-occurrence, song-bar | music-side |
| timeline, tempo-map, absolute-time, meter | no-timeline |
| concert-key, written-key, scale, chord, chord-symbol, voicing, shape, transposition | harmony |
| part, arrangement-role, instrument-kind, tuning, capo, adaptation, voice | players |
| instrument-map | no-MIDI-notes (the MIDI note table maps notes to Scenes, not to sounds) |
| lead-sheet, chart, transcription, lyrics, document, midi-file, gp-file | notation |
| song-dataset, media-file, descriptor, lineage-event, derived-from | dataset |
| physical-instrument, virtual-instrument, multitrack | out-of-product (VIs get one passing mention, 06#L52) |
| region, marker | no-timeline |
| stem | no-files |
| technique | music-side (**triage miss**: Channel Strip Presets turned out to be named processing chains) |

## (b) Each concept checked

| Concept | Result | Developer term(s), why |
|---|---|---|
| tempo | found | "Tempo" (05#L26). It is the same concept, but a single value with no song link |
| beat | no term | Only appears inside "beats per minute" |
| file | found | "session file", "preset file" (25#L6, 14#L51). Narrower |
| format | found | "suffix" (.uadmix/.uadio/.uadchannel, 25#L49). It is close: an extension, not an encoding |
| studio | ambiguous | "multi-unit system" / "Apollo Expanded" (30#L8) is only related. Console has no word for the whole studio |
| device | found | "device" (33#L179) is narrower: it only means Apollo/Volt hardware |
| unit | found | "unit" (30#L18) is the same; "device" is a close synonym. UA uses both words for one box |
| plug-in | found | "UAD plug-in" (10#L10) is close, because the host is not a DAW |
| daw | found | "DAW" (01#L10), same |
| function | ambiguous | "UAD Console Functions" (01#L28) is a feature list; FCN is a button. Both are only related |
| parameter | found | "parameter" / "control" / "setting" (02#L192), used interchangeably |
| state | found | "settings" / "configuration" (01#L69). Also "Session State", which is a parameter |
| preset | found | Four kinds: plug-in preset, Channel Strip Preset, I/O preset, Plug-In Scene. A Console session is also a "session preset file" |
| emulation | found | "Unison plug-in" (narrower) and "Unison" (related) |
| scope | found | "global parameters" vs session (25#L28) is close. "Isolate" is related |
| session | found | "DAW project" (26#L16) is the same concept. "session" is a false friend for a Console mixer file |
| track | ambiguous | Only as a slip for channel (20#L210, 09#L12) or as a DAW track |
| plug-in-instance | found | "instance" (12#L48) is close. It belongs to a Console session, not a DAW Session |
| signal | found | "signal" (06#L14) is narrower: audio. Clock is in "Clock Source" |
| port | found | "input" / "output" / "hardware input" / "jack". "input" is overloaded |
| connection | found | "route" (close), "Flex Routing", "Cue Mirror" (narrower), "I/O Matrix" (related) |
| bus | found | "mix bus" (same), "aux bus" (narrower). "send" is the alt in our concept, but UA's send is not a bus |
| channel | found | "channel strip" / "input channel strip" (06#L6), same |
| insert | found | "insert" / "insert slot" (10#L6), same. "Unison insert" is narrower |
| main-mix | found | "monitor mix" / "main monitor mix" / "MIX" (20#L6), same. This is a false friend |
| monitor-mix | found | "cue" / "cue mix" (18#L6), same |
| submix | no term | Console has no groups. The aux bus is related ("grouped signal processing", 01#L36) |
| vca-group | no term | "Stereo Link" is related only. "Adjust All" (02#L210) is a temporary gang, not recorded |
| virtual-channel | found | "Virtual Inputs" (06#L52), same |
| alt-monitors | found | "ALT" / "ALT monitors" (22#L76), same |
| mono-sum | found | "Monitor Mono" / "MONO" / "Aux Mono" (22#L132), same. "Mono Fold" is close |
| direct-out | found | "Flex Routing" (19#L6) is close: it mirrors to the monitor mix by default |
| return | found | "aux return" (21#L12), same |
| scenario | no term | UA uses "scenarios" only as a plain word (01#L51, 13#L69) |
| technique | found (late) | "Channel Strip Preset" is related (21#L42) |

## (c) Gaps: developer terms with no concept

These terms matter to how the studio works but have no concept. Each row gives the proposal or the nearest existing concept.

| UA term | Why it matters | Proposal / nearest |
|---|---|---|
| send, cue send, aux send (17#L6, 18#L16) | This is how every monitor mix is built. Our bus alt "send" conflates the feed with the bus | New concept **send**: a channel's level-controlled feed into a bus. Remove "send" from bus alts |
| Aux Pre / Post, pre-fader, Insert Effects REC/MON (21#L80, 10#L112) | These decide whether a cue follows the main fader, and whether the DAW records wet or dry | New concept **tap point** (pre/post fader, pre/post insert), a property of send and of a feed to the DAW |
| Cue Source / MIX switch, Monitor Source Select (18#L96, 22#L242) | A cue can carry the main mix, and the speakers can play a cue | New concept **mix source** (which mix feeds an output), or a relation on connection |
| mixer / internal DSP mixer (01#L14) | Channel's definition says "through a mixer", but mixer itself is undefined | New concept **mixer** (narrower of device or function=mix) |
| monitor unit / expander unit (30#L18) | Clock, monitor outputs and talkback live on one unit | **unit role** (leader/follower), or a note on unit |
| multi-unit system / Apollo Expanded (30#L8) | Several units act as one device | **device group**, or the device:unit relation documented as 1:n |
| I/O Matrix, driver channel, Custom Name, Channel Count (34#L6) | It decides what the DAW sees as inputs and outputs | New concept **driver channel** (a port as the OS/DAW sees it). Connection covers the mapping |
| Input Label vs hardware name vs Custom Name (20#L110, 34#L187) | One input has three names in three places | A note on port/channel naming, or **label** as a property |
| Console session vs DAW project; SYNC; Cached Sessions (25#L6, 26#L16) | Device state is saved inside another device's session | Note under session/preset. A relation: **state stored in** session |
| Plug-In Scene (13#L12) | A partial preset inside a session, MIDI-recallable | Narrower of preset. Maybe **snapshot** or **scene** as its own concept |
| global parameters vs session (25#L28); Isolate (04#L90) | These decide what a session load changes | Scope exists. Define what "session" scope means for a non-DAW device |
| DIM, Talkback, Monitor Level, Monitor Mute (22#L232, 24#L12) | These are monitor controller functions | New concept **monitor controller** (main-mix control: level, dim, mute, mono, source, ALT, talkback) |
| Stereo Link / stereo pair (20#L170) | Channels and ports come in linked pairs | **stereo pair** (channel or port pair) |
| Clock Source, Sample Rate (05#L103, 05#L81) | These cause the "no sound / clicks" class of faults | New concepts **clock** (leader/follower) and **sample rate**. Signal's alt "clock" is too thin |
| Realtime UAD Processing / DSP vs native (01#L12) | Where processing runs decides latency and what is recorded | **processing location** (on-device DSP vs host CPU), or a note on plug-in |
| Unison insert, Unison (10#L34, 16#L8) | The plug-in reconfigures the analog hardware | Narrower of insert / emulation is enough. Possibly a **hardware-coupled plug-in** note |
| Monitor Mode / surround (29#L228) | It sets the channel format of the main mix | Low priority. **channel format** (mono/stereo/surround) |
| Tap Tempo, MIDI control of Scenes (05#L52, 36) | These are MIDI-driven control paths into Console | They fit under signal (MIDI) plus parameter. Agents/control.md territory |
| Preamp, Input Select (mic/line/Hi-Z), 48V, Pad, Reference Level (07) | One channel switches between several ports; these are source-matching settings | Parameter covers the settings. Port↔channel 1:n should be stated |

## (d) Hard cases

1. **"monitor mix" is a false friend.** UA's "monitor mix" (20#L6) is our *main mix*, and our *monitor mix* is UA's *cue*. The CLAUDE.md note warned me; without it I'd have mapped UA "monitor mix" to monitor-mix on string match. The concept alt list makes it worse, because main-mix has the alt "monitor" and monitor-mix has the alt "cue". A matcher on labels plus alts would score both ways.
2. **"session" is a false friend.** Our session is a DAW project. UA's session is a saved mixer configuration, which UA itself calls a "session preset file" (25#L6), and UA says "DAW project" for our session. One UA term therefore spans preset, file and (by name) session. I chose preset/close, session/related and file/narrower, but a reasonable scorer could pick session/close.
3. **Four or five preset kinds.** Plug-in preset, Channel Strip Preset, I/O preset, Plug-In Scene, and the session-as-preset all map to *preset* as narrower. Our preset alt "scene" invites Plug-In Scene, but a Scene is partial and lives inside a session. Our concept doesn't distinguish whole-device from partial state.
4. **device vs unit.** UA uses "device" (Devices column, Device Name, Identify) and "unit" (monitor unit, multi-unit) for the same physical Apollo. Our *device* is the kind or role and *unit* is the instance, so UA "device" is really our *unit*. UA "device" also covers offline placeholder entries, which are not units Tim owns. I picked unit/close and device/narrower; scoring could go either way.
5. **"input" means two things.** It is the jack (port) and the strip (channel), often in one sentence (06#L6). Also, one preamp channel has three ports (mic, line, Hi-Z), so channel↔port is not 1:1. I gave it two close mappings.
6. **Flex Routing vs direct-out.** The manual says outright "this feature is not a mix bus" (19#L10), which matches our definition, but by default the channel is *also* mirrored to the monitor mix. I chose close rather than same.
7. **"send" in bus alts.** Our *bus* lists "aux" and "send" as alts, but in UA a send is the per-channel control and the aux bus is the bus. Mapping "send" to bus/same would be wrong; I used related and logged a gap.
8. **plug-in's definition.** "Hosted by a DAW or another plug-in" excludes Console, which is a mixer app running on DSP. So UAD plug-in becomes close, not same, purely because of the definition wording. The same goes for plug-in-instance ("of one Session").
9. **Relation vocabulary is coarse for overloaded UI labels.** "MIX" is the main mix in one place, a cue source switch in another, and the talkback "MIX bus" in a third. "Control Room" is a UI column, while our main-mix alt "control room" means a room. I kept these as alt_forms of one term each, which hides the overloading.

## (e) Effort

There were about 35 manual lookups: 15 whole-section reads (01–07, 09–15, 17–26, 30, 32–37 in batches), about 10 targeted greps or line checks, plus heading scans of 27–29 and 38. I read roughly 3,500 of the 6,300 lines. I skimmed Unison (16) and skipped Sonarworks (27), bass management (28) and x16D networking (31) as out of scope.

The **signal-and-mixing** group was the easiest. Nearly every concept has a direct UA term, and the manual is organised by those terms (Sends, Cues, Aux Returns, Flex Routing, Monitor Column). It also produced most of the gaps (send, tap point, mix source, monitor controller).

The **devices** and **sessions** groups were the hardest. Device vs unit, preset vs session, plug-in's DAW-bound definition and the scope levels all needed judgement. They are where the false friends live.

The **structure-and-time** group had only tempo. The music, harmony, players, notation and data groups triaged out in one pass, with one miss (technique).

Writing the TOML and the log took longer than the lookups. Most of the time went into choosing relations, not finding terms.
