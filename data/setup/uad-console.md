---
unit: uad-console
apps: ["UAD Console"]
tags: [console, uad, apollo, cue, monitor-mix, ua]
---

# UAD Console setup

This is Tim's setup of UAD Console, the mixer app for the two Apollos (x8 and Twin X): monitor
mixes, inputs, Unison preamps and inserts. It is the starting point for an agent working with
Console's live state, its sessions and its presets.

- **Unit:** `uad-console` ([inventory](../inventory/software.toml)), UAD Console app 1.3.2 on the Mac Studio, with UAD software 11.9.0 (see §6)
- **Product:** Universal Audio UAD Console. Manual: the [UAD Console mirror](../manuals/controllers-interfaces/UAD-Console/INDEX.md)
- **Controls:** Apollo x8 (engine device 0) and Apollo Twin X (device 1)
- **Control paths:** [agents/control.md §2](../../agents/control.md#2-uad-console): the UA Mixer Engine (TCP 4710), Console MIDI, shortcuts, files
- **Agents:** [agents/console/](../../agents/console/README.md): `ua_snapshot.py` (live state), `ua_schema.py` (the engine's schema), `ua_files.py` (saved files)
- **Pairs with:** [Logic Pro](logic-pro.md) (main out into the Twin X virtual inputs; Console Recall plugin), SoundID Reference (runs inside Console), UA Midi Control and the Stream Deck (MIDI into Console)

Claims are marked: ✅ documented · 👁 observed in Tim's files · 🔶 inferred · 🧪 tested (with
date) · ❓ to test.

## 1. Where Console's state lives (👁 2026-12-04)

Console's state sits at three levels, and each is stored in a different place. A change at a
higher level is more disruptive.

| Level | What it holds | Where | How to read it |
|---|---|---|---|
| Configuration | Cue bus count, cue mirrors, sample rate, clock, buffer, alt monitors, the I/O Matrix | `~/Library/Preferences/Universal Audio/UA Mixer Engine.ini` (XML); I/O presets in `IOPresets/*.uadio` | Read the ini file; `ua_files.py io-presets` |
| Session | Channel names, faders, sends, Unison preamps, inserts, Plug-In Scenes | `Sessions/*.uadmix` (XML) | `ua_files.py sessions` / `session NAME` |
| Live | What the mixer is doing now, unsaved changes included | The UA Mixer Engine | `ua_snapshot.py` (one connection, throttled, with Tim's go-ahead) |

The folders below are in `~/Documents/Universal Audio/`:

| Folder | Holds | Count on 2026-12-04 |
|---|---|---|
| `Sessions/` | Console sessions (`.uadmix`) | 32, from 2020 to 2026-10-11 |
| `IOPresets/` | I/O Matrix presets (`.uadio`) | 18: 4 of Tim's, 14 factory (installed 2026-09-09) |
| `Presets/Plug-Ins/<plugin id>/` | UAD plugin presets (`.json`: name, plugin id, state) | 20 presets on 10 plugins |
| `Presets/session/` | LUNA templates (`.lunatemplate`) | 6. These belong to LUNA, not Console |
| `Favorites/` | Plugin favourites | 1 |
| `Node Presets/`, `Volt Sessions/` | | empty |

🔶 `Presets/Plug-Ins/` is UA's shared preset folder, so the same presets probably appear in LUNA
and in UAD plugins elsewhere. ❓ to check.

Cue mirrors are global. They're kept in the ini file, not in sessions ✅
([inventory first pass §3.1](../../docs/studio/inventory-first-pass.md#31-live-snapshot-of-ua-console-io-2026-10-11)).

## 2. Sessions

The studio default is the session `Default-20261011`, saved on 2026-10-11 with the default
monitoring setup (desk headphones, wedge and in-ears in
[scenarios.toml](../inventory/scenarios.toml)). The full list, with each session's devices,
channels and plugins, comes from `uv run agents/console/ua_files.py sessions`.

In `Default-20261011` the channels with a Unison preamp or insert are (👁 2026-12-04, from
`ua_files.py session Default-20261011`):

| Device | Channel | Plugins |
|---|---|---|
| Apollo x8 | A1 Mic Dyn | Manley VOXBOX (Unison); UA 1176 Rev A (off) |
| Apollo x8 | A3 Mic Cond. | Neve Preamp (Unison); UA 1176 Rev A (off) |
| Apollo x8 | A4 Mic | API Vision Channel Strip (Unison) |
| Apollo Twin X | B2 Guit Dir | Manley VOXBOX (Unison) |

Loading a session replaces the whole mix. Logic's Console Recall plugin can load a session too,
and on 2026-10-11 a Recall load cleared CUE 3's mirror 🧪 (see
[Logic Pro setup](logic-pro.md), Console Recall). After opening a project with Recall, check
the monitor mixes before playing.

## 3. I/O presets

The live I/O Matrix is **Default**, with no preset loaded (🧪 2026-10-11). Tim's four presets,
compared with Default in the
[inventory first pass §3.1](../../docs/studio/inventory-first-pass.md#31-live-snapshot-of-ua-console-io-2026-10-11):

| Preset | Saved | What it changes | Use 🔶 |
|---|---|---|---|
| `Preset 1` | 2023-04-03 | Driver inputs 5–6 renamed UAD OX1 / UAD OX2 | Names in the DAW's I/O labels |
| `Stream` | 2023-08-13 | Driver inputs 1–2 = MON L/R (the main mix) | Streaming apps that record the first two inputs |
| `Screencapture` | 2024-12-08 | Driver inputs 1–2 = AUX 2 L/R | Screen recording with its own aux mix |
| `Reset?` | 2024-11-22 | An older order, without CUE 4 | Probably a backup |

An I/O preset changes which Apollo channels Logic sees on each input and output. Loading one
is a configuration change that ripples into every DAW project: close the DAW first, and check
the project's I/O afterwards.

## 4. Plugin presets

Tim's UAD plugin presets (👁 2026-12-04, from `ua_files.py plugin-presets`):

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
A1). ❓ Which mic each is for.

## 5. Things to watch

- Use one connection to the engine, and throttle it. A burst of new connections crashed the
  engine and Console once
  ([inventory rules R15](../../docs/studio/inventory.md)). Reading files never touches the engine.
- A session file marks fewer channels hidden than Console shows. For `Default-20261011`, the
  live engine reported 13 visible strips, while the file marks 40 channels not hidden. The root
  flags `kPropHiddenChannelsInSession` and `kPropChannelNamesInSession` 🔶 decide whether hidden
  state and names load with the session. ❓ What else hides a channel.
- The per-cue mono setting isn't in the ini or the session file. ❓ Where it persists.

## 6. Versions

The version to track is the Console app's, 1.3.2, because Console is what Tim and the agents
control. The other numbers are recorded for reference. They were read on 2026-12-04 with
Console running: the apps from their bundles, and the engine with one `get /` on TCP 4710.

| Component | Version | Source |
|---|---|---|
| UAD Console app | 1.3.2 (build 1173) | `/Applications/Universal Audio/UAD Console.app`, bundle id `com.uaudio.console3` |
| UA Mixer Engine (the UAD software) | 11.9.0 | `/Library/Application Support/Universal Audio/Apollo/UA Mixer Engine.app` |
| UAD Meter & Control Panel | 11.9.0 | `/Applications/Universal Audio/` |
| Engine root `Version` property | 12.0.0 (matches neither app; not tracked) | live engine, also in the 2026-10-12 schema |
| Engine `ProtocolVersion` | 1.0.0 | live engine |

The Console app's bundle also names its plan as `uad-console-nightly`. 🔶 That may mean a
pre-release build channel. ❓ to check in Console's About box.

## 7. Open questions

- ❓ Is `Presets/Plug-Ins/` shared with LUNA and with UAD plugins in Logic?
- ❓ Which sessions besides `Default-20261011` are still in use (Tracking, VoiceOver, Playalong,
  Live Acoustic…)?
