---
unit: uad-console
apps: ["UAD Console"]
tags: [console, uad, apollo, cue, monitor-mix, ua, virtual-channel]
---

# UAD Console setup

This is Tim's setup of UAD Console, the mixer app for the two Apollos (x8 and Twin X): monitor
mixes, inputs, Unison preamps and inserts. It is the starting point for an agent working with
Console's live state, its sessions and its presets.

- **Unit:** `uad-console` ([inventory](../inventory/software.toml))
- **Facts:** [uad-console.toml](uad-console.toml) (file locations, state levels, read and control paths, agents, checks)
- **Product:** Universal Audio UAD Console. Manual: the [UAD Console mirror](../manuals/controllers-interfaces/UAD-Console/INDEX.md)
- **Controls:** Apollo x8 (engine device 0) and Apollo Twin X (device 1), with the UAD-2 Satellite as extra DSP ([ua-system.toml](../inventory/ua-system.toml))
- **Control paths:** the UA Mixer Engine (TCP 4710), Console MIDI, shortcuts, files ([all devices' paths](../../agents/control.md))
- **Agents:** `ua_snapshot.py` (live state), `ua_schema.py` (the engine's schema) and `ua_files.py` (saved files), in [agents/console/](../../agents/console/README.md)
- **Live state:** the latest snapshot in [data/snapshots/ua-console/latest.md](../snapshots/ua-console/latest.md)
- **Pairs with:** [Logic Pro](logic-pro.md) (main out into the Twin X virtual inputs; Console Recall plugin), SoundID Reference (runs inside Console), UA Midi Control and the Stream Deck (MIDI into Console)

Confidence marks are explained in the [README](README.md#conventions); 🏷 means read from the
machine. UA's terms are mapped to the reference terms (monitor mix, main mix, submix, virtual
channel) in the [glossary](../../docs/ontology/glossary.md).

## How I use it

### Console as the hub

Tim described this on 2026-10-11. Console is the hub of the studio and works like the input
and monitor sections of a traditional recording console. Preamps and inputs go "to tape", and
the signal coming "off tape" is monitored. Monitoring through Console bypasses the DAW, so
latency is very low. The DAW's outputs come back into Console, which then makes the monitor
mixes, like the monitor-fader section on an old console.

Two Console features carry most of the routing. Both Apollos have **virtual channels**, which
are inputs that carry stereo returns from the computer, each on its own Console fader. **Cues**
are UA's monitor mixes.

| Console channel | Fed by | What it's for | Live check 🏷 2026-10-11 |
|---|---|---|---|
| Twin X VIRTUAL 1/2 | Logic's main output | The DAW's mix gets its own fader, balanced against live inputs. The same pattern works for any DAW (Ableton too). LUNA is a special case, still to document | active, fader −10.2 dB |
| x8 VIRTUAL 1/2 | The macOS default output, set in Audio MIDI Setup | System audio (YouTube in a browser, etc.) on its own fader | active, −17.7 dB |
| x8 VIRTUAL 3/4 | A DAW submix when needed, e.g. drums | A submix on its own fader, so a monitor mix can balance it separately (pattern C below) | active, −14.1 dB; nothing routed by default |

The physical wiring into and out of the Apollos is in
[connections.studio.toml](../inventory/connections.studio.toml), and the one-page picture is in
the [studio overview](../../docs/studio/overview.md).

### Monitor mixes

The studio's default monitoring setup is recorded as setups in the
[studio preferences](../../docs/studio/preferences.md#setups), and it looks like this:

| Mix | Carries | Format | Mirror | Listener | Status |
|---|---|---|---|---|---|
| Main | the main mix | stereo | | Mackie HR824s on x8 MONITOR L/R; the Twin X knob sets the level | live |
| CUE 1 (Twin X "HP") | the main mix (MIX on) | stereo | none | MDR-7506 on Twin X HP | live 🏷 2026-10-11 |
| CUE 2 (Twin X "LINE 3/4") | its own mix | stereo | Line 7-8 | PSM300 in-ears on x8 outputs 7/8 | 🧪 2026-10-11, heard on the in-ears |
| CUE 3 | its own mix | mono | Line 3-4 | Turbosound wedge on x8 output 3 | 🧪 2026-10-11; a Recall load cleared the mirror at 23:34 (see Sessions) |
| CUE 4 | | | | | inactive |

CUE 2 also reaches the x8's front HP 2 jack and the Twin X LINE 3/4 outputs. Nothing is cabled
to LINE 3/4 (Tim, 2026-10-11), and a guest on HP 2 would hear Tim's in-ear mix.

### DAW playback in a monitor mix

DAW playback gets into a monitor mix in one of three ways (Tim, 2026-10-11):

| Pattern | How | Good for |
|---|---|---|
| A. Blend in Console | The DAW sends its main mix (and optionally stems) to virtual channels, and each monitor mix balances them against the live inputs | Simple, with everything balanced in one place. Tim's default: Logic main → Twin X VIRTUAL 1/2 |
| B. Blend in the DAW | DAW aux sends or buses build separate playback mixes, each sent to a virtual channel or straight to an output pair | Detailed per-performer playback mixes using the DAW's mixer and automation |
| C. Both | The DAW sends a few submixes (e.g. drums, everything else) to their own virtual channels, and Console blends them with the live inputs | "More me, more drums" per performer. This is what x8 VIRTUAL 3/4 is for |

### Troubleshooting a monitor mix

An agent can answer "Why can't I hear myself in the in-ears?" from the live engine. It checks
which cue mirrors to Line 7-8, whether that cue carries the main mix, and the channel's send
level to that cue.

## Decisions

- Tim keeps 3 cues active, because unused ones clutter Console.
- All the wiring is on the back of the x8, so cues mirror to the rear line outputs. The x8's
  front headphone jacks stay free for a second pair of headphones with a different mix.
- The studio default session is `Default-20261011`, saved on 2026-10-11 with the default
  monitoring setup.
- Console channel labels follow a fixed form, `A#`/`B#` plus the source (`A5 OX 1`,
  `B2 Guit Dir`), so they work as a declared wiring map an agent can read live.
- The version to track is the Console app's, because Console is what Tim and the agents
  control. The engine and other UA versions are recorded for reference only.
- Every write to the engine needs Tim's go-ahead first, with a dry run and a read-back (see
  [CLAUDE.md](../../CLAUDE.md)). Stay on port 4710; the other UA services aren't probed.

## Presets

### Sessions

The full list, with each session's devices, channels and plugins, comes from
`uv run agents/console/ua_files.py sessions`. In `Default-20261011` the channels with a Unison
preamp or insert are (👁 2026-12-04, from `ua_files.py session Default-20261011`):

| Device | Channel | Plugins |
|---|---|---|
| Apollo x8 | A1 Mic Dyn | Manley VOXBOX (Unison); UA 1176 Rev A (off) |
| Apollo x8 | A3 Mic Cond. | Neve Preamp (Unison); UA 1176 Rev A (off) |
| Apollo x8 | A4 Mic | API Vision Channel Strip (Unison) |
| Apollo Twin X | B2 Guit Dir | Manley VOXBOX (Unison) |

The older sessions (2023–2025 🏷) show the inputs moving around over the years:

- x8 inputs 1–2 were SM7 or vocal, pedalboard "O2", bass, Tonex and Mod5.
- x8 inputs 3–4 were the condenser (KX67 or Rode) and "PB Dir" (pedalboard direct).
- x8 inputs 5–6 were OX 1 and OX 2 every time.
- Twin X inputs 1–2 were SM7, line inputs, bass DI and drums.

Across those sessions the most-used Unison preamps were the Neve Preamp (18) and the Manley
VOXBOX (10). The most-used inserts were Pure Plate (15), 1176 Rev A (11) and RealVerb-Pro (6).

### I/O presets

The live I/O Matrix is **Default**, with no preset loaded (🧪 2026-10-11). The engine also
reports `IOMapPresetDirty = true` ❓. Tim's four presets, compared slot by slot with the live
driver routes:

| Preset | Saved | What it changes | Use 🔶 |
|---|---|---|---|
| `Preset 1` | 2023-04-03 | Driver inputs 5–6 renamed UAD OX1 / UAD OX2 | Names in the DAW's I/O labels |
| `Stream` | 2023-08-13 | Driver inputs 1–2 = MON L/R (the main mix) | Streaming apps that record the first two inputs |
| `Screencapture` | 2024-12-08 | Driver inputs 1–2 = AUX 2 L/R | Screen recording with its own aux mix |
| `Reset?` | 2024-11-22 | An older order, without CUE 4 and with MON after the virtuals | Probably a backup |

The 14 factory presets are for other Apollo models and layouts (A16, x16, 8p, Pro Tools,
Legacy).

### Plugin presets

Tim has these UAD plugin presets (👁 2026-12-04, from `ua_files.py plugin-presets`):

| Plugin | Presets |
|---|---|
| Neve Preamp (Unison) | K47, K472, Ribbon, k67 |
| Neve 1073 | TIM k67, Tim1, ribbon |
| SSL E Channel Strip | k67, ribbon |
| API Vision Channel Strip (legacy) | Acoustic Electric IR, Donny Basic Tom, Tim Voiceover |
| Manley VOXBOX | SM71 |
| Oxford SuprEsser DS | Tim VO De-Esser |
| Helios Type 69 | ribbon perc |
| Korg SDD-3000 | U2 |
| Ampex ATR-102 | Slapback1 |
| Manley Massive Passive (mastering) | everthing-mstr, lapelle-master, savior-master |

🔶 The names suggest mic-specific preamp presets: k67 and K47 for the condenser on A3 (older
sessions call it KX67), Ribbon for a ribbon mic, SM71 for an SM7 (older sessions name one on
A1).

## How it works

### Cues

UA's cue rules are in the manual ([Cues](../manuals/controllers-interfaces/UAD-Console/18-cues.md)) ✅.
In short, there are 2–4 stereo cue buses shared across both Apollos (the Twin X's "LINE 3/4"
is CUE 2), cue sends are pre-fader and pre-mute, and Cue Outputs routes each cue to hardware
outputs, where the MIX switch (`MixInSource` = `mon` or `cue`) picks the main mix or the cue's
own mix. The rules that bite in this studio are under Things to watch.

### Channels and names

Each input has three names, and only the inventory port is stable (🧪 2026-10-11). Some
Console labels go stale when wiring moves: in October 2026 `B2 Guit Dir` named an input that
was no longer used, and `A4 Mic` carried the clean guitar DI.

| Inventory port | Hardware name (engine default) | Driver name (what Logic sees) | Console label |
|---|---|---|---|
| `apollo-x8:in-4` | ANALOG 4 | A MIC/LINE 4 | A4 Mic |
| `apollo-x8:in-5` | ANALOG 5 | A LINE 5 (or "UAD OX1" with I/O preset `Preset 1`) | A5 OX 1 |
| `apollo-twin-x:in-1` | ANALOG 1 | B MIC/LINE/HIZ 1 | B1 PdlBrd |

Logic never sees Console labels. Its I/O settings show the driver names from the I/O Matrix,
which can be renamed and saved in an I/O preset. `ua_snapshot.py` records all three names on
every input.

"How many channels" means something different at each layer (🧪 2026-10-11 22:05; the 13
strips were confirmed by Tim in the Console UI):

| Layer | Count | What it is | Engine source |
|---|---|---|---|
| Driver routes (I/O Matrix) | 44 in / 42 out (36 / 34 active) | The Core Audio channels Logic sees | `/` `TotalDriverInputRoutes` / `TotalDriverOutputRoutes` |
| Mixer input slots | 50 (x8 28, Twin X 22) | Every input Console could show, including talkback and placeholders | `/devices/N/inputs/M` |
| Visible channel strips | 13 (x8 10, Twin X 3) | What Console shows | slots that are `Active` and not `ChannelHidden`, minus talkback |

- The x8 has 34 driver inputs: 8 analog, 8 ADAT, 2 S/PDIF, 8 virtual (5–8 inactive), MON
  L/R, AUX 1–2 L/R and talkback 1–2. The Twin X has 10: 2 analog, 4 virtual (3–4 inactive), 2
  S/PDIF and talkback 1–2. MON, AUX and talkback exist only as driver inputs, for recording a
  mix.
- The x8 has 36 driver outputs: MON L/R, LINE 1–8, 8 ADAT, 2 S/PDIF, 8 virtual (5–8
  inactive) and CUE 1–4 L/R (CUE 4 inactive). The Twin X has 6: MON L/R and 4 virtual.
- A stereo pair is one strip, and its right side reports `Active = false`.
- A hidden channel is still on. The x8's ADAT 1–8 and both S/PDIF L inputs are `Active` but
  `ChannelHidden`. Hiding removes the strip and its meter ✅
  ([Meter Bridge](../manuals/controllers-interfaces/UAD-Console/03-meter-bridge.md)). 🔶 It
  probably leaves the audio running, so a hidden input could still feed a mix. ❓ to test.
- Talkback is a slot, not a strip. The Twin X talkback slot is active and not hidden, but
  Console doesn't show it as a channel.
- The x8 has virtual channels 1–4 (two stereo strips) and the Twin X has 1–2 (one strip).

### State levels

Console's state sits at three levels: configuration (the engine ini and I/O presets), session
(`.uadmix` files) and live (the engine). A change at a higher level is more disruptive. The
paths and how to read each are in [uad-console.toml](uad-console.toml).

Sessions save each input's name, fader, sends, plugins, `kPropChannelHidden` and
`kPropEnabledByUser`. Cue mirrors, hardware gains, sample rate and the I/O Matrix are global,
so they stay the same when a session loads ✅
([Console Sessions](../manuals/controllers-interfaces/UAD-Console/25-console-sessions.md)). In
`Default-20261011` the cue outputs carry only fixed bus numbers (`kPropSynchOut`) 🧪.

The ini file can be read without touching the engine (🧪 2026-10-11):

- `CueOutputDestinations` holds the cue mirrors. `cueNum` 0 is CUE 1. The values use the
  session's `kPropSynchOut` numbers for x8 outputs: −1 = none, 8–15 = Line 1–8 (the first of
  the pair), 16–23 = ADAT 1–8, 6 = S/PDIF.
- `CueMixInSources` says what each cue carries: 0 = the main mix, 2 = the cue's own mix.
- It also holds `CueBusCount`, `MonMixToMono`, the sample rate, clock, buffer size, alt
  monitors, dim, the correction states and the monitor level.

An I/O preset saves only the driver map: which hardware channel sits in each driver slot, and
its name. A Logic project's inputs and outputs refer to driver channel numbers, so loading
`Stream` would make Logic's Input 1 record the main mix instead of x8 mic 1.

### Control

An agent controls Console through the UA Mixer Engine, which reaches almost everything in the
mixer; the other paths (Console MIDI, UA Midi Control, shortcuts) cover only a few actions.
Each path and how far it's proven is in [uad-console.toml](uad-console.toml).

The engine describes itself (🧪 2026-10-12). Every `get` returns each property's `type`,
`min`/`max` or enum `values`, `default`, and (for some) `readonly: true`. The root node also
lists every command with its arguments. `uv run agents/console/ua_schema.py` writes the schema
to [`data/snapshots/ua-console/engine-schema.json`](../snapshots/ua-console/engine-schema.json).

The settable properties have no `readonly` flag (🔶 the flag is incomplete, e.g. `Version` and
`SerialNumber` carry none):

| Node | Useful writable properties |
|---|---|
| `/` (global) | `Session` (list of saved sessions, current value), `IOMapPreset`, `SampleRate`, `ClockSource`, `CueBusCount`, `TalkbackOn`, `Tempo`, `UndoRedo`, `MidiInputDevice` |
| `/devices/N` | `DimAttenuation`, `AltMonSelection`, headphone/speaker correction enables, `HPnSendPostFader` |
| `/devices/N/inputs/N` | `Mute`, `Solo`, `FaderLevel` (dB, −144…+12), `Pan`, `Name`, `Stereo`, `ChannelHidden`, `Preset`, `Isolate` |
| `…/inputs/N/preamps/N` | `Gain`, `48V`, `Pad`, `HiZ`, `LowCut`, `Phase` |
| `…/inputs/N/sends/N` | `Gain`, `Pan`, `Bypass`, `PostFaderOverride` (aux and monitor-mix (cue) sends) |
| `…/effects/N` | `Power`, `Preset`, `EffectName`; plugin `parameters/N`: `NormalizedValue`, `StringValue` |
| `/devices/N/auxs/N` | `FaderLevel`, `Mute`, `MixToMono`, `SendPostFader` |
| `/devices/N/outputs/N` | `Name`, `Pad`, `AltMonTrim`, `AltMonEnabled` |
| `/pluginscenes/N` | `RecalledSceneIndex` |

The commands fall into the groups below. The schema file has every command's arguments.

| Group | Commands | Risk |
|---|---|---|
| Read / backup | `ToXML {path}`, `GetSpeakerTrims`, `Get*CorrectionSpec`, `DumpChains` | 🔶 read-only; `ToXML` + `FromXML` could give whole-state backup and restore for undo |
| Sessions | `OpenSession`, `SaveSession`, `SaveSessionAs`, `NewSession`, `RenameSession`, `SaveLastUsedSession` | load replaces the whole mix |
| I/O Matrix | `SaveIOMapPreset`, `RenameIOMapPreset`, `Import`/`Export` | changes what the DAW sees |
| Mixer edits | `CopyChannel`/`PasteChannel`, `MoveChannel`, `CopyInsert`/`PasteInsert`/`MoveInsert`/`ShuffleInserts`, `ClearSolos`, `ClearClips` | |
| Presets / snapshots | `SaveAsPreset`, `SaveAsSnapshot`, `ImportSnapshots`/`ExportSnapshots`, `MovePreset`, `MoveSnapshot` | |
| UI | `OpenWindow`/`CloseWindow` (Console or a plug-in), `CloseModalDialog`, `Identify` | harmless |
| Never from an agent | `DeleteSession`, `DeletePreset`, `DeleteSnapshot`, `DeleteFolder`, `DeleteIOMapPreset`, `AddDevice`/`RemoveDevice`, `ResetDanteNetwork`, `*test` (factory tests), `BeginSpeakerMeasurement` | destructive or factory |

### Engine protocol

None of this has been tested here yet. Three open-source projects document the protocol:
[fomoPhil/uad-console-mcp `docs/PROTOCOL.md`](https://github.com/fomoPhil/uad-console-mcp) (the
most complete), [raduvarga/UA-Midi-Control](https://github.com/raduvarga/UA-Midi-Control) (the
original Wireshark reverse-engineering, and the source of the UA Midi Control app) and
[jlmitch5/ApolloBot](https://github.com/jlmitch5/ApolloBot). The research note
[uad-midi-ai](../../docs/research/uad-midi-ai.md) covers controlling the DAW over MCU rather
than Console.

- ✅ The frame is `<verb> <path>[ <json-value>]\0`. The verbs are `get`, `set`, `subscribe`,
  `unsubscribe` and `post`. Unknown verbs are dropped silently. Replies carry no request id,
  so match them by `path`.
- ✅ Writes target `/value`, e.g. `set /devices/0/inputs/8/Name/value "UG 1"`. The reply echoes
  the new value. Use dB properties (`FaderLevel`, `Gain`), not the coarsely quantized
  `*Tapered` 0–1 versions. Booleans are JSON `true`/`false`.
- ✅ `subscribe <path>` pushes `{"path": ".../value", "data": x}` on every change. That gives
  live feedback, e.g. to notice Tim moving a fader in Console.
- ⚠️ The engine doesn't enforce `readonly` (uad-console-mcp: a `set` on `DeviceHwID` was
  accepted). The allow-list has to live in our client.
- ✅ Find the monitor output by the presence of `CRMonitorLevel`, not by index. Monitor
  controls are `Dim`, `Mute`, `Mono`, `AltMonitor`. Output routing to the main or a monitor
  mix is `outputs/N/MixInSource` = `"mon"` / `"cue"` (ApolloBot).
- ✅ Plugin `parameters/*` nodes appear only after a plugin loads. Poll for them.
- 🧪 A linked stereo pair is one strip at its left input; the right input reports `Active = false`.
  Console shows the pair's `StereoName` (default e.g. `ANALOG 5/6`), not `Name`, which keeps the
  mono label (2026-12-09).
- ❓ Several things are still unknown. How are the root commands invoked (probably with
  `post`, which is undocumented)? Does `set /Session/value "<name>"` load a session? Can the
  engine set cue mirrors, or do they live only in the `.ini`? What is the `propfilter` syntax?
  Which property sets the headphone level? None has been found.
- uad-console-mcp itself is an MCP server (22 tools, readonly / safe / full modes, writes
  throttled to 10/s, monitor capped at −6 dB). The options are to adopt it, or to crib its
  safety model into our own small client. Its readonly mode is a cheap first step.

### Console MIDI and shortcuts

Console takes MIDI for exactly two things, tap tempo (note or CC) and Plug-In Scene recall
(note or program change; scenes 1–128 = PC 0–127) ✅ ([MIDI Settings Panel](../manuals/controllers-interfaces/UAD-Console/36-midi-settings-panel.md)).
Faders, mutes and sends can't be controlled by MIDI. `MidiInputDevice` is currently empty 🧪;
candidates already present are `IAC Driver StreamDeck UAD`, `IAC Driver Bus 1` and
`Network Daw Control Session`.

The keyboard shortcuts are few, and they need Console focused ✅: Cmd+F10/F11/F12 monitor mute /
down / up (the Fn variant depends on the macOS function-key setting), ⌘I show/hide channels,
Shift+W floating windows, ⌘⌃←/→ switch device tab, ⇧⌘F full screen. The engine reaches
everything these do, so shortcuts are a fallback.

### Versions

The versions were read on 2026-12-04 with Console running: the apps from their bundles, and the
engine with one `get /` on TCP 4710. The app and engine-app versions are checks in
[uad-console.toml](uad-console.toml).

| Component | Version | Source |
|---|---|---|
| UAD Console app | 1.3.2 (build 1173) | `/Applications/Universal Audio/UAD Console.app`, bundle id `com.uaudio.console3` |
| UA Mixer Engine (the UAD software) | 11.9.0 | `/Library/Application Support/Universal Audio/Apollo/UA Mixer Engine.app` |
| UAD Meter & Control Panel | 11.9.0 | `/Applications/Universal Audio/` |
| Engine root `Version` property | 12.0.0 (matches neither app; not tracked) | live engine, also in the 2026-10-12 schema |
| Engine `ProtocolVersion` | 1.0.0 | live engine |

## Things to watch

- Use one connection to the engine, and throttle it. A burst of new connections crashed the
  engine and Console once ([inventory rules R15](../../docs/studio/inventory.md)). Reading
  files never touches the engine.
- The MIX switch sends the main mix to an output, and clearing it sends the cue's own mix.
  Either way, the mix is summed with any DAW output routed to the same hardware output ✅.
- "Cue Mirror to" overrides any DAW output on those outputs. While CUE 3 mirrors to x8 Line
  3-4, the DAW can't use outputs 3-4. Flex Routing follows the same rule ✅
  ([Output Flex Routing](../manuals/controllers-interfaces/UAD-Console/19-output-flex-routing.md)).
- The MONO switch affects only the cue's outputs. To hear a cue in mono on the main monitors,
  use Monitor Mono instead ✅.
- The x8's cue bus count is 2–4, and cues 3–4 are unavailable at 176.4 and 192 kHz ✅
  ([Hardware Settings](../manuals/controllers-interfaces/UAD-Console/33-hardware-settings-panel.md)).
- Cues and virtual channels share the driver's I/O channel budget. The I/O Matrix "Custom"
  modes allow up to 4 cues or up to 8 virtual channels ✅
  ([I/O Matrix](../manuals/controllers-interfaces/UAD-Console/34-i-o-matrix-settings-panel.md)),
  so the limit is driver channels, not DSP 🔶.
- Setting the alt monitor count to 2 would clash with the wedge. On the x8, Alt 2 is fixed to
  line outputs 3-4 ✅, and the wedge is on output 3 through the CUE 3 mirror. The alt count is
  0 now 🏷. An ALT count of 1 takes Line 1-2, and a count of 2 takes Line 1-4, overriding other
  assignments.
- Loading a session replaces the whole mix. Logic's Console Recall plugin can load a session
  too, and on 2026-10-11 a Recall load cleared CUE 3's mirror 🧪 (see
  [Logic Pro setup](logic-pro.md), Console Recall). After opening a project with Recall, check
  the monitor mixes before playing.
- Loading an I/O preset is a configuration change that ripples into every DAW project: close
  the DAW first, and check the project's I/O afterwards.
- A session file marks fewer channels hidden than Console shows. For `Default-20261011`, the
  live engine reported 13 visible strips, while the file marks 40 channels not hidden. The root
  flags `kPropHiddenChannelsInSession` and `kPropChannelNamesInSession` 🔶 decide whether
  hidden state and names load with the session.
- The per-cue mono setting is missing from both the ini and the session file.
- Digital Mirror is a different feature from Cue Mirror: it copies the main monitor outputs to
  S/PDIF ✅ ([LUNA manual](../manuals/plugins/LUNA-3.0-Manual.md#L10509)).

## Open questions

- ❓ Is `Presets/Plug-Ins/` shared with LUNA and with UAD plugins in Logic? It's UA's shared
  preset folder, so 🔶 probably.
- ❓ Which sessions besides `Default-20261011` are still in use (Tracking, VoiceOver, Playalong,
  Live Acoustic…)?
- ❓ Is anything plugged into the x8's front HP 1/2 jacks or the alt monitor outputs? (from
  inventory question [I19])
- ❓ Is the PSM300 set to stereo or to mono (mixed) mode? (from [I24])
- ❓ Which mic is each preamp preset for (k67, K47, Ribbon, SM71)?
- ❓ What else hides a channel, besides `ChannelHidden`?
- ❓ Where does the per-cue mono setting persist, and does it survive a session load or a
  restart?
- ❓ Does the Console app's plan name `uad-console-nightly` mean a pre-release build channel?
  Console's About box should say.
