# Gear vocabulary

> 🚧 This is a draft for Tim to edit (2026-12-09). An agent bootstrapped it from the inventory's
> `kind` values and the roles in the [studio overview](../studio/overview.md). Nothing uses it
> yet.

This page is the start of Tim's controlled vocabulary for kinds of gear. Each kind below has its
own heading, a one-sentence definition, its other names, the inventory `kind` values it replaces
and the units it covers today. Once Tim has edited it, it becomes a SKOS-XL-shaped TOML file: each
label carries its source (Tim, a developer or a published taxonomy), and the inventory's `kind`
field holds a kind's id instead of free text.

The units under each kind are examples, taken from the inventory's current `kind` values. Many of
them need rethinking, and the inventory will be gone through unit by unit once this page is
settled.

## Units with more than one kind

- A unit can carry several kinds, so the inventory field becomes a list, such as
  `kinds = ["instrument", "controller"]` for the Roland FP-30X, which also sends MIDI over USB.
  The TD-17, the GM-800 and the Apollo x8 are other examples.
- The first kind is the one Tim would call the unit by, so an agent reads the FP-30X as "the
  piano" unless the task says otherwise.
- The technical details of each kind sit on the unit, not on the kind. The FP-30X's MIDI and USB
  ports are in the inventory, and what it sends is in its catalog and setup doc. The `controller`
  kind tells an agent those details exist.
- The task picks which kind matters. "Play the piano part on the FP-30X" uses it as an
  instrument, and "drive Scaler from the FP-30X" uses it as a controller. The role a unit plays in
  one session belongs to that session, not to the inventory.

Published taxonomies are matches, the same way concepts map today. The ones worth checking are
Wikidata's classes, the Studio Ontology's device classes, the AU and VST3 plug-in types (read
from the bundles), an audio effect classification, and Hornbostel–Sachs for physical
instruments. A ❓ next to a match means nobody has looked it up yet.

## Hardware

### Computer
<!--  the term "System" should be added and it will be a general term we use to describe everything accessible from the computer and generally accessible to agents - whether that's through a USB bus, driver, application, settings files, etc.  Perhaps its a rig of the computer, monitor displays, storage, digital audio interface, and all software and digital files -->

- A computer runs the studio's software, with its storage, hubs, displays and licence keys.
- Other names: Mac, Mac Studio, Desktop, machine
- Replaces: `computer`, `display`, `hub`, `license-key`
- Units: mac-studio, samsung-lc34g55t, anker-dock, ilok 

### Storage

- Storage is a drive that contains files holds projects, recordings and backups.
- Other names: drive, RAID, hard drive
- Replaces: `storage`
- Units: samsung-x5, thunderbay-raid, samsung T9, Lacie2TB

### Digital Audio interface

- An audio interface converts analog audio into digital and back. It connects the computer to any instrument that makes analog sound and any monitoring device that plays back analog sound.
- Other names: interface, Apollo, x8, Twinx, ua
- Replaces: `interface`, `dsp-accelerator`, `midi-interface`
- Units: apollo-x8, apollo-twin-x, uad2-satellite, irig-hd-x, 
- The UAD-2 Satellite adds DSP and has no audio I/O, but its part of the overall interface system. and the UM-ONE carries only MIDI. Both may be
  better as their own kinds ❓.

### Microphone

- A microphone turns analog sound, like a human voice or a drum hit, into an analog electrical signal.
- Other names: mic
- Replaces: `condenser-microphone`, `dynamic-microphone`
- Units: roswell-k67x, shure-sm58, shure-SM7B

### Instrument

- An instrument is something a human plays to make sound: a guitar, a keyboard, drums, tambourine. It can output analog sound or digital like midi or both.
- Other names: (other names in each kind)
- Replaces: `physical-instrument`, `guitar-synth`, `b-bender`, `magnetic-pickup`, `divided-pickup`
- Units: guitars, roland-fp-30x,  <!-- some of the stuff listed here i don't have yet and anything like a pickup or a bridge is part of a guitar - they are parts - we will inventory guitars at some point, but not critical right now  -->
- The B-bender and pickups are parts of a guitar. They may be better as parts than as units ❓.

### Amp

- An amp makes an analog audio signal louder and can color the sound intentionally.
- Other names: amplifier, head, combo , amp modeller, guitar amp
- Replaces: `amplifier`, `speaker-cabinet`, `amp-simulation`
- Units: fender-bassman-1965, hiwatt-dr103-1973, dr-z-maz-18-jr, orange-or15,
  fender-princeton-reverb-ii-1981, princeton-speaker, ox-amp-top-box, ik-tonex-pedal

### Preamp

- A preamp is a

### Pedal

- A pedal is an effects unit on the floor that processes a signal: drive, delay, reverb,
  modulation, pitch, looping, tuning or vocal effects.
- Other names: effect, stompbox, effects unit, vocal processor
- Replaces: `effect-device`, `tuner`, `?` (the MOD5 device)
- Units: boss-ve-500, boss-dd-200, boss-ce-2w, boss-rc-1, boss-sy-1, headrush-looperboard,
  strymon-flint-v2, chase-bliss-mood, meteore-reverb, source-audio-vertigo,
  catalinbread-naga-viper, vertex-boost-mkii, dunlop-cry-baby-535q, pinwheel-rev-b,
  tc-electronic-pedal, peterson-strobostomp-hd, mod5-device
- The overview calls the VE-500 a vocal processor. It could be its own kind or stay a pedal ❓.

### Switcher
<!-- ES-8 is also a controller -->
- A switcher routes a signal through a choice of loops, amps or cabinets.
- Other names: loop switcher, amp switcher
- Replaces: `switcher`
- Units: boss-es-8, khe-acs-4x4, weber-impedance-switcher

### Signal adapter

- A signal adapter changes a signal's level, impedance or path so two pieces of gear can connect:
  DI boxes, reamp and effects-loop interfaces, preamps and snakes.
- Other names: DI, reamp box, snake
- Replaces: `di-box`, `effects-interface`, `preamp`, `snake`
- Units: jhs-clover, di-box-piano, radial-extc-stereo, nux-optima-air, gator-snake
- The name is a placeholder ❓.

### Controller

- A controller sends MIDI or other commands to software or gear: keyboards, pad controllers, foot
  controllers and button decks.
- Other names: MIDI controller, keyboard controller, Stream Deck
- Replaces: `controller`
- Units: launchkey-mini-mk4, akai-mpk249, elgato-stream-deck, roland-um-one, Boss ES-8

### Monitoring

- Monitoring is what someone listens on: studio speakers, the wedge, headphones and in-ears.
- Other names: speakers, monitors, wedge, cans, in-ears, IEMs
- Replaces: `studio-monitor`, `pa-speaker`, `headphones`, `iem-transmitter`, `in-ear-monitor`
- Units: hr824-pair, turbosound-wedge, mdr-7506, psm300-tx, psm300-pack
- Bare "monitor" means the main mix in this repo, so the label needs care ❓.

### Pedalboard

- A pedalboard is the collection of devices that make up the interface from instruments, primarily guitar and bass, to both amps and speakers and the digital interface and computer.
- Other names: board, pedals
- Replaces: `pedalboard`
- Units: pedalboard
- A pedalboard is a group of units, so it may be a rig rather than a kind ❓.<!-- yes it is a collection... the Es-8, many pedals, power supplies, several audio inputs and outputs -->

## Software

### DAW

- A DAW records, edits, arranges and mixes music on tracks against a timeline.
- Other names: digital audio workstation
- Replaces: `daw`
- Units: logic-pro, ableton-live, luna, garageband

within a daw, there are some concepts that are important that are typically related to the UI but have strong conceptual meaning

Edit view: Edit view is like looking at the "analog tape" where every track is a a horizontal rectable that follows along the timeline

Mix View: A "mix" view (mix window, mix screen, etc.) will mean that software is emulating a mixing console with channels (channel strips) stacked horizontally and the signal flow will align more or less in a top to bottom direction of the channel. Channels have a direct relationship to the tracks in the "Edit" view in that each channel can be part of the signal chain of any track

concepts that come out of this: fader, pre-amp, inserts, sends, aux channel, VCA, sub group, summing, master channel / master fader, pre-fader, post-fader, inputs, outputs, monitor, control room, mute, pan, solo 

UAD Console is really just another mixer view that's tied to the Digital Audio INterface more than the DAW, but it works with a DAW  -in an analog studio analogy, the UAD Console is like a combination of outboard preamps or the preamp section of a console and the "monitor"  section of the console and the return/ master section of the console

### Mixer app

- A mixer app controls an interface's built-in mixer: inputs, monitor mixes and routing.
- Other names: Console
- Replaces: `mixer-app`, `system-audio`
- Units: uad-console, macos-audio
- macOS audio is the system's sound output, which reaches Console through virtual channels. It
  may be better as its own kind ❓.

### Plug-in instrument

- A plug-in instrument makes sound from MIDI inside a host.
- Other names: virtual instrument, VI, software instrument
- Replaces: `software-instrument`
- Units: superior-drummer-3, ezkeys-2
- Matches: AU type `aumu` 🏷

### Plug-in effect

- A plug-in effect processes audio inside a host.
- Other names: plug-in, effect
- Replaces: `software-effect`, `monitor-correction`
- Units: soundtoys-crystallizer, soundid-reference
- Matches: AU type `aufx` 🏷

### Composition tool

- A composition tool helps write music, such as chords, progressions and arrangements, and sends
  it as MIDI.
- Other names: chord tool
- Replaces: `composition-tool`, `audio-to-midi`
- Units: scaler-3, scaler-2, midi-guitar-3
- MIDI Guitar 3 turns guitar audio into MIDI, which may be its own kind ❓.

### Editor app

- An editor app sets up one piece of hardware from the computer: its patches, presets and
  settings.
- Other names: editor, librarian
- Replaces: `editor`
- Units: novation-components, ua-midi-control, stream-deck-app, ve-500-editor, es-8-editor,
  tonex-software, ox-app, neuro-desktop, toneprint-app, mod5-app

### Other apps

- These apps do one job each and don't fit a kind above yet.
- Replaces: `notation` (guitar-pro-8), `audio-editor` (melodyne-5), `video-editor`
  (davinci-resolve, final-cut-pro), `practice-tool` (practice-apps), `setlist-software`
  (ableset), `utility` (softraid)
- Each can become its own kind when a workflow needs it ❓.

## Functions

The inventory also gives most units a list of `functions`. They're classifications too, so they
would move here or be dropped.

- process (24 units)
- control (21)
- route (11)
- transduce (9)
- convert (9)
- host (9)
- mix (6)
- generate (5)
- record (5)
- play (5)
- store (3)
- measure (2)

## What stays in the inventory

The inventory keeps facts: ids, names, the developer, model and version, ports with the
developer's labels, connections, places, what a unit runs on, and pointers to its setup doc,
catalog and manual. A few fixed values stay too, because `inventory.py` uses them to check wiring
and trace signal. They belong to the inventory's schema.

- A port's `direction`: in or out.
- A port's `signal`: audio, MIDI, data or video.
- A port's or connection's `medium`: physical, virtual or RF.
- A connection's `confidence`: declared, console-label, observed or inferred.
- A unit's `status`: owned, planned or retired.

## Open questions

- ❓ Is a kind about what a unit is, whatever its format? SD3 runs both standalone and as a
  plug-in, and the format is a fact the probe reads.
- ❓ Should `functions` move here, or be dropped?
- ❓ Should kinds have narrower kinds (amp → head, cabinet, modeller), or stay one level for now?
