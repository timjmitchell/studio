# Studio preferences

> 🚧 This is a first draft (2026-12-07). It gathers preferences that were spread across the setup
> docs, CLAUDE.md and agents' memory notes, and Tim is editing it.

This page lists how Tim likes to work in the studio across the studio's devices. The preferences reflect a goal to achieve a musical outcome. This repo's goal is to turn the whole studio into an application surface for agents, so if we follow this application analogy, these are our "preferences" (or settings). The preferences describe relationships and workflows, and points to the device-specific mechanisms required to execute the preference in each device's [user note](../../data/user-notes/README.md). Agents can also access a vocabulary for our studio gear in [device catalogs](../ontology/device-catalogs.md). This vocabulary helps disambiguate concepts that are shared across many devices that may use different or even contradictory terms.

Each preference names its goal, the devices it ties together, and where its mechanics are. A ❓
marks a mechanic nobody has pointed at yet.

## Music

Music preferences include anything related to composition and performance of music that is abstracted from the gear and studio techniques. Music is expressed as "song" datasets within "projects" (artist). The attributes of a song are the song data

1. 
2. The song's key is the concert key, which reflects how it sounds, as this defines the frequencies of the notes. Each instrument can have its own written key, which will match the concert key in how it sounds, because the instrument is tuned to achieve this. For example, a song's concert key can be in Gm, but when played on a guitar in standard tuning with a capo on the 3rd fret (+3 semi-tones), the written key is Em. Digital keyboards can be transposed to the same effect.
    - The goal is one key per version of a song, as one reason for a different version is to try a different key. 
    - The key data and its resulting chord and scale data ties together the song doc, notation files like Guitar Pro or chord charts, as well as files for studio devices like Logic, SD3, Scaler, etc.
    - The mechanics are the song doc's `key` field ([music/README.md](../../music/README.md)) and
      the adaptations in each song doc.
    - There may be versions of the song where a different concert key is used, and this would also impact any instrument written keys.
2. The song doc is the canonical

## Studio

### Song data in devices

The following describes preferences for how song data is converted into device functionality in order to play and record music based on the abstract data.

1. Timelines accross devices
    -  
    - It ties together Logic, Scaler (Main Track `start_bar`), the markers, and MIDI files
      prepared for import.
    - The mechanics are each Logic project's tempo map and markers, and Scaler's `start_bar`
      ([scaler-3.md](../../data/user-notes/scaler-3.md)). Car is the worked example
      ([car.md](../../music/one-man-band/car/car.md)).



4. Scaler stays in the song's concert key, and any transposing happens in Scaler.
    - The goal is that the instruments Scaler plays never need their own transpose (Tim,
      2026-12-06).
    - It ties together Scaler 3 and the instruments on its track (EZkeys, Kontakt, Logic's own).
    - The mechanics are Scaler's Global Controls Semi and presets written by
      `agents/scaler/scaler3.py` without `--capo`.
5. EZkeys gets the song's chords, and grooves are dragged onto them.
    - The goal is grooves that follow the song's harmony: the chords are the shell, and a
      groove replaces the placeholder block chords (Tim, 2026-12-05).
    - It ties together the song doc's chords and EZkeys' Song Track.
    - The mechanics are in [ezkeys-2.md](../../data/user-notes/ezkeys-2.md) §3.

## Sessions and tracks

1. Tracks always go in the order drums, bass, guitars, keys and other, vocals.
    - The goal is the same layout in every session and file, so nothing has to be hunted for
      (Tim, 2026-12-04). Several guitars stay together, and choir, synths, pads and organ go
      under keys and other. A Song guide track (Scaler with the sections and chords) sits above
      the drums (Tim, 2026-12-05).
    - It ties together Logic, Live and every MIDI file prepared for a DAW.
    - The mechanics are the midi-import template in
      `~/Music/Audio Music Apps/Project Templates/` and the track-chunk order in prepared MIDI
      files (Logic keeps the file's order on open, 🧪 2026-12-04).
2. Converted drum MIDI plays one kit, "Yamaha for midi", with toms on 47, 45 and 43 and crashes on
   49 and 57.
    - The goal is that General MIDI drum parts from Guitar Pro or anywhere else play right with
      no per-song mapping (Tim, 2026-12-05).
    - It ties together SD3, the midi-import template and drum MIDI from outside.
    - The mechanics are the SD3 user kit preset "Yamaha for midi",
      `agents/sd3/midi-maps/yamaha-for-midi.toml` and `uv run agents/sd3/sd3.py remap-mid`.
3. SD3 follows Logic's tempo, so nothing written into SD3 carries a tempo.
    - The goal is one tempo map per song, in the DAW.
    - The mechanics are in [superior-drummer-3.md](../../data/user-notes/superior-drummer-3.md),
      Decisions.

## Monitoring

The listening and recording setups, each with Tim's preferred routing, are listed under
[Setups](#setups).

1. Console's main mix is the DAW plus the live inputs.
    - The goal is to balance playback against everything played or sung in one place (Tim,
      2026-10-11).
    - It ties together Logic and UAD Console: Logic's main output goes to Twin X VIRTUAL 1/2.
    - The mechanics are Logic's output (Output 1-2 to the Universal Audio Thunderbolt device),
      the Console session `Default-20261011`, and ❓ the I/O preset in use.
2. When a performer needs "more me, more drums", the DAW sends submixes to their own virtual
   channels.
    - The goal is a monitor mix per performer that Console can balance against the live
      inputs.
    - It ties together Logic's buses and the x8's VIRTUAL 3/4.
    - The mechanics are set up per session ([uad-console.md](../../data/user-notes/uad-console.md),
      "DAW playback in a monitor mix").
3. Three monitor mixes are active, and they mirror to the x8's rear line outputs.
    - The goal is a Console without unused cues, with all the wiring at the back and the x8's
      front headphone jacks free for a second pair with a different mix.
    - It ties together UAD Console, the x8 and the in-ears, headphones and wedge.
    - The mechanics are `CueBusCount` and `CueOutputDestinations` in
      `~/Library/Preferences/Universal Audio/UA Mixer Engine.ini`.
4. Console channel labels follow the form `A#` or `B#` plus the source, such as `A5 OX 1`.
    - The goal is a wiring map an agent can read live from Console and check against the
      inventory.
    - It ties together UAD Console and the [inventory](../../data/inventory/README.md)'s
      connections.
    - The mechanics are the channel names saved in each Console session.

## Setups

Each setup is a goal (who listens or records, on what, hearing what) plus Tim's preferred way to
get there. The gear could do each one several ways, and only the preferred one is written here. These
were `data/inventory/scenarios.toml` until 2026-12-07. Ports are written `unit:port`, as in the
[inventory](../../data/inventory/README.md). Setups 1 to 3 make up the studio's default
monitoring, so live state that differs from them is drift from the default.

1. Tim tracks or mixes at the desk on headphones, hearing the main mix.
    - He listens on the MDR-7506 (`mdr-7506:plug`).
    - UA cue 1 (the Twin X's "HP") has MIX lit, so it carries the main mix.
    - Logic's main output goes to the Twin X's VIRTUAL 1/2 (`logic-pro:main-out` to
      `apollo-twin-x:virtual-1/2`).
    - It's part of the studio's default setup (Tim, 2026-10-11), and it matched the UA engine on
      2026-10-11.
2. Tim rehearses, or sings vocal ideas, to the floor wedge, hearing his own mono blend.
    - He listens on the Turbosound wedge (`turbosound-wedge:in`).
    - UA CUE 3 is its own blend with MONO lit, so one speaker gets everything.
    - CUE 3 mirrors to Line 3-4, which feeds `apollo-x8:line-out-3`.
    - It's part of the default setup (Tim, 2026-10-11), and it was 🧪 tested at 23:15 that day.
    - At 23:34, opening arbitrary-overlord with Console Recall on cleared CUE 3's mirror and mono,
      so it wasn't routed after that. To restore it, set CUE 3's mirror to Line 3-4 and turn MONO
      on ([logic-pro.md](../../data/user-notes/logic-pro.md) §4.1, Recall test).
    - The CUE 3 blend at 22:05 was A1 Mic Dyn −18.2 dB and B1 PdlBrd −41.6 dB.
3. Tim records or rehearses on in-ears, hearing his own stereo blend.
    - He listens on the PSM300 pack (`psm300-pack:rf`).
    - UA CUE 2 is its own blend, in stereo.
    - CUE 2 mirrors to Line 7-8, which feeds `apollo-x8:line-out-7/8` and then the PSM300
      transmitter.
    - It's part of the default setup (Tim, 2026-10-11). 🧪 Tim set it in Console by 23:08, it was
      read back from the engine, and the signal was heard on the in-ears. The Console session
      `Default-20261011` was saved then. Cue mirrors are global, so the session doesn't hold them.
    - Cue buses are shared across both Apollos ✅ (UAD Console manual, multi-unit cascading), so
      the Twin X calls CUE 2 "LINE 3/4", and its sends to "LINE 3-4" are sends to CUE 2.
    - The CUE 2 blend at 22:05 was A1 Mic Dyn −0.3, A5 OX 1 0, A6 OX2 −9.7, x8 VIRTUAL 3 0 (the
      spare DAW return), B2 −4.4 (a stale label), Twin X VIRTUAL 1 (Logic's main output) −8.6 and
      A2 −52 dB.
    - The Twin X's LINE 3/4 outputs also carry CUE 2, but nothing is cabled to them (Tim,
      2026-10-11).
4. A second person on headphones gets their own blend. This setup is inferred 🔶, not tested.
    - They listen on the x8's front HP 2 jack (`apollo-x8:hp-2`), fed by UA CUE 2.
    - This conflicts with the in-ears: since 2026-10-11 CUE 2 is Tim's in-ears mix, so a guest on
      HP 2 would hear it. ❓ A guest would need CUE 4 (inactive now) or a shared mix.
5. Tim tracks on headphones with more of one element, such as the drums.
    - He listens on the MDR-7506, to a monitor mix with a submix on its own fader.
    - A Logic bus, such as a drum submix, goes to the x8's VIRTUAL 3/4 (`logic-pro:bus-out` to
      `apollo-x8:virtual-3/4`), and the monitor mix balances it against VIRTUAL 1/2 and the live
      inputs.
    - VIRTUAL 3/4 is kept active as a spare DAW return for this, with nothing routed to it by
      default (Tim, 2026-10-11). Console already sends VIRTUAL 3 to CUE 2 at 0 dB (2026-10-11), so
      a routed submix shows up in CUE 2.
6. Tim records guitar as the processed tone plus a clean DI on its own track.
    - The goal is a backup: the DI can be reamped later, or used live as the MIDI Guitar 3 or
      synth input.
    - The processed path is an ES-8 patch: OUT 1/L, the KHE, the selected amp, then the OX
      (attenuator and emulation) into x8 inputs 5/6. ❓ OUT 2/R (loop 6 only, the TONEX) can be
      added, and where it goes isn't decided.
    - The clean path is the ES-8's TUNER output, which bypasses all loops, then the Peterson
      (unmuted), the JHS Clover and snake 4 into x8 input 4.
    - Tim hears it through the Princeton's speaker (`princeton-speaker:in`), or on headphones or
      speakers through Console.

## Guitar rig

1. Every footswitch ASSIGN on the ES-8 has a matching CC ASSIGN with the same targets.
    - The goal is that any loop a footswitch makes optional can also be switched from Logic,
      with the LED still showing its state (Tim, 2026-12-05).
    - It ties together the ES-8 and Logic (an External MIDI track to the UM-ONE, channel 1).
    - The mechanics are the ASSIGNs in the ES-8's patches
      ([boss-es-8.md](../../data/user-notes/boss-es-8.md)).

## Agents acting on the studio

1. Everything is read-only until Tim says go, and every write gets a dry run and a read-back.
    - The goal is a studio that never changes behind Tim's back, with every change undoable.
    - The rule is in [CLAUDE.md](../../CLAUDE.md).
2. An agent drives Logic with key commands, after checking focus, and uses menus only when it
   can't.
    - The goal is to work the way Tim works, which is also quicker (Tim, 2026-12-05).
    - The mechanics are in [logic-pro.md](../../data/user-notes/logic-pro.md) §3 and §6.

## Open questions

- ❓ Should the device-level choices in the user notes' Decisions sections, such as keeping SD3's
  `.sd3p` as the master copy, move here when they serve a studio goal, or stay with the device?
- ❓ Which Console I/O preset goes with the default session?
- ❓ Should this page become TOML once agents need to query it?
