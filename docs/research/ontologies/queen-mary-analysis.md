# Queen Mary ontologies analysis

This is the analysis behind the 2026-12-11 imports of the Music Ontology, the Event, Timeline,
Keys and Chord ontologies, and the Multitrack module of the Studio Ontology, from session SD of
[grounded-capture §1](../../plans/grounded-capture.md#1-ontology-import). The Centre for Digital
Music (C4DM) at Queen Mary, University of London published all of them. Tim approved each source,
its licence and its scope on 2026-12-11. The imported data is in `data/ontologies/` under `mo`,
`event`, `timeline`, `keys`, `chord` and `multitrack`, and the run's record is
`data/runs/ontology-import/2026-12-11-mo.toml`.

## 1. Where the files were found

The original sites were down. Every purl.org address still redirects, but its targets fail:
`musicontology.com` gives 503, and `motools.sourceforge.net` gives 403 or 404. The search looked
in these places, and stopped at what could be found.

| Place | What it gave |
|---|---|
| purl.org: `ontology/mo/`, `NET/c4dm/event.owl`, `timeline.owl`, `keys.owl`, `ontology/chord/` | Redirects to sites that are down |
| purl.org: `ontology/studio/` and its modules (`device`, `mixer`, `main`, `sigproc`, `microphone`, `connectivity`, `multitrack`, `edit`) | One PURL for the whole prefix, redirecting to `motools.sourceforge.net/studio/…`, which returns 404 |
| purl.org: `ontology/device/`, `mixer/`, `multitrack/`, `con/` | No PURL (404). The Studio Ontology's namespaces are under `ontology/studio/` |
| GitHub, the [motools](https://github.com/motools) organisation | Repositories for the Music Ontology, Event, Timeline, Keys, Chord and Multitrack ontologies. There is none for the rest of the Studio Ontology |
| SourceForge SVN, `svn.code.sf.net/p/motools/code/` (r1069) | The same files. `studio/` holds only Multitrack. The project declares a BSD License |
| GitHub code search for the `studio/` namespaces | Later ontologies that cite Studio Ontology URIs (MUSICO, IoMusT, MusicoNet's `smi.owl`), such as `studio/device/Device`, `studio/mixer/Channel`, `studio/sigproc/ADC` and `studio/main/Transform`. None holds the files |
| Wayback Machine (CDX API) | Captures of the files the PURLs served: Event (2013), Timeline (2022), Keys (2021), Multitrack (2022), and a Chord draft (2009, not fetched). Under `studio/` it has nothing else but 404s. The Archive went "Temporarily Offline" during the search |
| [LOV](https://lov.linkeddata.es/dataset/lov/) | Dated copies harvested from the live PURLs: MO (2013-07-22), Event, Timeline, Keys and Chord (2007) |
| isophonics.net, the Studio Ontology page | Still live. It says "the full specification of this framework will be available here soon. Some modules are already available from the motools repository", and the only module there is Multitrack |
| prefix.cc | Nothing: its certificate has expired |

The Studio Ontology was not found, apart from Multitrack. Its device, connectivity, mixer,
microphone, signal-processing, edit and studio modules have no file anywhere that was searched.
The URIs later ontologies cite show they existed, but their definitions are not reconstructed
here.

## 2. Copies, pins and trust

Each file comes from its GitHub repository and is pinned by commit, so the registry's URL can't
change. Each was compared with an independent copy of what the namespace served, by term, kind,
label, parent and definition.

| Source | Commit | Compared with | Result |
|---|---|---|---|
| Music Ontology, Revision 2.1.5 | `e36df9f` (2013-10-14) | LOV, 2013-07-22 | The same in every term. The GitHub tip adds `vann:preferredNamespacePrefix` and rewords the description. Its README says master deployed to the site |
| Event, Revision 1.01 | `a03b03a` | Wayback, 2013 | Byte-identical |
| Timeline | `3528020` (2014-12-04) | Wayback, 2022; LOV, 2007 | The same in every term. Only the serialisation differs |
| Keys | `130976c` | Wayback, 2021 | The same in every term and value |
| Chord, Draft 1 | `b26a21e` | LOV, 2007-10-25 | The same 40 terms, with later definitions on GitHub. They fill "FIXME" placeholders and correct `sus2`, which LOV's copy calls "a suspended fourth chord". Which copy the PURL served last is unconfirmed |
| Multitrack | `50d65b4` | Wayback, 2022 | Byte-identical |

## 3. Licences

The licences differ by file, and two files state none.

| Source | Licence | Where it is stated |
|---|---|---|
| Music Ontology | CC BY 1.0 | The specification's header, for "the Music Ontology Specification and accompanying documentation". It "does not apply to… ontology terms". The definitions are documentation, so the file is treated as CC BY 1.0 |
| Event, Timeline, Chord | CC BY 3.0 | Each specification page, for the ontology and its documentation in RDF |
| Keys, Multitrack | BSD License, variant not named | Only the motools SourceForge project's declaration, which covers its repository. The files, their GitHub repositories and their namespaces state none |

Each folder keeps the original file unmodified, with a NOTICE that credits the authors, links
the licence and says where the licence comes from. Tim chose to import Keys and Multitrack under
the project's licence.

## 4. Which concepts.toml matches resolve

concepts.toml had 36 distinct `match` terms under the ten Queen Mary prefixes when the session
started. 23 resolved to an imported term at first, and 25 do after the corrections in §7. The 13
that didn't at first are these:

- The 11 Studio Ontology terms, `studio:`, `device:`, `mixer:` and `con:`, have no file.
- `multitrack:Clip` isn't in the file. The term is `multitrack:MediaClip`.
- `mo:media_type`, matched by `format`, is a level 1 MO term. Tim added it to the scope in the
  run review.

## 5. What each source is, and the scope

The Music Ontology is a domain source for music. Its core is a production chain of events: a
Composition produces a MusicalWork, an Arrangement takes a work and produces a Score, a
Performance takes a work or score and produces a Sound, and a Recording takes the sound and
produces a Signal. An AudioFile encodes a Signal. Each link is a sub-property of Event's `factor`
(what goes in) or `product` (what comes out), so the chain cascades. MO tags each term with a
level: level 1 is editorial and release information, level 2 is the production workflow. Tim
judged the production workflow useful. The scope is level 2, the level 1 terms the chain ends in
(`MusicalExpression`, `Signal`, `SignalGroup`, `derived_from`), the artefact link (`AudioFile`,
`Medium`, `MusicalItem`, `encodes`), `MusicArtist`, `sample_rate`, `bitsPerSample`, `channels`
`level` and, after the run review, `media_type`. Tim dropped the release-leaning level 2 terms (`Festival`, `Show`, `Genre`, `genre`,
`PublishedScore`, `PublishedLyrics`, `PublishedLibretto`, `event_homepage`). That is 74 of 239
terms. The 21 deprecated camelCase aliases are out. Tim keeps the taxonomy provisionally, and may
drop it if it conflicts with what the studio's own work finds.

The Event ontology is a domain-neutral model of an event, with its agents, factors, products,
place, time and sub-events. It carries MO's cascade. Tim doesn't like the names `factor` and
`product`, but kept them as published anchors to map his own labels to later. The scope is 10 of
21 terms, without the 11 inverses and old names.

The Timeline ontology models time: abstract timelines (a score's bars), relative ones (time from
0:00 of a take), physical ones (calendar time) and discrete ones (samples), with instants and
intervals on them and maps between them. A tempo map is a `TimeLineMap`, sync is a `ShiftMap`,
and an `OriginMap` dates a relative timeline, much as time-of-day timecode does. The windowing
terms serve audio analysis, such as detecting the key or tempo of a bounce. It has no bar, beat or
tempo map as such. The scope is all 66 terms.

The Keys ontology is a set of values: 30 keys (the 15 signatures, major and minor) and 18 notes,
with each key's tonic and mode. It matches data/theory/keys.toml's 15 signatures. It has no
written key and no key signature. The scope is all 53 terms.

The Chord ontology describes chord symbols in Christopher Harte's notation: root, bass, base
chord, and added or omitted degrees, with 17 named qualities, 4 accidentals, `noChord` and 21
notes in its own `chord/note/` namespace. Each quality's formula is an anonymous set of
intervals, which isn't imported, because Tim's chords.toml holds the formulas. It has no
voicings, shapes or function, and fewer qualities than the studio needs. Tim will build on it,
and the vocabulary from Scaler will be especially rich here. The scope is all 61 terms.

The Multitrack ontology describes a DAW project: tracks (audio, MIDI, automation, annotation,
video), clips, MIDI commands, automation and annotations. `signal` and `representationOf` link a
clip to MO's signal and performance. The file is an early draft: some terms have no definitions,
and it imports MO from a path on its author's own computer. The scope is all 30 terms.

## 6. Tim's design notes

The walk-through settled several points for the controlled vocabulary. They are notes for the
ontology model, which wasn't changed.

- A **recording** is the artefact, an audio file (MIDI comes later). The act of recording isn't
  worth a name. What adds value is naming the transformation by what happens, such as an overdub,
  a punch in or a comp. These are the studio actions studio-vocabulary §4.1 lists as a gap, and no
  source here fills it. `mo:Recording` could at most be a broad match for them.
- A **signal** exists only while it happens: the analogue signal in a cable, or the digital or
  MIDI stream during an event. It is the edge of an event in real time. MO's `Signal` is broader,
  an abstract expression that persists in every copy, so `signal` matches it closely, not exactly.
  MO's signal-to-signal links, such as `derived_from` and `remaster_of`, link recordings in Tim's
  model.
- **Sound** is physical sound, air-pressure waves. MO's `Sound` comes only from a performance.
  **Transducers**, such as microphones and speakers, convert between sound and an analogue
  electrical signal. No source found here has a transducer.
- An arrangement of a work is a transformation of artefacts, with no real-time signal.
- An **interval** is a scale interval: the distance in a scale, in degrees or half steps. It is
  Chord's `ScaleInterval` and `SemitoneInterval`. Timeline's interval is a time span.
- `keys:mode` is Tim's mode. Its "major" is Ionian and its "minor" is Aeolian, and Tim's modes add
  the rest.

**[Q-SD1]** How far does a performance go? Practising a part is one. Mixing may transform one.
Playback is one in law (performance rights), but MO's `Performance` takes only a work, a score
and instruments as inputs, never a recording. Tim's guess is that the studio will describe these
in more detail (playback, monitoring, transport), so the question may not matter.

## 7. Corrections for concepts.toml

These came out of the analysis. Tim approved all five in the run review. The first four were made
in commit `302642a`, and the fifth in `45b066c`. Tim then kept "sound" as an alt label on
`preset` (`6b875f5`), because it is a good everyday label for a patch.

- `timeline` matches `tl:OriginMap`, which was a misunderstanding. It should match `tl:TimeLine`.
- `region` matches `multitrack:Clip`, which doesn't exist. It should match `multitrack:MediaClip`.
- "sound" is an alt label on `signal`, where it doesn't fit Tim's definition of sound. It stays on
  `preset`, where it means a patch.
- The header gives the Studio Ontology's prefixes as `studio:`, `device:`, `con:`, `mixer:` and
  `multitrack:`. Its namespaces are under `http://purl.org/ontology/studio/` (`studio/device/`,
  `studio/mixer/`, `studio/multitrack#`), and only Multitrack's file was found.
- `mo:media_type` didn't resolve, because it was outside MO's scope. MO's scope now adds it.

## 8. Collisions

These terms share a label with one of Tim's, or a word, but mean something else. The prefix
settles each in data. In prose, say "MO recording" or "time interval".

| Term | Means in the source | Tim's term |
|---|---|---|
| `mo:Recording` | the act of recording | `recording`, the artefact |
| `mo:Arrangement` | the act of arranging | `arrangement`, which is closer to `mo:Score` |
| `mo:Composition` | the act of composing | `work` (alt "composition") |
| `mo:RecordingSession` | a set of performances and recordings | `session`, a DAW project. It is closer to `event`'s "session day" |
| `mo:Sound` | sound produced by a performance | sound as Tim defines it, and the alt label "sound" |
| `tl:Interval` | a time span | interval, a scale interval |
| `chord:Note`, `keys:Note` | two published note vocabularies | one note concept |
| `chord:seventh` | the dominant seventh | any seventh chord |

`mo:Track`, `mo:Record`, `mo:live` and `mo:Activity` collide too (with `track`, `function`,
`scope` and `prov:Activity`), but none of them was imported.

## 9. Judgements

The agent judged each term against concepts.toml, the song docs, data/theory and the inventory.
Tim pointed out that those are notes, not a controlled vocabulary, which is still being built from
the published terms, so the judgements say which terms curation would look at first and didn't
cut the scope. No term fills a gap the docs list: there are no section kinds, studio actions or
feel words in any source.

| Source | Terms | matches | mechanics | out of scope |
|---|---|---|---|---|
| Music Ontology | 239 | 33 | 3 | 203 |
| Event | 21 | 4 | 6 | 11 |
| Timeline | 66 | 24 | 15 | 27 |
| Keys | 53 | 52 | 0 | 1 |
| Chord | 61 | 61 | 0 | 0 |
| Multitrack | 30 | 26 | 2 | 2 |

The tables below keep the rows that aren't out of scope. Each says whether the term was imported.
`uv run scripts/ontologies.py analyse ID` regenerates the full table for a source, with every
term.

### 9.1 Music Ontology

MO's out-of-scope terms are the release and catalogue layer (media, release types, identifiers,
web links, membership), the credits and events outside the production chain, the `derived_from`
family (remix, sample, medley, remaster), and 24 old camelCase names.

| Term | Kind | Judgement | Why | Imported |
|---|---|---|---|---|
| `mo:Arrangement` | class | matches | arrangement: MO's is the event that produces the score | yes |
| `mo:AudioFile` | class | matches | recording (closeMatch today); also media-file | yes |
| `mo:Instrument` | class | matches | instrument-kind | yes |
| `mo:Instrumentation` | class | matches | orchestration (alt instrumentation) | yes |
| `mo:Lyrics` | class | matches | lyrics | yes |
| `mo:MusicArtist` | class | matches | artist; song docs' `artist:` field | yes |
| `mo:MusicalWork` | class | matches | work (exactMatch today) | yes |
| `mo:Orchestration` | class | matches | orchestration (alt instrumentation) | yes |
| `mo:Performance` | class | matches | performance (closeMatch today) | yes |
| `mo:RecordingSession` | class | matches | event (alt session day); not Tim's session, which is a DAW project | yes |
| `mo:Score` | class | matches | arrangement (closeMatch today) | yes |
| `mo:Signal` | class | matches | signal | yes |
| `mo:SignalGroup` | class | matches | stem: a set of signals from one session | yes |
| `mo:Transcription` | class | matches | transcription: MO's is the event that produces one | yes |
| `mo:arrangement_of` | property | matches | arrangement-of (closeMatch today) | yes |
| `mo:bpm` | property | matches | tempo; song docs' `tempo:` field | yes |
| `mo:derived_from` | property | matches | derived-from (closeMatch today) | yes |
| `mo:duration` | property | matches | absolute-time (alt duration) | no |
| `mo:instrument` | property | matches | instrument-kind | yes |
| `mo:key` | property | matches | concert-key; song docs' `key:` field | yes |
| `mo:level` | property | mechanics | annotation saying which MO level (core, 1, 2, 3) a term belongs to: a scope can use it | yes |
| `mo:licence` | property | mechanics | links a work to its licence; the song datasets could carry one | no |
| `mo:lyrics` | property | matches | lyrics | yes |
| `mo:media_type` | property | matches | format (closeMatch today) | no |
| `mo:meter` | property | matches | meter; song-model's meter | yes |
| `mo:performance_of` | property | matches | the performance → sound → recording → signal chain behind song, performance and recording | yes |
| `mo:produced_signal` | property | matches | the performance → sound → recording → signal chain behind song, performance and recording | yes |
| `mo:produced_sound` | property | matches | the performance → sound → recording → signal chain behind song, performance and recording | yes |
| `mo:recorded_as` | property | matches | the performance → sound → recording → signal chain behind song, performance and recording | yes |
| `mo:recording_of` | property | matches | the performance → sound → recording → signal chain behind song, performance and recording | yes |
| `mo:sample_rate` | property | matches | sample rate, named in the inventory and Console notes | yes |
| `mo:signal` | property | matches | signal | no |
| `mo:singer` | property | matches | voice (alt singer) | yes |
| `mo:tempo` | property | matches | tempo; song docs' `tempo:` field | yes |
| `mo:time` | property | matches | signal → its timeline | no |
| `mo:uuid` | property | mechanics | parent of every identifier property | no |

### 9.2 Event

| Term | Kind | Judgement | Why | Imported |
|---|---|---|---|---|
| `event:Event` | class | matches | event (exactMatch today) | yes |
| `event:Factor` | class | mechanics | provenance-shaped: who took part, what was used, what came out (PROV-O's wasAssociatedWith, used, wasGeneratedBy) | yes |
| `event:Product` | class | mechanics | provenance-shaped: who took part, what was used, what came out (PROV-O's wasAssociatedWith, used, wasGeneratedBy) | yes |
| `event:agent` | property | mechanics | provenance-shaped: who took part, what was used, what came out (PROV-O's wasAssociatedWith, used, wasGeneratedBy) | yes |
| `event:factor` | property | mechanics | provenance-shaped: who took part, what was used, what came out (PROV-O's wasAssociatedWith, used, wasGeneratedBy) | yes |
| `event:literal_factor` | property | mechanics | provenance-shaped: who took part, what was used, what came out (PROV-O's wasAssociatedWith, used, wasGeneratedBy) | yes |
| `event:place` | property | matches | event → where; the inventory's places | yes |
| `event:product` | property | mechanics | provenance-shaped: who took part, what was used, what came out (PROV-O's wasAssociatedWith, used, wasGeneratedBy) | yes |
| `event:sub_event` | property | matches | event: a take or mix pass inside a session day | yes |
| `event:time` | property | matches | event → when, on a timeline | yes |

### 9.3 Timeline

| Term | Kind | Judgement | Why | Imported |
|---|---|---|---|---|
| `tl:AbstractInstant` | class | matches | marker: an instant on a song-bar or clock timeline | yes |
| `tl:AbstractInterval` | class | matches | section-occurrence: a span of song bars | yes |
| `tl:AbstractTimeLine` | class | matches | song-bar (closeMatch today) | yes |
| `tl:Instant` | class | matches | marker: an instant on a song-bar or clock timeline | yes |
| `tl:Interval` | class | matches | section-occurrence: a span of song bars | yes |
| `tl:OriginMap` | class | matches | timeline (closeMatch today) | yes |
| `tl:RelativeInstant` | class | matches | marker: an instant on a song-bar or clock timeline | yes |
| `tl:RelativeInterval` | class | matches | section-occurrence: a span of song bars | yes |
| `tl:RelativeTimeLine` | class | matches | absolute-time (closeMatch today) | yes |
| `tl:ShiftMap` | class | matches | sync (line up, align): one timeline shifted against another | yes |
| `tl:TimeLine` | class | matches | timeline | yes |
| `tl:TimeLineMap` | class | matches | timeline-map, tempo-map | yes |
| `tl:at` | property | matches | where a section occurrence or marker sits | yes |
| `tl:atDate` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:atDateTime` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:atDuration` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:atInt` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:atReal` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:atYear` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:atYearMonth` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:beginsAt` | property | matches | where a section occurrence or marker sits | yes |
| `tl:beginsAtDateTime` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:beginsAtDuration` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:beginsAtInt` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:delay` | property | matches | sync (line up, align): one timeline shifted against another | yes |
| `tl:domainTimeLine` | property | matches | timeline-map, tempo-map | yes |
| `tl:duration` | property | matches | absolute-time (alt duration) | yes |
| `tl:durationInt` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:durationXSD` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:end` | property | matches | where a section occurrence or marker sits | yes |
| `tl:endsAt` | property | matches | where a section occurrence or marker sits | yes |
| `tl:endsAtDateTime` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:endsAtDuration` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:endsAtInt` | property | mechanics | how a position is written: as an integer, a float, an xsd:duration or a date | yes |
| `tl:onTimeLine` | property | matches | timeline | yes |
| `tl:origin` | property | matches | timeline (closeMatch today) | yes |
| `tl:rangeTimeLine` | property | matches | timeline-map, tempo-map | yes |
| `tl:start` | property | matches | where a section occurrence or marker sits | yes |
| `tl:timeline` | property | matches | timeline | yes |

### 9.4 Keys

| Term | Kind | Judgement | Why | Imported |
|---|---|---|---|---|
| `keys:A` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:AFlat` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:AFlatMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:AFlatMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:AMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:AMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:ASharp` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:ASharpMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:B` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:BFlat` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:BFlatMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:BFlatMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:BMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:BMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:C` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:CFlat` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:CFlatMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:CMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:CMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:CSharp` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:CSharpMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:CSharpMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:D` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:DFlat` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:DFlatMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:DMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:DMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:DSharp` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:DSharpMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:E` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:EFlat` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:EFlatMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:EFlatMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:EMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:EMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:F` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:FMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:FMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:FSharp` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:FSharpMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:FSharpMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:G` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:GFlat` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:GFlatMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:GMajor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:GMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:GSharp` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:GSharpMinor` | individual | matches | a key (CMajor) or note (FSharp) value; data/theory/keys.toml | yes |
| `keys:Key` | class | matches | concert-key (closeMatch today) | yes |
| `keys:Note` | class | matches | a note name, as data/theory spells them | yes |
| `keys:mode` | property | matches | mode: major is Ionian and minor is Aeolian; Tim's modes add the rest | yes |
| `keys:tonic` | property | matches | concert-key's tonic; data/theory/keys.toml | yes |

### 9.5 Chord

| Term | Kind | Judgement | Why | Imported |
|---|---|---|---|---|
| `chord:Chord` | class | matches | chord-symbol (closeMatch today) | yes |
| `chord:ChordEvent` | class | matches | chord (closeMatch today): a chord played at a time | yes |
| `chord:Interval` | class | matches | scale interval: a degree with a modifier, as in data/theory/chords.toml's formulas (1, b3, 5) | yes |
| `chord:Modifier` | class | matches | scale interval: a degree with a modifier, as in data/theory/chords.toml's formulas (1, b3, 5) | yes |
| `chord:Natural` | class | matches | a note name, as data/theory spells them | yes |
| `chord:Note` | class | matches | a note name, as data/theory spells them | yes |
| `chord:ScaleInterval` | class | matches | scale interval: a degree with a modifier, as in data/theory/chords.toml's formulas (1, b3, 5) | yes |
| `chord:SemitoneInterval` | class | matches | a scale interval counted in half steps | yes |
| `chord:aug` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:base_chord` | property | matches | the parts of a chord symbol; bass is the slash chord | yes |
| `chord:bass` | property | matches | the parts of a chord symbol; bass is the slash chord | yes |
| `chord:chord` | property | matches | chord (closeMatch today): a chord played at a time | yes |
| `chord:degree` | property | matches | scale interval: a degree with a modifier, as in data/theory/chords.toml's formulas (1, b3, 5) | yes |
| `chord:dim` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:dim7` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:doubleflat` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:doublesharp` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:flat` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:hdim7` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:interval` | property | matches | scale interval: a degree with a modifier, as in data/theory/chords.toml's formulas (1, b3, 5) | yes |
| `chord:maj` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:maj6` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:maj7` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:maj9` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:min` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:min6` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:min7` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:min9` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:minmaj7` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:modifier` | property | matches | scale interval: a degree with a modifier, as in data/theory/chords.toml's formulas (1, b3, 5) | yes |
| `chord:natural` | property | matches | a note name, as data/theory spells them | yes |
| `chord:ninth` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:noChord` | individual | matches | N.C. on a chart | yes |
| `note:A` | individual | matches | a note, as data/theory spells them | yes |
| `note:Ab` | individual | matches | a note, as data/theory spells them | yes |
| `note:As` | individual | matches | a note, as data/theory spells them | yes |
| `note:B` | individual | matches | a note, as data/theory spells them | yes |
| `note:Bb` | individual | matches | a note, as data/theory spells them | yes |
| `note:Bs` | individual | matches | a note, as data/theory spells them | yes |
| `note:C` | individual | matches | a note, as data/theory spells them | yes |
| `note:Cb` | individual | matches | a note, as data/theory spells them | yes |
| `note:Cs` | individual | matches | a note, as data/theory spells them | yes |
| `note:D` | individual | matches | a note, as data/theory spells them | yes |
| `note:Db` | individual | matches | a note, as data/theory spells them | yes |
| `note:Ds` | individual | matches | a note, as data/theory spells them | yes |
| `note:E` | individual | matches | a note, as data/theory spells them | yes |
| `note:Eb` | individual | matches | a note, as data/theory spells them | yes |
| `note:Es` | individual | matches | a note, as data/theory spells them | yes |
| `note:F` | individual | matches | a note, as data/theory spells them | yes |
| `note:Fb` | individual | matches | a note, as data/theory spells them | yes |
| `note:Fs` | individual | matches | a note, as data/theory spells them | yes |
| `note:G` | individual | matches | a note, as data/theory spells them | yes |
| `note:Gb` | individual | matches | a note, as data/theory spells them | yes |
| `note:Gs` | individual | matches | a note, as data/theory spells them | yes |
| `chord:root` | property | matches | the parts of a chord symbol; bass is the slash chord | yes |
| `chord:semitone_interval` | property | matches | a scale interval counted in half steps | yes |
| `chord:seventh` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:sharp` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:sus2` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:sus4` | individual | matches | a chord quality (min7) or accidental, as data/theory/chords.toml has | yes |
| `chord:without_interval` | property | matches | scale interval: a degree with a modifier, as in data/theory/chords.toml's formulas (1, b3, 5) | yes |

### 9.6 Multitrack

| Term | Kind | Judgement | Why | Imported |
|---|---|---|---|---|
| `multitrack:Annotation` | class | matches | marker: labels on a track | yes |
| `multitrack:AnnotationTrack` | class | matches | marker: labels on a track | yes |
| `multitrack:AudioClip` | class | matches | region (alt clip); concepts.toml names it multitrack:Clip, which the file doesn't have | yes |
| `multitrack:AudioTrack` | class | matches | track (MediaTrack is today's closeMatch) | yes |
| `multitrack:AutomationEvent` | class | matches | automation, of a parameter | yes |
| `multitrack:AutomationParameter` | class | matches | automation, of a parameter | yes |
| `multitrack:AutomationTrack` | class | matches | automation, of a parameter | yes |
| `multitrack:Envelope` | class | matches | automation, of a parameter | yes |
| `multitrack:MIDICommand` | class | matches | MIDI on a MIDI track | yes |
| `multitrack:MediaClip` | class | matches | region (alt clip); concepts.toml names it multitrack:Clip, which the file doesn't have | yes |
| `multitrack:MediaTrack` | class | matches | track (MediaTrack is today's closeMatch) | yes |
| `multitrack:MidiTrack` | class | matches | track (MediaTrack is today's closeMatch) | yes |
| `multitrack:MultitrackProject` | class | matches | session (closeMatch today) | yes |
| `multitrack:ProjectTrack` | class | matches | track (MediaTrack is today's closeMatch) | yes |
| `multitrack:annotation` | property | matches | marker: labels on a track | yes |
| `multitrack:automationEvent` | property | matches | automation, of a parameter | yes |
| `multitrack:clip` | property | matches | region (alt clip); concepts.toml names it multitrack:Clip, which the file doesn't have | yes |
| `multitrack:envelope` | property | matches | automation, of a parameter | yes |
| `multitrack:functionOf` | property | matches | automation, of a parameter | yes |
| `multitrack:inProject` | property | matches | track (MediaTrack is today's closeMatch) | yes |
| `multitrack:inTrack` | property | matches | region (alt clip); concepts.toml names it multitrack:Clip, which the file doesn't have | yes |
| `multitrack:label` | property | mechanics | no definition; a label and a value on an annotation or automation event | yes |
| `multitrack:midiCommand` | property | matches | MIDI on a MIDI track | yes |
| `multitrack:parameter` | property | matches | automation, of a parameter | yes |
| `multitrack:representationOf` | property | matches | a clip → the performance it captures | yes |
| `multitrack:signal` | property | matches | signal | yes |
| `multitrack:track` | property | matches | track (MediaTrack is today's closeMatch) | yes |
| `multitrack:value` | property | mechanics | no definition; a label and a value on an annotation or automation event | yes |
