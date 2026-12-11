# Studio vocabulary

> 🚧 This is a draft (2026-12-10). It is the companion to the
> [studio device architecture](studio-device-architecture.md). It takes stock of what the repo
> already has, and lists what is missing or needs refinement.
>
> This doc covers the common vocabulary: every term above the technical terms of the devices.
> Those technical terms are facts of the devices, and they belong to the device doc's integration
> layer. This doc uses them only as the bottom of the funnel, where the common vocabulary maps to
> them. The common vocabulary takes in the published taxonomies we anchor to, the music and studio
> terms people say, how agent personas talk, and our own controlled vocabulary.
>
> This doc changes nothing in [docs/ontology/](../ontology/), the catalogs, the inventory or the
> device doc. Changes those files need are listed in §8. The published ontologies were checked on
> the web on 2026-12-10, and §3 says which pages were read and which couldn't be reached.

The device doc treats the studio as an application, with `integrations`, `configuration` and a
`runtime`. The data that underlies those components contain terms that are derived from the devices and the technical components, and aside from some judgement in categorization, are mechanically derived. For example, when an agent needs to operate within the Logic Pro X DAW, it needs to understand its entities in its terms and how they behave. This document covers a higher level set of vocabulary that will enable agents to interpret what its users mean across not just multiple devices, but different domains. This can be explained by naming agent personas. A common agent persona will be a qualified and knowledgable recording engineer. Recording engineers operate the machinery of the studio, but more importantly, they are able to interpret the artist or producer's vision and therefore their language. In execution, they, like our agents, have to execute a technical implementation. To record a kick drum, they need to select a microphone, a pre-amp, a mic placement technique, a tuning and dampening technique, a placement of the drums in the studio, a consideration of what other mics will pick up the kick drum, etc. The producer, artists, musicians rely on their expertise and they will describe the sound they want, but they might not even refer to the kick drum - it could be that the kick drum just sounds right for that type of music. This type of understanding is our aspiration. Similarly, when an artist or songwriter talks about songs in terms of sections, instruments, energy and volume, keys, chord progressions, or even just how something should sound or a comparison to existing music. The expectation is that the producer and engineer are able to interpret what is required through a chain of increasingly less abstract and more technical choices. Additionally, even within studio terminology, there is language that is used commonly, but an agent needs to interpret it into the technical vocabulary of the devices. For example, a "headphone mix" might route through three different devices, and the routing entity "cue", "send", and "auxiliary" in each. During recording or rehearsal, an artist may say "let's loop the second chorus for a bit" and the agent would have to know where in the timeline that is, how long the chorus is, and what it means to loop and whether they need a count-in, etc. This is a request about the piece of music, but it's also a direct application to the tracks in the DAW. An agent has to carry a request from the abstract first
set of words to the second, act, and or communicate with user to clarify or even make suggestions on the process. The
[studio model](../ontology/model.md#cascading-semantic-input-into-execution) calls this the
cascade from semantic input to execution.

Tim's instinct is to build the vocabulary as a funnel with four strands. Device entities come
first (bottom of funnel), then published taxonomies at the top of the funnel, then our own controlled vocabulary last, which we surmise will focus on the common musical and studio terms which have the highest probability of being misinterpreted without having this vocabulary.

## 1. The funnel

| Strand | What it holds | Where its words come from | True for |
|---|---|---|---|
| 1. Device entities | The things, named features and controls each device has, in the developer's words | Manuals, app files and live state | Anyone running that device at that version |
| 2. Published taxonomies | The mechanics for labels and mappings, and anchors for concepts that standards already define | W3C, MusicBrainz, DDEX, the Queen Mary ontologies (Music Ontology, Studio Ontology, AUFX-O), the AU and VST3 plug-in categories, and research datasets like SAFE | Everyone |
| 3. The terms people say | The words people use in the creative work, in the music and the studio alike. For example, a verse, a pad, the concert key, "laid back", a headphone mix, looping the second chorus, a count-in or a take | Tim, the musicians he works with, music and studio practice, and theory | Tim's music and studio, though most terms are general |
| 4. Our controlled vocabulary | One vocabulary for music and studio terms alike. It holds the terms most needed to fill the gaps the other strands leave, which we expect to be the common terms most likely to be misread. Tim decides each one | Tim | Tim's studio |

The strands meet at concepts. A device entity maps to a concept. A concept can match a published
term. A term people say is a concept, or a label on one. The controlled vocabulary is the set of
concepts and labels Tim has decided on, in [concepts.toml](../ontology/concepts.toml) today.

## 2. Device entities

A device entity is a noun the device has: a thing, a named feature or a control. The
[device catalogs](../ontology/device-catalogs.md) proposal already sets the shape. A catalog is an
index of one device's nouns, exactly as the developer writes them, each with its section in the
manual, a one-line meaning, the developer's claims about what it is, and pointers to where Tim's
studio has it. Catalogs are generated, so an agent can rebuild one whenever the device changes.
Mappings from catalog entries to concepts, or to other devices' entries, are separate datasets in
the shape of SSSOM.

The catalogs make device entities easy to query and analyse. For example, an agent can ask which
devices have something that maps to `monitor-mix`, and find UA *Cue* (close) and the Twin's *HP*
and *LINE 3/4* (close). It can also find false friends. For example, the 2026-12-07 experiment
found that Ableton Live's *Cue* is a solo, not a monitor mix.

Entities come from three sources, in this order of trust: live state, the device's own files, and
the manual. That is the repo's rule that live state beats saved state, and saved state beats notes.
A term seen only in a file is marked 👁 with the file as its source. For example, SD3's *MidiLoop*
and *Offset* come from a `.sd3p` file because the manual doesn't cover the format.

### 2.1 Sorting the gear vocabulary

[gear-vocabulary.md](../ontology/gear-vocabulary.md) is half finished, and it mixes three kinds of
content. This table sorts it. Nothing has moved yet.

| Content in gear-vocabulary.md | Where it belongs | Why |
|---|---|---|
| The `kinds` list on each unit, and the "Units" line under each kind | Inventory | Which kinds a unit carries is a fact about Tim's unit. The `kinds` lists were applied to 86 owned units on 2026-12-09 |
| The fixed values `direction`, `signal`, `medium`, `confidence` and `status` | Inventory schema | The page already says so, because `inventory.py` checks wiring with them |
| Unit details in the kind notes. For example, the UAD-2 Satellite adds DSP and has no audio I/O, and the UM-ONE carries only MIDI | Inventory | They describe one unit, not a kind |
| AU types read from the bundles (`aumu`, `aufx`) | Integration data | They are facts a probe reads, true for any studio with that plug-in. The link from a type to a kind is a mapping. VST3 subcategories belong here too (§3) |
| The note on what UAD Console is: the preamp section, the monitor section and the return section of an analog console | Integration data, as mappings | It says which practice concepts one device implements, which is a mapping set for Console |
| The `functions` list (process, control, route and the rest) | Integration data, as capability terms ❓ | Functions say what a device can do, which is what the device doc's [A2] asks about |
| Kind headings, definitions and other names | The vocabulary project | They are Tim's terms for kinds of gear |
| The DAW notes: edit view, mix view, and the list of fader, insert, send, aux, VCA, subgroup, summing, master and the rest | The vocabulary project | They are practice concepts. Many are in [model §4.7](../ontology/model.md#47-starting-concepts-for-mixing-and-monitoring) already |
| The note proposing "System" | Configuration | It is a rig of the computer and everything an agent can reach from it, and rigs aren't kinds (decided 2026-12-09) |
| The published taxonomies to check (Wikidata, Studio Ontology device classes, Hornbostel–Sachs) | The vocabulary project, as matches | They are anchors for the kind concepts, covered in §3 |

## 3. Published taxonomies

Published taxonomies sit at the top of the funnel. We bring in enough to anchor a term, not whole
ontologies. A concept gets a `match` to a published term where one exists. A label or mapping
uses the published mechanics instead of our own.

The 2026-12-10 check read the SKOS reference, the SSSOM spec, the MusicBrainz Work, Recording,
Instrument and Genre pages, and the DDEX knowledge base's overview pages. The Music Ontology spec
and its companions couldn't be reached. `musicontology.com` gave an SSL error, and the Keys,
Chord, Audio Features and Studio Ontology files on `motools.sourceforge.net` returned 403 or 404.
The Studio Ontology's project page on isophonics.net says "the full specification of this
framework will be available here soon", and it links no OWL file. AUFX-O's `w3id.org` address now
redirects to a university department's home page. Where this section relies on those, it uses
what the repo already records, from the 2011 paper and the 2026-12-07 audit in concepts.toml.

| Standard | What it covers | Where it stops | What to bring in | Checked |
|---|---|---|---|---|
| SKOS | Concepts in a scheme, with `prefLabel`, `altLabel` and `hiddenLabel`, `broader`, `narrower` and `related`, the notes (`definition`, `scopeNote`, `example`, `historyNote`), and the mapping properties `exactMatch`, `closeMatch`, `broadMatch`, `narrowMatch` and `relatedMatch` | It isn't a formal ontology and makes no logical claims. It says nothing about music | Concept, the three labels, `definition`, `scopeNote`, `broader`, `related` and the five mapping properties. concepts.toml already has most of them under other names | ✅ 2026-12-10, part read |
| SKOS-XL | Labels as resources of their own (`skosxl:Label` with a `literalForm`), so a label can carry notes, and `labelRelation` between labels | It is optional, and only earns its keep when labels need metadata | Labels with a source (Tim, a developer or a taxonomy), as gear-vocabulary.md plans. Whether that needs SKOS-XL or a note per label is [V7] | ✅ 2026-12-10, part read |
| SSSOM | A mapping is a subject, a predicate and an object, plus a required `mapping_justification`, and optional `author_id`, `reviewer_id`, `confidence` and `comment`. A mapping set has its own id, description, licence and date. The common format is TSV with a YAML header | It describes mappings only, and defines neither vocabularies nor predicates | The core triple, the justification, author, reviewer, confidence and comment. The full list of justification values (semapv) and the predicate guidance are to check | ✅ 2026-12-10 |
| Music Ontology, with the Event, Timeline, Keys and Chord ontologies | Per the repo's 2026-12-07 audit: `MusicalWork`, `Performance`, `Signal`, `AudioFile`, `Instrument`, `Score`, `Lyrics`, `key`, `bpm` and `meter`, and `arrangement_of`. Timeline gives timelines and maps between them, Keys gives keys and Chord gives chords | Per the audit, `mo:Recording` is an event, not our Recording. Whether it has anything for sections, song structure, orchestration or feel is to check | The Work, Performance and Recording split, Timeline for song time against absolute time, and Keys and Chord as anchors for harmony | ❓ to check: unreachable 2026-12-10 |
| Studio Ontology | Per the 2011 paper: devices and their states, connectivity (terminals, connectors, protocols), mixers (channel, bus, insert), multitrack projects (track, clip), microphones and mic arrangements, effects and edit events | No specification has been published. It covers production and devices, not the music itself | Its terms as provisional matches, without URIs, as concepts.toml already does | 🧪 2026-12-10: no OWL file found |
| AUFX-O | Per the device catalogs doc: effect, model, implementation and device layers, plug-ins, parameters and presets | Its status is unknown since its address moved | The effect, model and implementation levels for emulation, already used in the catalog proposal | ❓ to check: address redirects |
| MusicBrainz | Work (name, type, aliases, lyrics language, ISWC), Recording (title, artist, length, ISRC), Instrument (a type in the spirit of Hornbostel–Sachs: Wind, String, Percussion, Electronic, Family, Ensemble, Other), work credits (composer, arranger, instrumentator, orchestrator, lyricist), work-to-work relations (part of, derivative), and genre tags | Nothing about musical content: no key, tempo, chords, song structure or feel. The instrument list is close to flat | Work and Recording identity, the instrument list as a match target for `instrument-kind`, and the arranger and orchestrator credits. Whether "arrangement of" and a "cover" attribute exist under those names, as [model §4.4](../ontology/model.md#44-starting-concepts-for-music) says, is to check | ✅ 2026-12-10, main pages |
| Plug-in categories (AU and VST3) | Every plug-in declares its own category in its bundle. On this Mac, 385 AU components carry a type code: `aufx` (effect, 307), `aumu` (instrument, 55), `aumf` (music effect, 20), `aumi` (MIDI processor, 2) and `adec` (1). 208 of 394 VST3 bundles list subcategories in `moduleinfo.json`: Fx (201), Distortion (44), Dynamics (43), EQ (41), Channel Strip (22), Reverb (14), Delay (11), Modulation (9), Mastering (8), Filter, Restoration, Pitch Shift, Microphone and Analyzer | The AU type only separates effects from instruments, and AU `tags` are almost never filled in. VST3 categories are a short fixed list 🔶 that the developer picks, so they say nothing about design or emulation. The other 186 VST3 bundles keep their categories inside the plug-in binary 🔶 | AU type and VST3 subcategory as facts on each plug-in, read by the plug-in probe. They map to `virtual-instrument`, `audio-effect` and the effect-type tree in [model §4.6](../ontology/model.md#46-starting-concepts-for-effect-types). They are developer claims, like a catalog's `[[claim]]` | 🧪 2026-12-10, read from `/Library/Audio/Plug-Ins` |
| SAFE (Semantic Audio Feature Extraction) | A research project from the semanticaudio group ([github.com/semanticaudio/SAFE](https://github.com/semanticaudio/SAFE), GPL-3.0, last pushed 2015-09-22). Five plug-ins (compressor, distortion, equaliser, harmonics, reverb) let a user type words for the sound they made, like "bright", "flabby" or "fuzzy". Each save records the words, the parameter values, audio features of the signal, and optional genre and instrument. The manual says the shared data builds "semantic plug-in settings", so a user can load settings by typing the words they want | It covers timbre words for five effect types only, as crowd-sourced data. It isn't an ontology, and has no hierarchy or definitions. The repo holds code and database schemas, not the collected descriptors. Where the published dataset lives, and its licence, are to check | Its descriptors as candidate labels for sound words, each with the effect type and the parameters it was used with. It is the only source found so far that links a sound word to device settings | 🧪 2026-12-10: repo, manual and SQL schema read |
| PROV-O | Provenance: entities (a record, a file, a source), activities (reading, probing, testing, proposing, deciding) and agents (people and software), linked by `wasDerivedFrom`, `hadPrimarySource`, `wasGeneratedBy`, `used`, `wasAttributedTo`, `wasAssociatedWith` and `actedOnBehalfOf` | It records where something came from and who did what. It says nothing about what the thing means | The three core classes and those properties, as the shape behind the records in §5.5. The [lineage log](../ontology/song-model.md#48-lineage-log) already maps to them | Used in the repo since 2026-12-06. Not re-read on the web 2026-12-10 |
| DDEX | Rights, release and delivery data. Musical works sit in the MWDR family (MWN), and sound recordings in RDR, RIN and ERN. ISRC identifies recordings | Nothing found on musical content. Contributor roles and instrumentation in performances may exist in its value lists, and are to check | Only the split between Musical Work and Sound Recording, and ISRC and ISWC. MusicBrainz already carries all of that | ✅ 2026-12-10, overview pages only |

The check shows where the top of the funnel is full and where it is thin. The mechanics (SKOS and
SSSOM) are complete and well documented. The music entities (work, recording, performance,
instrument) are covered. Studio practice is covered only by a paper and some files that can't be
reached today. The plug-ins fill part of that gap themselves. Every plug-in declares a category,
so the devices already classify effect types between them, if coarsely. The music and studio
terms people say are hardly covered at all. That means arrangement roles, section kinds,
orchestration, feel and sound, and studio actions like punch in or count-in. On the evidence so
far, no standard we've looked at names a verse, a pad or "laid back". SAFE is the one source that
ties sound words to settings, and only for five effect types.

## 4. The terms people say

These are the terms people use in the creative work, as opposed to the terms devices name. The
studio is a creative tool, so its terms and the music's are one vocabulary, not two. A term can be
about the song, about the studio, or both. For example, "loop the second chorus" names a section of
the song and an action on the Session's timeline. Some terms exist without any device, like a
verse or the concert key. Others are carried out by several devices, each with its own name. For
example, a headphone mix is a *Cue* in UAD Console, a send in Logic and *HP* on the Twin X. Either
way, these are the terms an agent is most likely to misread.

The domains in §4.1 are for taking stock of coverage. They don't divide the vocabulary.

### 4.1 What it covers

| Domain | Tim's terms today | Where they live | Published anchor |
|---|---|---|---|
| Songwriting | song, version, work, cover, lyrics, chord, section | [concepts.toml](../ontology/concepts.toml), [song-model §2](../ontology/song-model.md#2-concepts) | Music Ontology and MusicBrainz for work, recording and lyrics |
| Arrangement | arrangement, song structure, orchestration, arrangement role, section kind | [model §4.4–4.5](../ontology/model.md#44-starting-concepts-for-music), concepts.toml | None found. Logic's *Arrangement track* is a device term |
| Instrumentation | instrument kind, part, voice, adaptation, tuning, capo, instrument map | model §4.5, concepts.toml, [agents/sd3/roles.toml](../../agents/sd3/roles.toml) | MusicBrainz Instrument, `mo:Instrument` |
| Music theory | concert key, written key, mode, scale, chord, chord symbol, voicing, shape, position | [data/theory/](../../data/theory/), [docs/theory/](../theory/), concepts.toml | Keys and Chord ontologies ❓ to check |
| Time | song bar, beat, meter, tempo, tempo map, timeline | [song-model §2.4](../ontology/song-model.md#24-song-structure-song-time-and-timelines) | Timeline ontology ❓ to check |
| Studio practice | monitor mix (headphone mix, cue), main mix, submix, track, region, marker, take, punch in, loop, count-in, comp, bounce | concepts.toml for the nouns ([model §4.7](../ontology/model.md#47-starting-concepts-for-mixing-and-monitoring)), [preferences.md](../studio/preferences.md). The actions (punch in, loop, count-in, comp, bounce) aren't concepts, and "take" is only an alt label on `event` | Studio Ontology for mixer, track, clip and edit events, provisional |
| Sound and feel | traits ("1176-style", fast attack), named techniques ("Abbey Road reverb"), relative changes ("brighter", "more me"), feel per section (straight or swung, half time) | [model §6.3](../ontology/model.md#63-emulation) for traits, [named-techniques.md](named-techniques.md), song-model [Q32] | SAFE descriptors for timbre on five effect types ❓ to check. None found for feel |

Studio practice has its nouns but not its actions. A request like "loop the second chorus" or
"punch in on the bridge" has no concept for its verb, so an agent resolves it from the device's
own terms each time.

Sound and feel is the thinnest domain. Traits are defined in the model, but none are recorded.
Named techniques are a seed log of six. Feel words like "laid back", "bigger" or "darker" map to
nothing, yet they are the words a producer hears most.

### 4.2 When device terms are the common terms

Very often the words people say are device terms. Take "an 1176 type of comp with its attack set
really fast". Both "1176" and "attack" are things the plug-in devices in this studio name, and both
are also common language that a producer would use without thinking of any one device. The common
vocabulary can't sit wholly above the device terms, because people reach down and use them.

The example carries two kinds of device term.

| Kind | In the example | What the word does in common use | What an agent has to watch |
|---|---|---|---|
| Elevated name | "1176" | A developer's model name stands for a kind of thing or a character. "An 1176" means a FET compressor, or the sound of one | Whether Tim means the design (any FET compressor), the named model, or the UA 1176 plug-ins he owns. [Model §4.1a](../ontology/model.md#41a-reference-and-solution-architecture-layers) already treats these as elevated terms, and the [device catalogs](../ontology/device-catalogs.md) separate design, named model, revision and product |
| Shared parameter name | "attack" | Many devices have a control with this name, and people use it as a general idea: how fast the compressor reacts | The same name behaves differently on each device. For example, the UAD 1176's attack is fastest fully clockwise, from 20 to 800 µs, and the Distressor's is fastest at 0, from 50 µs to 30 ms ✅ ([UAD plug-ins manual](../../data/manuals/plugins/UAD-Plug-Ins-Manual.md)). "Really fast" is a direction on the idea, and each device turns it into a different knob position |

We don't know the design for this yet. One option is to handle it in the mappings: the device
terms stay in each device's dataset, and mappings between devices tie the shared names together.
Another is to bring the common uses into the controlled vocabulary, as labels or concepts. It may
be some of each, or something else. The only thing settled is that the device term itself stays
a fact of the device, exactly as the developer wrote it. This section records the problem so the
design can take it into account [V8].

### 4.3 How the personas talk

The device doc names an execution persona (a skilled studio engineer and producer) and a
maintenance persona (a studio assistant). They share one vocabulary and use it differently. The
[player profile](../theory/player-profile.md) is the precedent. Its notation view is what is
theoretically correct, and its advice view names the same notes the way Tim's hands know them.

The engineer and producer talks to Tim in Tim's words. It hears everyday labels and answers in
them: monitor mix, concert key, the chorus, the keys part. It names a device term only when Tim
needs it to find something on screen, or when the action is about to touch the device. When a word
has more than one reading, it says which reading it took. For example, "1176-style" could mean a
FET compressor or the character of one, and [model §4.1a](../ontology/model.md#41a-reference-and-solution-architecture-layers)
asks the agent to say which. It asks instead of guessing when the reading changes what it would
do.

The studio assistant writes records, so it talks in reference terms and exact developer terms. Its
records use concept ids, and its device facts use the developer's terms exactly, never an everyday
label. When it reports to Tim, it uses reference terms with the repo's confidence marks. When it
meets a term nothing covers, it flags it for Tim instead of coining one. For example, the
inventory skill already has other skills append a line to
[suggestions.md](../../data/inventory/suggestions.md) when gear confuses them.

Agents talk to each other in ids. A hand-off carries the reading it resolved, so the next agent
doesn't resolve it again. That reading is the concept, the device term and the relation between
them. For example, an execution agent passing a monitoring job to another agent would hand over
`monitor-mix` for the wedge, mapped to `uad-console:Cue` (close: check the MIX switch), and not
"the wedge mix".

### 4.4 From a music term to a device action

A music or studio term resolves down to a device action in steps. This table follows one request through
them. The request is "make the keys darker in the chorus of Car".

| Step | What happens | What it uses | Exists today |
|---|---|---|---|
| 1. Resolve the words | "keys" is a part, "chorus" is a section kind, "darker" is a direction on sound | Concept labels in concepts.toml | Part and section kind ✅. "Darker" has no concept ❓ |
| 2. Find the music | Car's arrangement names the keys part, and its song structure gives the chorus's song bars | The song dataset and its lead sheet | Car's song doc ✅. The lead sheet is a proposal (song-model §4) |
| 3. Cross the boundary | Find which devices play the keys part for Car | The dataset descriptor, listing Sessions and presets | Proposed ([song-model §4.7](../ontology/song-model.md#47-the-descriptor)) ❓ |
| 4. Translate time | Song bars become Logic bars | `song_bar_1` on the Session's timeline. For Car, song bar 1 is Logic bar 11 | ✅ for Car |
| 5. Find the device terms | "Darker" becomes a high cut or a tone control. That is a Logic *Channel EQ* on the channel, or the instrument's own tone control | Catalogs and mappings. Plug-in categories find the EQs, and data like SAFE's would say which settings sound darker | No Logic or EZkeys catalog yet ❓ |
| 6. Find the capability | Writing EQ automation over those bars in Logic | Integration data | To check in [agents/control.md](../../agents/control.md) ❓ |
| 7. Act safely | Dry run, Tim confirms, write, read back, record a lineage event | The safety rails in CLAUDE.md, the lineage log | Rails ✅. Lineage log proposed |

The steps that fail today fail in the vocabulary as often as in the integrations. There is no
concept for "darker", and nothing maps it to the device terms that would carry it out.

## 5. Our own controlled vocabulary

Tim's instinct is that our own vocabulary comes last. We look first at what the devices and the
published ontologies cover, find the gaps, and define only what's left. This section tests that
ordering.

### 5.1 Testing the ordering

The evidence for defining last is strong for device features. Devices name most of what a studio
has, often several times over. For example, *Cue*, *HP*, *Group Track*, *Summing Stack* and *aux
channel strip* all name mixes. The devices may even define a classification between them. For
example, every installed plug-in declares an AU type, and about half also declare VST3
subcategories like Dynamics, EQ or Reverb (§3). Published standards cover the mechanics
completely. A new term for a device feature would usually be a fourth name for something three
devices already name.

The evidence against is strong for the music and studio terms people say, which are the terms the
work runs on. Those are the words that sit across several device names, so they are the ones most
likely to be misread. Song,
version, concert key, written key, arrangement role and monitor mix were all defined early, and
had to be. No published taxonomy names them the way Tim means them (§3). For example, MusicBrainz
has a Work but no working unit you open to rehearse. Tim chose some of them over the industry word
on purpose: "monitor mix" was preferred to "cue mix". The 2026-12-07 experiment also found that
choosing a mapping's relation took most of the time, and a relation needs something to point at.

The ordering holds as a check run for each term, not as a project phase. For any term, look
across the devices and the published taxonomies first. Then decide what, if anything, to define.
Defining a new canonical term is one outcome among several, and often not the best one.

### 5.2 What a coverage check can decide

| Outcome | When it fits | For example |
|---|---|---|
| Use a published term | A standard defines it the way we mean it | `work` matches `mo:MusicalWork` (same) |
| Map device terms to each other with SSSOM, and define nothing | Two or more devices name the thing, they agree, and nobody says it any other way. A new term would add a word nobody says | EZkeys and SD3 both place a *MidiLoop* on their Song Track by its *Offset*. A mapping between them may be all an agent needs to move a groove from one to the other |
| Add a label to an existing concept | Tim's word means a concept we already have | "cans" becomes an `alt` label on `headphones` |
| Add a new concept | Tim uses the idea across devices or in the music, nothing covers it, and a common target saves mapping work | `monitor-mix`, which several devices map to with different relations |
| Keep it as a device term | Only one device has it | Crystallizer's *Splice* stays in its catalog |
| Leave it in prose for now | The idea isn't settled | `scenario` stays open, and Tim has said he may not need it |

A new canonical term can make things worse. That happens when nobody says it (Tim rejected
"materialization" and "realization" for that reason). It happens when it collides with a word
already in use, as "role", "project" and bare "monitor" each did. It happens when it hides a
difference between devices that an agent needs to see, as a plain "cue" would hide that Live's
*Cue* is a solo. A mapping keeps the device terms visible and records the relation between them.

The cost differs by how many devices share an idea 🔶. A common concept costs one definition and
one mapping per device. Device-to-device mappings cost one per pair, which grows quickly as devices
are added. For two devices, a direct mapping is cheaper. For many devices, a concept in the middle
is cheaper, and it is also where agents find targets for actions. The device catalogs doc already
calls that the common target.

### 5.3 A coverage check

A coverage check answers Tim's question "what's the coverage for this term?" and leaves the
decision to him. It could be a skill of its own, or a mode of the inventory skill, which already
runs a Q&A on gear kinds ([V1]).

1. Take a term or a phrase, as Tim says it.
2. Look it up in our own vocabulary: the labels and definitions in concepts.toml, and
   gear-vocabulary.md.
3. Look it up in the devices: the catalogs, the device vocabularies in
   [vocab/](../ontology/vocab/) and their drafts, the inventory's `kinds`, and the manuals through
   the kb skill.
4. Look it up in the published taxonomies: the `match` fields already recorded, then the standards
   themselves.
5. Look at how the repo uses it: song docs, setup docs and preferences.
6. Report where the term appears, under which words, the relations already recorded, and any
   collisions or false friends. Then list the outcomes from §5.2 that fit, with what each would
   cost and what it would risk.
7. Tim decides, and the decision is recorded as a lineage event (§5.5), including a decision to
   define nothing.

### 5.4 Facts first, then kinds

A coverage check is a query over facts, so it only works once the facts are captured. The
[device architecture](studio-device-architecture.md#2-integration) already plans for that. Its
discovery steps get each device's manual and build a dataset of the device's entities in the
developer's words, and its capability-development agents build new integrations. Once those
datasets exist, an agent can query across them and help Tim see where a term is covered and where
a technique would work. For example, it could list every device in the studio that can do the
Abbey Road reverb trick, which needs a send, an EQ before the reverb, and a reverb returned 100%
wet.

A query across devices needs some basic kinds, so it knows which devices to compare. That is
what [gear-vocabulary.md](../ontology/gear-vocabulary.md) started, but its kinds were bootstrapped
from the inventory's old `kind` values. Kinds should be derived from the sources before any are
made up. For example, Tim's hypothesis is that every DAW shares a critical vocabulary: the edit
view and the mix view, tracks and what the UI shows of them, and how routing works. Instead of
starting from prior knowledge, the first test reads what Logic Pro, LUNA and Ableton Live say
about those things, then what the published ontologies say, and only then decides anything.

The [DAW vocabulary survey](daw-survey/README.md) (2026-12-10) is that first test. It found that
the hypothesis holds for the ideas and not for the words. Nearly every idea exists in all three
DAWs, but most have a different name in each. The timeline side agrees more than the mixer side,
where the three differ on how a track relates to a channel, what a bus is, and whether returns
and VCAs exist. None of the three manuals describes the timeline as tape.

### 5.5 Provenance for what persists

Vocabulary work writes data that every future agent will read and trust. That covers concepts,
labels, mappings, kinds, catalog entries and the decisions behind them. Each write that persists
as data should record where it came from and who decided it, as one clean set of records shaped
by PROV-O (§3). The rule is Tim's (2026-12-10): provenance goes on writing something that persists
as data for all future agents, and nowhere else. Conversations, lookups and one-off answers don't
get it.

The [lineage log](../ontology/song-model.md#48-lineage-log) in the song model already has the
shape. Each event has `at`, `by`, an optional `kind`, `about` and `note`, and can give `used` and
`generated`. In PROV-O terms, the record written is an entity, the event is an activity, and Tim or
the agent is the agent. An agent working for Tim `actedOnBehalfOf` him, and a manual page it read
is a source (`hadPrimarySource`). The same events can cover vocabulary curation instead of
starting a second format. For example, these are the events behind one mapping and one decision
not to define a term:

```toml
[[event]]
at = 2026-12-10T15:00:00
by = "agent:coverage-check"
kind = "propose"
about = ["mapping:ezkeys-2:MidiLoop~superior-drummer-3:MidiLoop"]
used = ["data/manuals/plugins/Superior-Drummer-3-Manual.md", "~/Music/Superior Drummer 3/everthing.sd3p"]
note = "Both place a MidiLoop on the Song Track by its Offset; proposed as a close match"

[[event]]
at = 2026-12-10T15:20:00
by = "Tim"
kind = "decide"
about = ["term:darker"]
note = "Don't define 'darker' yet; keep it as a direction until sound words are settled"
```

The song model's rules carry over. The log only grows, and a later event about the same thing wins.
Agents log their own `observe`, `propose` and `write` events, and only Tim's word makes a `decide`
event. Git already records changes inside the repo, so an event holds what git can't show: the
sources, the reasoning and the decision.

Three things keep it light:

- The repo's confidence marks stay in prose for people to read. They map onto provenance: ✅ is a
  record derived from a primary source, 🧪 is a dated test, and 🔶 is an agent's inference with no
  primary source.
- SSSOM mappings keep their own fields for the author, the reviewer and the justification, because
  the standard defines them. A mapping is still an entity that events can be about.
- A record points to its events, or the events point to it. Nothing copies provenance into every
  field.

## 6. What we have

The table says where each thing lives today and what shape it has.

| Strand | Artifact | Where it lives | Shape as of now | State |
|---|---|---|---|---|
| 1. Device entities | Manuals | [data/manuals/](../../data/manuals/) | PDFs converted to Markdown, registered in `sources.toml` | In use |
| 1. Device entities | Device catalog | [data/catalogs/soundtoys-crystallizer.toml](../../data/catalogs/soundtoys-crystallizer.toml) | TOML: a `[studio]` table, `[[original]]` and `[[claim]]` tables, and `[[entry]]` with term, kind, section, page, meaning, claims, values and studio | One pilot. The generator isn't built |
| 1. Device entities | Device vocabularies | [docs/ontology/vocab/](../ontology/vocab/), one file per device | TOML `[[term]]` tables, with terms and their `maps_to` mappings in one file | 29 terms for five devices |
| 1. Device entities | Drafted vocabularies | [docs/ontology/vocab/drafts/](../ontology/vocab/drafts/) | The same TOML shape, plus a log per draft | UAD Console (63), Ableton Live (53) and Guitar Pro 8 (58). Not reviewed |
| 1. Device entities | DAW vocabulary survey | [docs/research/daw-survey/](daw-survey/README.md) | A Markdown comparison, plus one survey per DAW with every term cited by manual line | Logic Pro, LUNA and Ableton Live, 2026-12-10 |
| 1. Device entities | Glossary | [docs/ontology/glossary.md](../ontology/glossary.md) | A Markdown table generated by `uv run scripts/vocab.py glossary` | Generated from the vocabularies |
| 1. Device entities | Gear kinds on units | [data/inventory/](../../data/inventory/), the `kinds` list on each unit | TOML lists of kind names | Applied to 86 owned units on 2026-12-09 |
| 1 and 4 | Gear vocabulary | [docs/ontology/gear-vocabulary.md](../ontology/gear-vocabulary.md) | Markdown, one heading per kind, with Tim's inline comments | Half finished, mixed content (§2.1) |
| 2. Published taxonomies | Matches | The `match` field in concepts.toml | Inline tables of term and relation, with prefixes for MO, Event, Timeline, Keys, Chord, AUFX-O, PROV-O and the Studio Ontology | First pass 2026-12-07. Studio Ontology matches are provisional |
| 2. Published taxonomies | Method | [docs/ontology/README.md](../ontology/README.md), [model §4.1–4.2](../ontology/model.md#4-vocabulary-and-ontology-method) | Prose: the SKOS and SSSOM plan and a relation table | A plan. No SSSOM export yet |
| 2. Published taxonomies | Studio Ontology paper | [docs/research/papers/](papers/Fazekas-Sandler-2011-Studio-Ontology-Framework.md) | The paper converted to Markdown | The only local source for it |
| 3 and 4 | Concepts | [docs/ontology/concepts.toml](../ontology/concepts.toml) | TOML `[[concept]]` with id, label, alt, side, level, group, definition, broader, part_of, match, status and question | 93 concepts, music and studio, each agreed, draft, open or gap |
| 3. Terms people say | Model and song model | [model.md](../ontology/model.md) §4–5, [song-model.md](../ontology/song-model.md) §2 | Markdown tables, trees and TOML sketches | Draft and proposal. concepts.toml now holds most of their concepts |
| 3. Terms people say | Theory data and rules | [data/theory/](../../data/theory/), [docs/theory/](../theory/), [agents/theory/theory.py](../../agents/theory/theory.py) | TOML for modes, scales, chords, voicings, positions, tunings and keys, Markdown rules, and a Python script | In use |
| 3. Terms people say | Named techniques | [named-techniques.md](named-techniques.md) | A Markdown seed log: origin, idea, result and how this studio could do it | Six entries |
| 3. Terms people say | Music preferences | [docs/studio/preferences.md](../studio/preferences.md), Music section | Markdown prose | Draft. The section is mostly empty |
| Runtime | Skills that use terms | [.claude/skills/](../../.claude/skills/): `inventory` (gear kind Q&A), `device`, `kb` | `SKILL.md` | In use. None checks coverage across strands |

## 7. What's missing

- Nothing answers "what's the coverage for this term?". An agent can search each place, but
  nothing looks across our concepts, the devices and the published taxonomies at once, or reports
  the options.
- Decisions about terms have no home of their own. They live as dated notes in prose, in the
  status field of concepts.toml, and in agents' memory notes. A decision not to define a term
  isn't recorded anywhere.
- Provenance has seven shapes and no common record. They are the confidence marks in prose, inline
  attributions such as "(Tim, 2026-12-06)", `status = "agreed"` in concepts.toml, `built` and
  `built_by` in the catalog, `proof`, `seen` and `on_version` in the setup TOMLs, the 🏷 marks and
  `confidence` field in the inventory, and the SSSOM fields still to come. Nothing can answer
  "what did Tim decide about the vocabulary this month?" or "what rests only on an agent's
  inference?" across them (§5.5).
- The published ontologies aren't held locally. Several couldn't be reached on 2026-12-10, so the
  matches can't be checked or used by URI.
- The music terms have no values. Arrangement roles and section kinds are concepts, but
  their values (melody, pad, verse, chorus) aren't lists an agent can check against.
- Studio practice actions have no concepts. Punch in, loop, count-in, comp and bounce resolve to
  each device's own terms every time.
- Sound and feel have no vocabulary. Traits are defined but none are recorded, and words like
  "darker" or "laid back" resolve to nothing. SAFE's descriptors are a possible start for timbre,
  and nothing for feel has been found.
- The plug-ins' own categories aren't recorded. Each bundle declares an AU type and often VST3
  subcategories, but the inventory doesn't read them, and the plug-in probe in the device catalogs
  plan isn't written yet.
- The personas have no written guidance on how they talk. The player profile's two views are the
  only precedent.
- A resolved reading isn't recorded. Agents resolve terms in conversation, and the next agent
  starts again.
- Mappings aren't datasets yet. The only mappings sit inside the device vocabularies, there is
  one catalog, and nothing exports SSSOM.
- Nothing measures coverage across devices. For example, nothing reports which concepts at least
  two devices map to, which is where agents translate between devices.

## 8. What needs refinement

These are the changes the files under [docs/ontology/](../ontology/) and the inventory need. This
doc doesn't make them.

- [model.md](../ontology/model.md) [Q2] still says Version isn't a concept. Tim brought version
  back on 2026-12-07, and concepts.toml has it as a draft.
- [model §4.1](../ontology/model.md#41-method) names a single file, `model/vocabulary.toml`. The
  concepts are in concepts.toml now, and §4.1's field names (`pref`, `scope_note`) differ from
  concepts.toml's (`label`, `note`).
- [model §4.2](../ontology/model.md#42-prior-art-to-align-with) calls MusicBrainz the main source
  for music entity names. On the 2026-12-10 check it covers identity and credits only. The
  "arrangement of" relation and the "cover" attribute it cites weren't confirmed under those
  names.
- concepts.toml's Studio Ontology prefixes should say the specification was never published, as
  the project page still said on 2026-12-10, not only that no file was found.
- concepts.toml's music concepts that cite only the Music Ontology need re-checking when its spec
  can be reached.
- [gear-vocabulary.md](../ontology/gear-vocabulary.md) should be split as §2.1 proposes. Its DAW
  notes are candidate concepts for a coverage check, not kinds.
- The "Monitoring" kind collides with bare "monitor", which means the main mix. gear-vocabulary.md
  already flags it.
- The `implements` relation has no SKOS equivalent, as the ontology README notes. SSSOM accepts
  any predicate, so the choice is ours to make.
- The music section of [preferences.md](../studio/preferences.md) is mostly empty. Tim's choices
  about music terms belong there or in concepts.toml, not both. For example, the concert key as
  the song's key is in both today.

## 9. Open questions

- **[V1]** Should the coverage check be a skill of its own, or a mode of the inventory skill?
  For example, the inventory skill already answers which gear terms exist and which units they
  cover.
- **[V2]** Is there one lineage log for every dataset that persists, or one per dataset? §5.5
  proposes lineage events for term decisions, including a decision to define nothing. For
  example, the vocabulary, the inventory and each song dataset could each keep their own log, or
  share one.
- **[V3]** How many devices must share an idea before a common concept is worth more than
  device-to-device mappings?
- **[V4]** Should the published ontologies be mirrored locally, like the manuals, from an archive
  copy of the Queen Mary files?
- **[V5]** Do sound and feel words become concepts, traits on reference devices, or directions on
  parameters? For example, "darker" could be a concept, a trait, or a direction on any tone
  control. SAFE's approach would record it as data: the word, the effect type and the settings it
  was used with.
- **[V6]** Where do the rules for how personas talk live: in one doc like the player profile, or
  in each skill?
- **[V7]** Does SKOS-XL earn its keep, or is SKOS with a source note on each label enough?
- **[V8]** When a device term is also common language, like "1176" or "attack", where does that
  common use live: in mappings between the device datasets, in the controlled vocabulary, or
  somewhere else? And how does a direction on it ("really fast") reach each device's control,
  when the controls run in different directions and ranges? The design is open.
- **[V9]** Should the plug-ins' declared categories seed the effect-type tree, or only map to it?
  For example, VST3's Dynamics and EQ could become concepts, or stay developer claims mapped to
  `compressor` and `equalizer`.
