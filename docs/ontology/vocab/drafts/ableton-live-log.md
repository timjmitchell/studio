# Deriving Ableton Live 12's vocabulary: log

This log records an experiment from 2026-12-07. The inputs were `docs/ontology/concepts.toml` (90
concepts) and `data/manuals/daw-video/Ableton-Live-12-Manual.md` (21,852 lines). The output is
`ableton-live.toml`, with 53 terms that map to 41 concepts. The manual is cited as `M#Lnnn`.

## (a) Triage

Out of 90 concepts, 32 were skipped, and 58 were checked against the manual (41 found, 17 with no term).

The skipped concepts and the one-word reason for each:

| concept | reason |
|---|---|
| work, cover, arrangement-of, release, artist, event | catalogue |
| project | catalogue (and a false friend: "Live Project" is a folder) |
| section-kind | music-only |
| song-bar | device-independent |
| written-key, shape, arrangement-role, tuning, capo, adaptation, voice | player-side |
| lead-sheet, chart, lyrics, document, gp-file | notation |
| descriptor, lineage-event | repo-internal |
| studio, unit, physical-instrument, scope, function | studio-level |
| virtual-channel, alt-monitors | hardware-mixer |
| scenario, technique | studio-level |

Live does have a "Tuning Systems" chapter (§15, M#L6773). It covers microtonal tunings, not
open-string pitches, so `tuning` stays out. That is a false friend.

## (b) Concept by concept

The checked concepts below are grouped in the same way as `concepts.toml`.

**Song and structure**
- song: no term. "Song" shows up only as plain English ("song tempo", "song timeline").
- performance: no term. Live is built for performing (Session View), but it has no noun for a performance.
- recording: no term. The nearest word is "sample", which is mapped to media-file instead.
- arrangement: ambiguous. "Arrangement" (M#L1293) is a false friend, mapped as related; the real match is timeline.
- song-structure: no term. Locators and scenes each carry part of it, but nothing names the order and bar counts.
- orchestration: no term.
- section: ambiguous. A scene (M#L3811) is used for "parts of a song", so it is mapped as related with low confidence.
- section-occurrence: ambiguous. A locator is "for organizing a piece into launchable sections" (M#L3239), mapped as related.
- timeline: found. Arrangement (close) and beat-time ruler (related).
- beat: no term. Live counts bars-beats-sixteenths, but the manual never says whether a beat is a quarter note or follows the denominator. Unsure, so not mapped.
- meter: found. "time signature" (same), plus time signature markers and Clip Time Signature.
- tempo: found, same.
- tempo-map: found. Song Tempo automation (close) and Warp Markers (close, per clip).
- absolute-time: found. The time ruler, related.

**Harmony and players**
- concert-key: no own term. The clip "scale" root, mapped as related.
- scale: found, same.
- chord: no term. There is a Chord MIDI effect (M#L13357), but it is a device that adds notes.
- chord-symbol: no term.
- voicing: no term.
- transposition: found. Pitch (close) and Transpose slider (related).
- part: no term. "Parts of a song" (M#L3795) means sections, so it is a false friend.
- instrument-kind: no term. Live sorts by device and tags, not by instrument kind.
- instrument-map: found. The Drum Rack Receive chooser, related.

**Notation and data**
- transcription: found. Convert Harmony/Melody/Drums to New MIDI Track, related.
- midi-file: found, same.
- file: found. Live Clip, narrower.
- media-file: found. "sample", narrower (audio only).
- format: no generic term. There are only specific formats (.als, .alc, .agr, .adv, .asd).
- song-dataset: related to Live Project.
- derived-from: related, through stems and bounce. Live keeps no lineage.

**Devices**
- device: found, narrower. In Live a device is only something hosted on a track.
- plug-in: found, same.
- virtual-instrument: found. "instrument", close.
- emulation: no term. Only the verb "emulates" (Amp, M#L10155).
- multitrack, daw: no term. Live never names its own category.
- parameter: found, same ("control" is more common).
- state: no term. Automation is related. "Device A/B Comparison" (§23.2.2) stores two states but is unnamed as state.
- preset: found, same. Template Sets are narrower.

**Sessions**
- session: found. "Live Set" is same. "Session View" is a false friend.
- track: found, broader. Audio and MIDI tracks are narrower.
- region: found. "clip" is close; audio and MIDI clips are narrower.
- marker: found. Locator (close) and time signature markers (narrower).
- plug-in-instance: no term. A device in a chain is unnamed as an instance.

**Signal and mixing**
- signal: found, close. MIDI Clock is narrower.
- port: ambiguous. Input/Output Channel, low confidence.
- connection: found. "routing", close.
- bus: no own term. Only "output bus" in passing (M#L7771) and "virtual MIDI bus" (M#L7249). Send is related.
- channel: found, broader. "track" is also the strip. Main track is narrower.
- insert: no term. Device chain is related.
- main-mix: found. Main track, close.
- monitor-mix: found. Cue is narrower and auxiliary mix is close.
- submix: found. "submix" is same and Group Track is narrower.
- vca-group: no term. Multi-selected tracks adjust together, which is the closest Live gets.
- mono-sum: found. Utility "Mono", same.
- direct-out: ambiguous. A track output set to an Ext. channel, related.
- return: found. Return track, same.
- stem: found. "All Individual Tracks" is close and Stem Separation "stems" is related.

## (c) Gaps: Live terms with no concept

Each row is a Live term that matters to how a studio works but maps to no concept.

| Live term (manual) | proposed concept / nearest existing |
|---|---|
| clip slot, Session View (§7, M#L3753) | new `clip-launcher`: non-linear grid of launchable material; nearest is none |
| scene (§7.2) | new `scene` (launch row) or widen `section`; currently related only |
| Clip Launch Quantization, Follow Actions, Launch Modes (§16) | new `launch-behaviour`; none |
| Send, Pre/Post (§18.4) | new `send`; a basic mixing concept that is missing (only `return` and `bus` exist) |
| Monitor In/Auto/Off, "monitoring" (§17.1) | new `input-monitoring`; false friend with `monitor-mix`/main monitors |
| Pre FX / Post FX / Post Mixer tap points (§17.5.1) | new `tap-point` (pre/post-fader); none |
| automation, breakpoint envelope (§25); clip envelopes (§26) | new `automation` (parameter values over a timeline); nearest `parameter`/`state` |
| warping, Warp Modes, Warp Markers (§9.2–9.3) | new `time-stretch`/`warp`; Warp Markers ≈ per-recording `tempo-map` |
| groove, Groove Pool (.agr) (§14) | new `groove` (timing/velocity template); nearest `technique` |
| Rack, chain, Macro Controls (§24) | new `parallel-chain` and `macro`; nearest `device` |
| Take Lanes, comp, main lane (§21) | new `take` and `comp`; nearest `track`/`region` |
| Bounce to Audio, Freeze (§20) | new `bounce` (render track to audio); nearest `derived-from`/`stem` |
| MIDI Map Mode, Key Map Mode, control surface (§33) | new `control-mapping`; nearest `instrument-map` (but that maps notes to sounds) |
| Link, Tempo Follower, MIDI Clock/Timecode sync (§36) | new `sync` (leader/follower); nearest `signal` (clock) |
| Metronome, count-in (§19.4, 19.6) | new `click`; none |
| Arrangement Loop, punch in/out (§6.6) | new `loop-range`/`punch`; none |
| Crossfader, Crossfade Assign (§18.5) | DJ-specific; none (skip unless used) |
| Track Delay, Device Delay Compensation (§18.7, 23.6) | new `latency-compensation`; none |
| Tuning Systems, Scala files (§15) | new `temperament`; false friend with `tuning` |
| MPE (§12) | new `mpe`/per-note expression; nearest `signal` |
| Live Pack, User Library, Core Library (§4.6–4.7) | new `content-library`; nearest `preset`/`media-file` |
| Capture MIDI (§19.10) | retroactive recording; none |
| Max for Live (§31) | a plug-in host inside Live; nearest `plug-in` |
| Analysis Files .asd (§5.1.2) | derived sidecar file; nearest `derived-from` |

## (d) Hard cases

1. **Live's "track" covers both `track` and `channel`.** Live has no channel-strip noun. Volume,
   pan, sends and the device chain all belong to the track, so I mapped "track" as broader to both
   concepts. Return, Group and Main tracks play no clips, so they fail our `track` definition
   ("records or plays back music from a file") but are channels. That is one term spanning two
   concepts, plus subtypes that each fall on a different side.
2. **Session and arrangement are false friends.** Our `session` is a Live Set, but Live's
   "Session" is the clip-launching view. Our `arrangement` is a musical concept, while Live's
   "Arrangement" is the timeline view. Our `project` is an artist, but a "Live Project" is a folder.
   An agent matching on labels would get all three wrong, so these terms need explicit negative notes.
3. **The clip vs `region` mismatch comes from Live's model.** The `region` definition is "a placement on a
   track's timeline". Arrangement clips fit it, but Session clips have no timeline position. Neither
   "close" nor "narrower" is exactly right, so I chose close with a note. The Session View's whole
   non-linear model (slots, scenes, launching) has no concept on our side.
4. **`monitor-mix` has two partial candidates.** "Cue" is a solo-to-headphones pre-listen, not a blend,
   and "auxiliary mix" (pre-fader sends into a return) is a blend with no stated listener. Neither is
   `same`. "Cue" is also the word UA uses for a real monitor mix, which makes the same word mean
   different things across our products. Live's "monitoring" is a third, unrelated sense (input monitoring).
5. **Tempo-map, scene and transposition have unclear boundaries.** Live spreads tempo over time across
   Song Tempo automation, Scene Tempo and per-clip Warp Markers. Warp Markers fit the `tempo-map`
   definition ("for a recording") better than anything Live calls tempo. The `transposition` definition
   says "a … setting", which separates the audio clip Pitch control (a setting, close) from the MIDI
   Transpose slider (an edit, related). The definition was precise enough here, and that helped. A
   scene may or may not be a section, depending on how a user works.

The concept definitions caused smaller difficulties too. `beat` ("a quarter note") could not be
confirmed against Live without a lookup the manual doesn't answer. `insert` assumes slots, and Live
has an unslotted chain. `bus` is a concept Live never names, so it had no anchor.

## (e) Effort

The work took about 14 tool rounds against the manual: roughly 75 grep patterns and about 25
region reads of 5–120 lines. I read the manual's §3 "Live Concepts" (470 lines) in full, and it
alone gave about 60% of the terms. The heading list (one grep) drove the gap sweep. I did not read
the whole manual.

- **Easy:** these were one or two lookups each, with a clear "same". Files and formats (Live Set,
  MIDI file, sample), tempo and meter, presets, plug-ins and mono-sum were all easy.
- **Medium:** the device taxonomy (device, effect, instrument, Rack) was medium, mostly because of
  narrower/broader choices.
- **Hard:** signal-and-mixing was hard: track vs channel, cue vs monitor mix, send with no concept,
  bus and insert with no Live anchor, and port vs "Input Channel". Structure-and-time was hard
  because Live's Session/scene model has no counterpart and the false friends needed care.
- **Fast "no term":** the music and harmony groups were quick to resolve as no term (chord, voicing,
  song-structure, orchestration). DAW manuals barely talk about them.
