# Studio device architecture

> 🚧 This is a draft (2026-12-10). It sets down Tim's framing of the studio as an agentic
> application, takes stock of what the repo already has for each part, and lists what is missing
> or needs refinement. The worked example throughout is the Elgato Stream Deck → UAD Console
> bridge built on 2026-12-09.
>
> This doc covers the devices only: how the studio integrates them, configures them and acts on
> them. The device's technical terms are facts of the device, and they belong here. The common
> vocabulary above them is set aside: the published ontologies we map to, the music and studio
> terms people say, how the agent personas communicate, and our own controlled vocabulary. The
> [studio vocabulary](studio-vocabulary.md) doc takes those up. Where this doc touches the common
> vocabulary, it marks it as needed and stops there.

This repo treats the studio as an application whose users are Tim and the agents that work with
him. Like any well-architected application that supports devices, it separates three layers. The
**integrations** say what the studio can do with each device. The **configuration** holds the
choices Tim has made. The **runtime** is where skills and agents do the work. In an ordinary
application, developers ship the integrations and users only configure them. Here, agents and Tim
discover, build and maintain the integrations and the configuration as they go, so the runtime
covers development as well as execution. A shared vocabulary is what will let an agent reason
from what Tim wants to what the devices can do, and record what it learns for the next agent.
That vocabulary is needed, and the [studio vocabulary](studio-vocabulary.md) doc covers it.

## 1. The three layers

| Layer | What it is | Changes when | True for |
|---|---|---|---|
| Integration | The capabilities the studio has with a device. It states what can be read, written and monitored, and through which surface. Its facts are proven, and they depend on the version, the permissions and any constraints | A device or its software changes, or discovery finds something new | Any studio running that device at that version |
| Configuration | Tim's preferences, settings and presets. They record the outcome Tim wants from a combination of devices, and how their integration capabilities are used to achieve it | Tim wants something different | Tim's studio only |
| Runtime | Skills and agents that work on the current state of the other two layers. They carry out studio work and automation, helping Tim write, perform and record music. They also build new capabilities when needed. For example, an agent could translate any drum MIDI file to SD3's instrument mapping | Every time a skill is used | The current state, which is measured, not stored. When the work builds a new capability, the result is stored in the integration or configuration layer, and it must not break what already works |

## 2. Integration

An integration declares what the studio can do with a single device. Its content is facts in a standard
shape, each tied to evidence. Each capability names its surface, whether it reads, writes or
monitors, its proof, the date it was seen and the version it is true for. The
capabilities are the toolbox agents work with, and they need updating as the studio changes. For example, a
software update can add or break a capability, a new device adds a new integration surface, or permissions may need updating.

This application is agentic in its discovery as well as execution. This means that the creation and updating of integration data is a core feature. Agents and Tim will discover
them roughly by these steps (this is an assumption and further development will validate or change):

1. Acquire the device developer's manual/ documentation and convert it to data shapes that are context friendly for agents ([data/manuals/](../../data/manuals/)).
2. Build vocabulary datasets of the device's key entities (nouns) in the developer's words, and map them to the studio's
   concepts ([device-catalogs.md](../ontology/device-catalogs.md),
   [concepts.toml](../ontology/concepts.toml)), so that agents have a well-formatted ontology surface to interpret studio terminology across devices, but also the more abstract musical terminology that studios are created to act on. It is an open question whether we capture only entity nouns, or capabilities as well. For example, a catalog could list "global settings", or also "change global settings". Probably just the entities. This step is needed, but how it works is left to the [studio vocabulary](studio-vocabulary.md) doc.
3. Probe and document what an agent can do with the device infrastructure. This means reading the app's files, preferences, logs, events, ports, and any protocol it speaks. It means testing what can be written and changed or controlled in realtime. As part of the integration capabilities, we should develop some preferred methods across devices so that we aren't re-inventing methodology over and over again. For example, we may find that user presets and templates are a good way to store our integration surface and preferences, or we may find that some actions are better done "offline", writing to device files before the device is launched.
4. Prove each capability by test, record the result with its version, and note the constraints
   found on the way. Constraints are part of the integration dataset. For example, the
Stream Deck MIDI plugin 4.4 hangs if it gets Mackie feedback, or the UA Mixer Engine names a linked stereo pair by
`StereoName`, not `Name`.

Each integration places the technology a device uses in a hierarchy that runs from the most
generic level to the most specific. A fact sits at the most generic level that is still true,
and the levels above it come along through broader links.

| Level | What it holds | Examples |
|---|---|---|
| 1. Open standards | Non-commercial specifications anyone can implement | USB, MIDI 1.0, TCP/IP, OSC, JSON, XML |
| 2. De facto standards | Protocols and formats that many devices use, whatever company they came from | Mackie Control, Mackie HUI, AU and VST3 plug-ins |
| 3. Operating system | The mechanism in macOS that provides the capability | CoreMIDI virtual endpoints and the IAC Driver, Core Audio, Apple Events and AppleScript, Accessibility, launchd, preference files |
| 4. Device | One device's own protocol, files and settings | The UA Mixer Engine's TCP protocol, Boss SysEx, the Mackie Control action in the Stream Deck MIDI plugin |

Categorization may be a judgement call for agents and Tim, but we want to bias towards more mechanical and fewer decisions, so we will need to see if this is too cumbersome. The test for every entry is whether an agent can act on it, so there has to be enough detail. For example, "MIDI" alone isn't enough if an agent needs a CoreMIDI virtual
endpoint, then a device map, then MIDI 1.0. 

With the hierarchy in place, an agent answers questions by querying the per-device records and
rolling up the levels. For example, it can answer "which devices can communicate over the IAC
bus?" or "what speaks Mackie Control?". Nothing is stored for a pair of devices.

## 3. Configuration

Configuration is the user's data (Tim's) data representing the users's studio. It holds his saved preferences, presets, mappings and wiring. A capability involving two or more devices is configuration. We maybe be able to generalize more into `integration` as the knowledge from our datasets grows, but this is the rule for now. The configuration contains the connections between the devices based on data from `inventory` and would included protocols, ports, mapping tables, file locations, etc. For example, the Stream Deck channel map says which Console channel each Stream Deck column controls.

Every device should be described ahead of time by the same infrastructure questions, so an agent
working backwards from an outcome knows what to look for. For example, these are the Stream
Deck's answers:

| Question | Stream Deck answer |
|---|---|
| How is it connected? | USB, through the hub that caused dropouts in 2024 |
| Which ports does it expose or use? | Through its MIDI plugin, `Console MCU 1` and `Console MCU 2`, which the bridge creates |
| What permissions does an agent need? | None for its files; quitting the app needs AppleScript |
| Which files hold its settings? | `~/Library/Application Support/com.elgato.StreamDeck/ProfilesV3/` |
| Which logs can be read? | `~/Library/Logs/ElgatoStreamDeck/`, and the plugin's `pluginlog.txt` with extended logging on |
| Which events does it send? | A Mackie connection query at startup, then button and dial messages |
| What must start first? | The bridge, before the Stream Deck app |
| How does it update, and what breaks? | The app updates its plugins itself; the MIDI plugin went from 3.9 to 4.4 on 2026-12-09 |
| Which of its settings copy names from elsewhere? | Every Mackie button's port |

### Configuration is Defined by User Goal and Outcome

A configuration exists because it serves a user (Tim) goal where the studio is aiding the user in the goals of the studio overall which to assist the human in the writing, performing, and recording of music. Agents assist the human in building something that achieves that gola, so in this sense, building configuration is an agentic, iterative, and somewhat organic process. For example,
"I want an agent to be able to migrate a Logic session to Ableton so that it operates as closely to the logic version as possible" is an outcome I might want. It needs a configuration that understands what/where all `integration` parameters are in each DAW and how to migrate files, names, sort orders, inserts and plugins, etc. as well as the system protocols that allow the execution. Or, to pick an example we'v done, controlling UAD Console from Stream Deck:

| Outcome | Configuration | Integration capabilities it depends on |
|---|---|---|
| Control UAD Console channels from the Stream Deck | Profile "Console"; each column's buttons on Mackie Control with a port and channel; the channel map | Stream Deck MIDI plugin Mackie actions (4.4); engine `set` and `subscribe`; virtual MIDI ports from the bridge |

## 4. Runtime

Runtime means an agent running inference, executings code, sending messages, etc. as part of a process that we've developed as a repeatable feature of the studio application. There are three kinds of jobs:

- The first is execution. Execution is a process, automation, or task that does something in the studio that helps write, perform, or record music. The personna of these agents are a "highly skilled studio engineer/ producer",and they perform the  for the user, running the studio equipment, cuing up songs, changing the sound, the instruments, etc. 
- The second is studio maintenance. The personna is akin to the "studio assistants" or technical resources which maintain the equipment, log session data, repair gear, integrate new gear, reconfigure the wiring, etc. In our studio, this will be making sure the software is up to date, but still compatible across hardware, OS, etc., updating `inventory` data, including the manuals and documentation, flagging an `configuration` conflicts from any new `inventory` state, keeping sessions and the repo data and docs organized, etc. These will be need to run on a regular basis and have logic that knows when to handle something or flag it for the user (Tim).
- The third is capability development. These agents build new 
integration and the configuration, and write new skills from them, based on new capabilities needed by the user. New work must not break what already works, and the work required for new "studio maintenance" must be contemplated. 

## 5. What we have

The table says where each thing lives today and what shape it has. The shapes differ from layer
to layer, and some layers mix shapes, which §7 takes up.

| Layer | Artifact | Where it lives | Shape as of now | State |
|---|---|---|---|---|
| Integration | Manuals | [data/manuals/](../../data/manuals/), one folder per category | PDFs converted to Markdown, one `INDEX.md` per category and one at the top | In use |
| Integration | Manual registry | [data/manuals/sources.toml](../../data/manuals/sources.toml) | TOML, one `[[manual]]` table per manual with file, name, developer, version and URL | In use |
| Integration | Control paths with proof | [agents/control.md](../../agents/control.md) | Markdown tables, kept by hand | A summary |
| Integration and configuration | Setup TOML, trial shape | [uad-console.toml](../../data/user-notes/uad-console.toml), [superior-drummer-3.toml](../../data/user-notes/superior-drummer-3.toml) | TOML facts with `id`, `proof`, `seen`, `on_version` and `check`, plus `[[agent]]` with `depends_on` and `[[check]]` | Two devices. Integration facts and Tim's choices sit in the same file |
| Integration | Engine schema | [data/snapshots/ua-console/engine-schema.json](../../data/snapshots/ua-console/engine-schema.json) | JSON, generated from the live engine | Console only |
| Configuration | Inventory of units, ports and connections | [data/inventory/](../../data/inventory/), one file per kind of gear plus `connections.studio.toml` | TOML, one table per unit with its ports, and connection tables between ports | In use, moving to facts only |
| Configuration | User notes | [data/user-notes/](../../data/user-notes/), `<unit id>.md` | Markdown, one per device, Tim's view | Twelve devices, no Stream Deck doc |
| Configuration | Studio preferences and setups | [docs/studio/preferences.md](../studio/preferences.md) | Markdown prose | Draft |
| Configuration | Rigs | [docs/studio/rigs/](../studio/rigs/) | Markdown, one per rig | Two |
| Configuration | Device mappings | Next to the code that uses them: [map.toml](../../agents/console/streamdeck/map.toml), [roles.toml](../../agents/sd3/roles.toml), [agents/launchkey-pads/](../../agents/launchkey-pads/) | TOML for the Stream Deck channel map and the SD3 drum roles, Markdown for the Launchkey pad modes | In use |
| Configuration | Settings stored in other apps | The apps' own folders, for example the Stream Deck profiles in `~/Library/Application Support/com.elgato.StreamDeck/ProfilesV3/` | Each app's own format, mostly JSON or XML | Not tracked in the repo |
| Runtime, execution | Skills | [.claude/skills/](../../.claude/skills/), one folder per skill | `SKILL.md` with YAML frontmatter, sometimes with reference files | In use |
| Runtime, execution | Agent scripts | [agents/](../../agents/), one folder per device or job | Python run with `uv run`, inline dependencies, usage in the docstring, a README per folder | In use |
| Runtime, maintenance | Skills and scripts | [.claude/skills/](../../.claude/skills/), [scripts/](../../scripts/) | The same shapes as execution | In use, run by hand |
| Runtime, maintenance | Status checks | Status commands in agent scripts, `[[check]]` entries in the setup TOMLs | Commands that print a report | Few |
| Runtime, maintenance | Snapshots of live state | [data/snapshots/](../../data/snapshots/) | A timestamped Markdown and TOML pair per snapshot, plus `latest` | Console only |
| Runtime, capability development | Skills | None | None | Done by hand in conversations |

The repo also holds vocabulary work: device catalogs ([data/catalogs/](../../data/catalogs/),
[vocab/](../ontology/vocab/)), [concepts.toml](../ontology/concepts.toml) and
[gear-vocabulary.md](../ontology/gear-vocabulary.md). Those are drafts, and the
[studio vocabulary](studio-vocabulary.md) doc takes stock of them.

[gear-vocabulary.md](../ontology/gear-vocabulary.md) is half finished, and it mixes device facts
with vocabulary. Picking it up means sorting its content three ways. What describes Tim's units
goes into the inventory. What describes a device's capabilities goes into integration data. The
rest moves into a vocabulary project, kept separate from this device work.

## 6. What's missing

- Integration has no place or shape of its own. Its facts are spread across the user notes, the
  two trial setup TOMLs and [agents/control.md](../../agents/control.md). Most devices have only a
  Markdown user note, so their capabilities are prose that an agent has to interpret, and they sit
  next to Tim's choices.
- Configuration is spread across six places in two shapes. The inventory and the trial setup
  files are TOML. The user notes, preferences and rigs are Markdown. Device mappings are TOML or
  Markdown, kept next to the code that uses them. There is no one place to look for everything configured for a device.
- A capability that joins two or more devices has no record of its own. By the rule in §3 it is
  configuration, but today its parts live with the code, skills and READMEs that use it.
- Settings stored in other apps aren't captured. The repo doesn't record what those apps hold, so
  nothing can check them against the repo's configuration.
- The inventory records physical wiring, but not virtual connections such as virtual MIDI ports,
  the IAC bus or software audio routing.
- Outcomes aren't recorded anywhere as data. They live in prose preferences, with no link from an
  outcome to the configuration and capabilities it depends on.
- There is no infrastructure checklist or template for a new device. The questions in §3 are a
  first draft of one.
- Nothing does studio maintenance on a schedule. The checks and status commands run only when
  someone asks, and there is no rule for when to handle something and when to flag it for Tim.
- No skill does capability development. Discovery and new configuration have been done by hand in
  conversations.
- Neither the skill-authoring guide nor any include says how a skill establishes its starting
  conditions.
- The studio needs a shared vocabulary. That means mapping to published ontologies and keeping
  our own controlled vocabulary, so that agents can reason across devices and talk about the
  music. It is out of scope here and is the subject of the [studio vocabulary](studio-vocabulary.md) doc.

## 7. What needs refinement

- The trial shape of the setup TOML needs one of two changes. It could split into two files, one
  for integration facts and one for Tim's configuration, or tag each fact with the layer it
  belongs to.
- The technology hierarchy in §2 needs filling in, so that integrations follow one standard
  across devices. Integrations hold capabilities, with their surfaces, directions and proof.
- [agents/control.md](../../agents/control.md) could be generated from the integration records
  instead of kept by hand.
- Integration facts go stale. For example, [uad-console.toml](../../data/user-notes/uad-console.toml)
  still marks
  `engine-set` as unproven (❓) and lists `ua-midi-control` as a control path. The bridge proved
  engine writes on 2026-12-09 and replaced UA Midi Control. A finding should update the record it
  proves or retires.
- Status checks should cover versions. For example, a plugin update from 4.4 should flag every
  capability proven only on 4.4.
- Device mappings are configuration, but they live next to the code. For example, the Stream Deck
  channel map is in `agents/console/streamdeck/`. Whether mappings move to `data/user-notes/` is open.
- [docs/skill-authoring.md](../skill-authoring.md) could add the starting-conditions pattern and
  Anthropic's `compatibility` frontmatter field.

## 8. Open questions

- **[A1]** Should integrations get their own folder, or stay inside the setup TOML with a layer
  tag? For example, a folder could hold one `data/integrations/<device>.toml` per device.
- **[A2]** What goes in the technology hierarchy (§2) besides protocols? Directions, roles and
  levels of proof need terms too. For example, a direction is read, write or monitor, and a role
  is a Mackie Control surface or host. Do those belong in the same hierarchy, in a separate list,
  or in the controlled vocabulary of the [studio vocabulary](studio-vocabulary.md) doc?
- **[A3]** Where are outcomes recorded: in [preferences.md](../studio/preferences.md), as data,
  or in the skills that achieve them?
- **[A4]** Should capability development get skills of its own, or be a mode of the skills that
  already work with devices?
