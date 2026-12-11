# Song data model

> 🚧 This is a proposal (2026-12-06), not a decision. It sits with the rest of the ontology work
> in [docs/ontology/](README.md). Recommendations are marked as such, and every choice Tim hasn't
> made yet is an open question in [§8](#8-open-questions), numbered after
> [model §12](model.md#12-open-questions) (Q18 onwards) so they can move there later.

This doc explores how the studio application will manage the master record of a "song", and the basis for how each `device` interprets the components of a song. In the studio, songs are user-level data. They are the works that the user is writing, performing, or recording. A song is an abstraction in data describing the music, such as music theory and notation concepts like time signature, key, chord progressions, orchestration, and arrangement. We can think of this as notation - an abstract description of the music. It is also a relational component that points to the files that are used to render the song in devices. For example, an agent looking up a song would be able to find its DAW session files as well as all of the audio and other files associated, notation files like chords charts and lyrics or tablature, user presets for devices such as virtual instruments or effects, or midi files that can serve as both notation and tracks in DAWs and other devices. 


Claims are marked ✅ documented · 👁 observed in files · 🔶 inferred · 🧪 tested (with date) ·
❓ to test.

## 1. Current state and goal

Several ad-hoc features have been explored, and some even built, but they exist across many different docs and data sources. We want to align these efforts with the work in the [studio vocabulary](../research/studio-vocabulary.md) and the [studio device architecture](../research/studio-device-architecture.md), and migrate these ad-hoc efforts into the right data objects.

This doc should cover how we derive and store the data related to a "song", and how a song can be both an abstract description of the music that serves as the source of truth for device-level data, and a writing, performing and recording project that agents can orchestrate across devices.

The doc runs from concepts to infrastructure. §2 sets out the concepts, §3 what exists today, §4 the proposed song dataset and its records, §5 how the records translate to devices, §6 the migration plan, §7 what the current data shows, and §8 the open questions.

## 2. Concepts

The following is the current state of where we've landed on some concepts. These were all derived from need and memory, and this has not yet been subjected to looking at published taxonomies or our device data, so we should consider this a draft of the work we've done and our thinking, but not the final decisions.

### 2.1 The studio, music production and the song

At the highest level, this repo and project is about enabling agents to assist the user in using their `studio` (a collection of devices with connections) to write, perform, and record music. The unit of work or output is the "song", so when musical work is being done in the studio, this work will be on songs. Musical work is the job of the execution persona, the skilled studio engineer and producer in the [device architecture](../research/studio-device-architecture.md#4-runtime).

All of this comes under the rubric of "music production".

- **Writing**. Writing is the creative activity of creating a song. It can be written down as words or notation, and this can live completely outside the studio or any devices, or more often it is done using the studio as a tool. 
- **Perform** is a human performing music with an instrument. A song can be performed without the studio, but our use-cases focus on using the studio. This can be rehearsal to get a part solid for a recording, or it can be part of the writing process. It can be rehearsal for live performance or getting more proficient on instrument. 
- **Recorded** Recording is performing and recording the result. We separate performing and recording, because is simpler: it's a device's write function, turning some input into a file
  that can be played back (an audio file, a MIDI recording). It almost always happens while
  playback is running, as when Tim sings over the backing in Logic. The recording is a file
  like any other, with `derived_from`, ready for a device to read.
- **Mixing** Mixing is processing multiple tracks which represents different performances on instruments into a single file that is consumed just for listening - it is, except for mastering, the final stage, although mixing will be done at many stages of production to listen to and understand a work in progress.   
- **Sound Design** is using the studio to craft a certain sound, separate from the abstract notes, key, etc. This is making an instrument aurally sound a certain way using effects or other studio techniques.

### 2.2 Song, version, Work and arrangement

The following is our first crack at understand the main song entities - that is - "what is a song"?

- A **song** is the working unit: what we open to write, rehearse and record. It has a title or
  working title, it's always a work in progress, and it has its own key, song structure,
  arrangements, adaptations and song dataset.
- A **version** is one way of doing a song (Tim, 2026-12-07). It can keep all of the song's data
  and differ only in how it's performed, or change song data such as tempo, key, song structure
  or orchestration. It's the everyday sense of "version", and the industry's (remix, edit,
  release) is out of scope. Every song has at least one version. A version that changes no song
  data is a different performance, and it points to the DAW project or mixed audio file that
  holds it. This brings back a lighter Version than model v0.5's, which stood between the Work
  and the song; here the song stays the working unit and has versions.
- A **Work** (model §5) is the composition, melody, harmony and words, whoever wrote it. It stays
  in the background: it matters for credits, for covers and for linking two songs that share it.
  This follows industry usage (MusicBrainz Work, the copyright "musical work"). A **cover** is a
  song whose Work someone else wrote.


"Project" keeps two meanings, so it's always qualified: a **Project** (model §5) is an act such as
Hot Fog or one-man-band, and a **DAW project** is a Session (a `.logicx`).

A song Tim wrote can be played by more than one Project, or exist as a demo and an album take: a
Hot Fog version and a one-man-band version, for example. Tim hasn't decided whether those are two
songs that share a Work or one song with two versions. Tim's answer (2026-12-07) is two versions
of one song, though no song is shared between Projects today. Either way each needs its own key,
song structure and adaptations where they differ, and facts about the Work (title, writers, the
canonical lyrics) are shared. That choice, and where the Work's record lives when the song sits in
two Projects' folders, is **[Q36]**.

Inside one song, the composer tries out several **arrangements** while it's under construction
(Tim, 2026-12-06). An arrangement is the umbrella for **song structure** (sections, order, bar counts) and
**orchestration** (who plays which line, and each part's arrangement role), as in model §4.4. A
trial arrangement can change the song structure, so it may need its own lead sheet; how candidates are
stored, and when one becomes a song of its own, is **[Q46]**.

| Entity | Status | Where it's defined today |
|---|---|---|
| Song | revised: the working unit; replaces Version (Tim, 2026-12-06) | model §5 Song |
| Work | exists, in the background | model §5 Work |
| Song dataset | **new** (Tim, 2026-12-06) | the song folder `music/<project>/<song>/`; its items are Files (model §6.11) |
| Lead sheet | **new** (name open, **[Q18]**) | — |
| Section, song structure | **new** | Song `structure` (one line in model §5); song docs' Structure tables |
| Song time (song bar, beat) | **new** | anticipated in model §1 ("Musical position") and roadmap item 9 (timelines) |
| Meter, tempo | exist as Song properties, revised | model §5 Song; song doc frontmatter |
| Chord, chord symbol | **new** as entities | chord qualities and symbols in [chords.toml](../../data/theory/chords.toml) |
| Voicing, shape | **new** as entities | guitar shapes in [voicings.toml](../../data/theory/voicings.toml) |
| Key, scale | key exists (concert key), scale **new** to the model | model §4.4; [key-analysis.md](../theory/key-analysis.md); [scales.toml](../../data/theory/scales.toml), [modes.toml](../../data/theory/modes.toml) |
| Concert key, written key | exist | model §4.4; [docs/theory/README.md](../theory/README.md) |
| Transposition | **new** | implicit in `tunings.toml` (`offset_from_standard`) and the writers' `--capo` |
| Adaptation | exists as a draft song-doc field, **new** to the model | song doc `adaptations`; docs/theory/README.md |
| Part | **new** to the model | [key-analysis.md](../theory/key-analysis.md) "Levels"; `theory.py part` |
| Transcription | **new** term for an existing Document kind | model §5 Document (facets `tab`, `performance`, `staff`) |
| Chart | exists as a Document | model §5 Document (facets `chords`, `words`) |
| Track | decided (Tim, 2026-12-06): anything in a device that records or plays back music from a file | model §4.3, §6.15 |
| Instrument (kind; physical; virtual) | decided (model v0.5): instrument kind, virtual instrument | model §4.5 (instrument kinds), §6.1 Device, §6.5 Unit |
| Plug-in | decided (model v0.5): a form of a Device, hosted by a DAW or another plug-in | model §6.1 (`forms`, `hosts`), §6.15 (plug-in instance) |
| Preset | exists | model §6.4 |
| DAW project | exists as **Session** | model §5 Session |
| Timeline (with where song bar 1 falls on it) | **new** (Tim, 2026-12-06) | Car's `start_bar` |

### 2.3 Key, transposition and adaptation

These stay as model §4.4 defines them. The **concert key** is the key the song sounds in. The
**written key** ("writing key" is an `alt`) is the key one player's hand plays, as if the capo
were the nut and the tuning standard.

The concert key is canonical. It belongs to the song (the one we're working on), and the song
dataset records it as the song doc's `key`. A written key belongs to one instrument's adaptation
(capo or tuning) within the song. The Work has no fixed key: the key of the original record is
a fact about that recording (Tim, 2026-12-06).

A **transposition** is the interval between what a player or program is given and what sounds.
It comes from several places, and the arithmetic is the same for each: written = concert −
transposition.

| Source of transposition | Layer | Example |
|---|---|---|
| capo | notation (adaptation) | Car capo 3: +3, E minor shapes |
| tuning | notation (adaptation) | Mama half step down: −1, E major shapes |
| a software instrument's own transpose | studio | EZkeys Instrument → Tuning → Semitone +1 (Car) |
| a plugin's transpose of its chords | studio | Scaler Semi; Guitar Pro "relative tonality" |
| a DAW region's transpose | studio | Logic region Transpose (the "Bass (+12)" on import) |

An **adaptation** is one way an instrument plays the song: the instrument kind, its tuning,
its capo, the written key that follows from them, and the chart or shapes it uses. It's on the
notation side: it describes a player's view, not a program. Today's song docs also list `scaler` and
`ezkeys-rhodes-capo1` as adaptations. Under this proposal those are presets, Files with device fields (§4.4), and the
EZkeys "capo 1" is an instrument transpose of +1 that happens to land on the capo 1 written key.

### 2.4 Song structure, song time and timelines

A **section** is a named passage of a song with its own chords: verse, chorus, pre-chorus,
bridge, interlude, solo, intro, outro. It has a `kind` (from a small reference list) and a
label as Tim says it. A section is defined once and can occur several times.

The **song structure** is the ordered list of section occurrences that makes up the song: Verse 1,
Chorus, Interlude, Verse 2… Each occurrence names its section and can give its own label
("Verse 2") and the bar it should start on, which a check confirms. Mama's song structure uses its Verse
section four times. Car's two verses are different sections, because Verse 2 plays different
voicings and is half the length.

**Song time** counts bars and beats from the song's own start: song bar 1 is the first bar of
the song structure, and a pickup is bar 0. A beat is a quarter note, which is what MIDI, Scaler, EZkeys and
SD3 all count in. Song time belongs to the song, not to any recording or project: Mama's song
bars happen to equal its MIDI and Logic bars, but its GP5 runs 2 bars behind from the solo on.

There are two kinds of bar number, and every agent has to say which it means (Tim, 2026-12-06).
A **song bar** is canonical: it counts the arrangement's song structure from 1, in the lead sheet,
with no device involved. Every other bar number is a bar on a **timeline**: the time axis of a
device that has tracks or loops, with its own bars and beats counted from its own start (Tim,
2026-12-06). "Bar 11" means nothing until it says which. The everyday picture is a Guitar Pro file
next to a Logic project (Tim, 2026-12-06): the GP file numbers the song as written from bar 1,
while Logic has the song sitting somewhere on its timeline, after count-ins, pre-roll or an intro
region. Song bars are the GP side and Logic's own bars the other. A GP file is only a stand-in for
song bars when its structure matches the arrangement's; Mama's GP5 transcribes the record and
drifts 2 bars from the solo on, so it gets a bar map like any other timeline. Where song bar 1
falls is a property of each timeline (§4.4): on Car's Logic timeline it's bar 11. Song bars are
per arrangement, so a trial arrangement that changes the song structure has its own
(**[Q46]**). The name for song bars is **[Q48]**.


Timelines also nest. Scaler's Main Track and an EZkeys Song Track inside Logic count against
Logic's bars, so the agent chains the timelines: song bar → Logic bar → plug-in position.

The **meter** (time signature) is set for the song and can change at a bar: Mama has one 2/4 bar
at song bar 62. Bars in the lead sheet are counted with it, so no writer has to assume 4/4.

The **reference tempo** is the tempo a source gives for each section, such as the Car tab's 67,
78, 86 and 87. It's a music fact for playing and checking. The actual timing is a tempo map
(below).

**Absolute time** is the third time base: minutes and seconds from the start (Tim, 2026-12-06).
It isn't stored; it's computed from song bars, the meter and the tempo. An arrangement of N bars of
4/4 at a steady 130 bpm lasts N × 4 × 60 ÷ 130 seconds, so 80 bars take about 2:28. It follows
that two arrangements with the same bars, sections and meter but different durations must differ
in tempo somewhere: a different tempo, a tempo change, a ritardando, a fermata or a free-time
passage. The duration is a check, not a fact to keep in step by hand. Seconds are also how
recordings and bounces are addressed, so absolute time is the bridge from song
bars to audio: the recording's length against the lead sheet's computed length shows
whether the tempo map is complete.

The computed length is nominal. A **recording** is an audio file of a song. For a cover, the
recording of the song we're covering (usually the original record) is loaded into a device, as
audio on a track in a Session, to analyze and learn it. It rarely matches any documentation exactly: players
push and drag, tabs and charts round the tempo, and transcriptions quantize (Tim, 2026-12-06).
Song bars only line up with it once it's tempo-mapped, which is what was done in Car's Logic
project with Smart Tempo. That mapping, song bar and beat → seconds, is the **tempo map**, the
generic term (Tim, 2026-12-06). It's the one place where absolute time is measured rather than
computed. A tempo map is always of something: a recording's tempo map is a fact about that
recording, not about the arrangement, so a live take or our own album recording gets its own. A
DAW's tempo map (Logic's Global Tempo track, Smart Tempo) is the same thing inside a Session,
where it maps the bars on the Session's timeline to seconds; Car's Logic tempo map follows the record's.
A tempo map can be saved as part of a MIDI file (Tim, 2026-12-06): a Standard MIDI File's tempo
and time-signature meta events (on the first track of a type 1 file) are exactly a tempo map, so a
MIDI file with no notes is a portable one that Logic, Guitar Pro and the plug-ins can all read.
Logic can also write its tempo into exported audio files (*Include Tempo Information* ✅, UG
L6825). Where a recording's tempo map lives is **[Q33]**.

| Time base | Counts | Stored where | Example |
|---|---|---|---|
| Song bar | bars and beats from the arrangement's song bar 1 | the lead sheet | Car song bar 1 |
| Timeline | bars and beats on one device's timeline, from its own start | the device's file, with where song bar 1 falls on it | Logic bar 11 |
| Absolute time | seconds from the start of the arrangement, or of a recording | nominal: computed from song bars, meter and tempo; actual: a tempo map | 80 bars at 130 bpm ≈ 2:28; Car's record via Smart Tempo |

Each timeline counts from its own start, and each records where song bar 1 falls on it in its own way. For example, these are the timelines Car touches today:

| Timeline | Starts counting at | Where song bar 1 falls | Car today |
|---|---|---|---|
| Lead sheet | song bar 1 (pickup bar 0) | itself | 1 |
| DAW Session (Logic, LUNA, Ableton) | the project's bar 1 | `song_bar_1` in the Session record | Logic bar 11 (beat 40) |
| Scaler 3 Main Track, with DAW Sync | the host's bar | where it falls on the host Session's timeline ✅ (setup) | follows Logic bar 11 |
| Scaler 3 Sketch Lane | the lane's first slot | none: a lane is a loop of slots, not song time | — |
| EZkeys / SD3 Song Track | the plug-in's own bar 1 | the loop's `Offset` | `Offset 0` today |
| Guitar Pro file | the file's bar 1 | a bar map in the descriptor's parts index; it can drift | Mama's GP5: 2 bars behind from the solo |
| MIDI file | the file's bar 1 (the writer chooses) | the writer's `--start-bar`, printed in its report | `car-sections.mid`: written for Logic bar 11, so its file bar 11 is song bar 1 🔶 (the script defaults to the spec's `start_bar = 11`) |

### 2.5 Parts, transcriptions, tracks and instruments

A **part** is one line in the song: drums, bass, rhythm guitar, lead guitar, keys,
lead vocal, melody. It's a notation-side thing and is the level where key-analysis reads a
part's centre and mode. A part's content can come from a transcription track, from the lead
sheet's chords and voicings (a block-chord part), or from Tim playing it.

A **transcription** is a Document that holds parts as notes: a Guitar Pro file or a MIDI file,
usually someone else's work. The parts index in the song doc says which transcription track is
which part, and how the transcription's bars map onto song bars (Mama's GP5: equal to bar 44,
then 2 behind) 🔶.

A **track** is anything in a device that records or plays back music from a file: a lane on a
tape machine or in a DAW, a track in a Guitar Pro file, SD3's or EZkeys' Song Track (Tim,
2026-12-06). In a DAW, a track feeds a channel. Bare "track" means this, and each product has its
own term for it:

| Term | Layer | Means |
|---|---|---|
| **track** (reference) | studio | anything in a device that records or plays back music from a file |
| Logic *track* | solution (Logic Pro) | a lane in a Session that holds regions and feeds a channel strip; Tim's template has a track named *Song* for sections and chords |
| GP *Track* | solution (Guitar Pro) | one instrument's staff in a file, with its own tuning and capo; maps to a part |
| MIDI *track* | solution (SMF format) | a chunk of events in a MIDI file; maps to a part or, in `sections_mid.py` output, to a section |
| Scaler *Main Track* | solution (Scaler 3) | the Arrange page timeline (data/setup/scaler-3.md §3) |
| EZkeys / SD3 *Song Track* | solution (Toontrack) | the plug-in's own arrangement timeline of MIDI loops |
| Logic *Chord track* | solution (Logic Pro 11) | the global track of chords that Session Players follow ✅ (User Guide, "Global Chord track and region chords") |

An **instrument**, in the reference sense, is a kind of sound source a part is written for:
guitar, bass, piano, Rhodes, organ, drums (MusicBrainz Instrument). A **physical instrument** is
a Unit (one of Tim's guitars), and its tuning is part of its State. A **software instrument** is
a Unit of a software Device (model §6.1), such as EZkeys 2 with Soul Roads One or SD3 with the *Yamaha for
midi* kit, and its transpose is a Parameter. An adaptation names an instrument kind and can name
a Unit.

### 2.6 Chords, voicings, keys and scales

A **chord** in the lead sheet is a chord symbol placed at a position in song time. Its length isn't a fact about the chord: it lasts until the next change, and where changes fall is time and rhythm (§2.7).

A **chord symbol** is a chord's name: root, quality and extensions from
[chords.toml](../../data/theory/chords.toml), plus an optional bass after `/` (`Bb5/F`, `Cm/G`,
`Absus2`). It fixes the pitch classes and the bass, not the octaves. Symbols are always in concert
pitch in the lead sheet.

A **voicing** is the actual pitches one part plays for a chord symbol: which octaves, which
doublings, which notes left out. Car's verse voicing of `Bb5/F` is F2 Bb2 F3. A voicing is a music
fact of the part that plays it, and it can change by section (Car's verse plays close voicings,
its second verse barre chords).

A **shape** is a voicing's fingering on a fretted instrument, as frets on a given tuning and capo
(`113xxx`). It belongs to an adaptation (§2.3). The same voicing has a different shape, or none,
on another adaptation. Today's progression files and `voicings.toml` store shapes and call them
voicings.

A **key** is a tonal home: a tonic plus a mode ("G minor"), which also fixes the key signature
([keys.toml](../../data/theory/keys.toml)). The song key is the concert key in the song doc. A
section can centre somewhere else without changing the song key, as
[key-analysis.md](../theory/key-analysis.md) "Levels" sets out; the lead sheet can record a
section's centre when it differs.

A **scale** is a set of pitch classes on a root (G natural minor, G harmonic major). The key
implies a default scale. A section can name another one when the chords call for it, as The
Killing Moon's chorus does (G major with E♭) 🔶. Scaler's `scaleId` is a plugin setting chosen from
the key or scale, not the scale itself.

### 2.7 Layers on the time grid

The music of a song is a set of layers placed on one shared time grid (Tim, 2026-12-06). Two layers relate only through when their events fire on the
grid, so a chord's length, a word under a chord and a kick on a chord change are all facts about
time, not about chords or words.

| Layer | Holds | Events | Today |
|---|---|---|---|
| Time grid | meter and its changes, tempo, bars, sections and song structure | bars, beats, section starts | sections and bar counts only; 4/4 assumed; tempo in comments |
| Harmony | chord symbols, no notes | a chord change at a position; a chord lasts until the next change | chords with lengths (`chord:beats`) |
| Rhythm | where changes really fall (pushes, anticipations), feel (straight or swung, eighths, sixteenths or triplets), backbeat, a section's comping or strum pattern | onsets and accents relative to the grid | nothing; pushes are moved onto the beat, strum patterns are text in charts |
| Parts | each instrument's notes, and words for the vocal part | notes and syllables at positions | in transcriptions only |

Several devices can store chord information aligned to the time grid. Scaler, EZkeys and EZbass keep a chord layer
with timing but no notes, and their grooves and performances are MIDI that follows it. Logic keeps
the grid and the harmony as global tracks (Signature, Tempo, Arrangement and Marker, Chord), and
its Session Players follow the Chord track. SD3 has the grid and grooves but no harmony. EZbass has
no setup doc or mirrored manual yet, so its fit is ❓.

Lyrics are also song components, and the vocal part's events are syllables at positions, and pitches
form the melody. "This chord over this word" is the harmony layer and the vocal part
firing together, so it's derived from the grid, not stored in a chart. A source often knows a
word's timing only as an order ("under Gm"), not a position, and the data records which it is.

Guitar Pro's own format has nearly this shape 👁 2026-12-06 (`score.gpif` in Mama's and Some
Might Say's `.gp` files):

| Layer | In a GP file |
|---|---|
| Time grid | `MasterBars`, shared by every track: `Time` per bar (Mama: 70 bars of 4/4 and one of 2/4), `Key`, `Section`, `Repeat`, `DoubleBar`; tempo in `MasterTrack` › `Automations` |
| Harmony | no song-level layer: each track has its own `ChordCollection` (Some Might Say: 15 chords, all on the Overdriven Guitar track) |
| Rhythm | inside each part's beats (`Rhythm`, `Dynamic`) |
| Parts | `Tracks` with instrument, `Tuning`, `CapoFret`, partial capo and a notation `Transpose`; every note stores `ConcertPitch`, `TransposedPitch`, `String` and `Fret`, so pitch and shape sit side by side |
| Instrument technique | note properties such as `Bended` (with its curve), `Slide`, `HopoOrigin`, `PalmMuted`, `Harmonic`, `LetRing`; drum `InstrumentArticulation` |
| Words | the vocal track's `Lyrics` lines, syllables hyphenated, laid onto that track's notes from an `Offset` bar (Some Might Say: "Some mi-ght say that sun-shine…") |

So GP is a good test ground, but it stays a source. Its harmony belongs to one part, and it has
no place for provenance, unknowns or more than one adaptation per track. Instrument technique
(bends, slides, palm mutes, drum articulations) is part-level detail that this proposal leaves in
the transcriptions for now.

### 2.8 Sources per layer

Each kind of source is strongest for different layers, so sources are ranked per layer, the way
[key-analysis.md](../theory/key-analysis.md#sources) already ranks them for the key. The facts in
the lead sheet say which source they came from, and a disagreement between sources goes to Tim.

| Layer | Best evidence, in order | Notes |
|---|---|---|
| Meter, bars, downbeats | MIDI and GP time signatures; the drum track (backbeat on 2 and 4, crash on 1) | the drums show where bar lines really fall, and catch a pickup or a 2/4 bar |
| Tempo | Logic's Smart Tempo map of the record (observed); MIDI and GP tempo events; a chart's bpm line | a chart may count double time (Mama: 144 vs 72) |
| Sections | Tim's names; a chart's section names; GP markers; MIDI markers; drum fills and crashes at boundaries | GP and MIDI names often don't match the song structure (Mama) |
| Harmony | a chart or PDF that names chords; GP chord names; chords inferred from the bass and keys of GP or MIDI (`theory.py`) | as in key-analysis "Sources" |
| Rhythm and feel | the drum track: hats or ride subdivision (eighths, sixteenths, triplets), swing as late off-beats in unquantized MIDI, snare placement (2 and 4, or 3 for half time), the kick pattern; the bass for harmonic rhythm and pushes; a chart's strum line | quantized MIDI loses swing unless it's written as triplets; whether GP's triplet-feel setting is in these files is ❓ |
| Parts and voicings | GP and MIDI tracks; GP guitar shapes (`gp_read.py`); Tim | MIDI drum tracks are often better than GP's |
| Words | `lyrics.md` or the Google Doc for the text; GP vocal-track syllables and MIDI lyric events for timing; a chart for which chord a word falls under | the chart gives order, the transcriptions give position |

Two sources only count as two if they're independent. A MIDI file can be an export of the GP file
(Steppin' Stone, data/setup/guitar-pro-8.md §1), so compare track names and markers first. Each
source also has a bar map onto song bars (Mama's GP5 runs 2 bars behind from the solo on).

Some of this crossover already exists in the theory agent. `theory.py sources` lines up a chart,
GP and MIDI files by section and marks agreement for chords and key; `key` and `part` rank
evidence; `infer_chords` reads harmony from GP or MIDI notes; and `sd3.py` already maps drum notes
to roles (kick, snare, hats, ride) through `roles.toml`. Tempo, meter per bar, feel, lyric timing
and bar maps aren't read by any tool yet.

### 2.9 Notation and the studio

The boundary is the **studio**, which is the collection of devices: hardware, apps and plug-ins
(Tim, 2026-12-06). On this side of it we work with the music and its documentation. That covers
music theory, instrument kinds (how to play a chord on a downtuned guitar) and song components
(arrangement, song structure, orchestration, sections), held in notation such as lead sheets,
chord charts, tab, `.gp`, MusicXML and MIDI files. None of that is in the studio yet. As soon as a
studio device is used, the work crosses into that device's functionality and vocabulary.



The boundary is about the activity, not a classification of file types. Every file links to
what it came from with `derived_from`, whichever side it falls on. Many files fall clearly on
one side, but some don't: a `.gp` file is mostly notation and also holds playback settings, and a
tempo map is device state in Logic's Global Tempo track and a portable record of the
recording once it's exported as a MIDI file. So no rule says that every file of a format belongs to
one side. When it matters, a particular file is named as music or as for a device in its
descriptor entry (for MIDI files, GP files and presets the side is always decided per file, never per format, Tim, 2026-12-06); the schema, skills and code settle the details.

The **notation side** is what a score or a player would say, independent of any program: keys,
scales, chord symbols, voicings, parts, sections, song structure, meter, reference tempo, and each
instrument's adaptation (tuning, capo, written key, shapes). Its frames are fixed: **song time**
and **concert pitch**, except inside an adaptation, which is explicitly in its instrument's
written frame.

The **studio side** is what a device needs to play or show the song: a
Session and where song bar 1 falls on its timeline, the Session's own tempo map (Logic's Global Tempo track), plugin instances and presets, an instrument's own
transpose, product limits and settings. Its frames are the target's: DAW bars, the target's
pitch after its transpose, the target's ticks and data structures.

---

## 3. What exists today

This section describes what exists today: the file that holds a song's chords, and the decisions already in force for the devices that play them. Several of the decisions are device facts that belong in the devices' setup docs (`data/setup/<unit>.md`) once the migration (§6) rewrites them.

### 3.1 The progression file

A song's chords live today in `music/<project>/<song>/progression.toml`, a format made up on
2026-12-04 for Scaler. Its format is defined in [agents/scaler/README.md](../../agents/scaler/README.md)
and parsed by `load_spec` in `agents/scaler/scaler3.py`. Two other writers import that parser:
`agents/ezkeys/ezkeys.py` and `scripts/sections_mid.py`. So the song's harmony is described in a
plugin's terms and owned by a plugin's agent.

The file mixes four layers. Using Car's [progression.toml](../../music/one-man-band/car/progression.toml)
as the example:

| Layer | What's in the file | Where it belongs |
|---|---|---|
| Music facts | chords, durations, sections, `scale`, `timeline` | the master (notation side) |
| An instrument's view | `[voicings]` as guitar fret strings; `tuning` (Mama); the writers' `--capo` written keys | an adaptation (notation side, one instrument) |
| A plugin's settings | `lane_beats` (Scaler's Chord Duration), `lane` lists (Sketch Lanes), `lane = false` (7-lane limit) | the Scaler preset's entry in the descriptor, or Scaler's own settings |
| Where song bar 1 falls on one DAW project's timeline | `start_bar = 11` (song bar 1 on Tim's Logic tempo map) | the Session (Logic project) record |

It also assumes 4/4 everywhere and has no meter, tempo, repeats, melody or lyrics. Everything
else about the song comes from somewhere else:

- Parts (drums, bass, guitar) come from Guitar Pro and MIDI transcriptions, read by
  `scripts/gp_read.py` and `agents/sd3/sd3.py`.
- Chord charts are written by hand and only checked against each other
  (`agents/theory/theory.py chart-compare`).
- The song doc's frontmatter (`key`, `tempo`, `time_signature`, `adaptations`) and its Structure
  and Voicings tables repeat facts by hand. Car's Structure table and its progression hold the
  same chords twice.

### 3.2 Decisions in force

- Scaler presets stay in the concert key, and transposing is done with Scaler's Semi, not by
  transposing the instruments it plays (2026-12-06). This replaced `Car capo 1`.
- EZkeys for Car is still transposed +1 with chords in the capo 1 key. That stays open
  (**[Q22]**).
- With DAW Sync on, Scaler's Main Track follows Logic's bar position, so the song is placed at the
  DAW bar where it starts (Car: bar 11). A Sketch Lane plays each chord for the global Chord
  Duration (Tim's is 1 beat) and holds 8 chords, so a lane fits at most 2 bars.
- EZkeys needs chord names written into its ChordPanel. Chords it infers from MIDI notes lose the
  slash chords.
- Agents never save from Guitar Pro 8. GP files are sources.
- Vocabulary has two layers: reference terms (Tim's, SKOS-like) and each product's exact terms
  (UA *Cue*, Scaler *Sketch Lane*, EZkeys *Song Track*). They are mapped, not merged
  ([model §4.1a](model.md#41a-reference-and-solution-architecture-layers)).
- The ontology stays out of entry-point READMEs until it's settled.

---

## 4. The song dataset

This section proposes how a song's data is stored. The model already has the music entities ([model §5](model.md#5-music-entities-and-events)) and
the infrastructure ones ([model §6](model.md#6-infrastructure-and-data-entities)). The theory
data ([data/theory/](../../data/theory/README.md)) already has chord qualities, voicings, scales,
modes, keys and tunings, but the model doesn't name them yet. This proposal adds the entities in
between: the time and harmony of a song, and the step from it to a piece of software.

### 4.1 Song dataset and file

- A **song dataset** is the infrastructure: the data we store about a song (Tim, 2026-12-06).
  Today that's the song folder `music/<project>/<song>/`. Its `alt` labels are
  folder, package, resource and project. "Project" is ambiguous: "the Car project" can mean the song
  dataset or Car's Logic project, and bare "project" can mean an act such as Hot Fog, so the agent
  resolves it from context or asks. It is a data-layer entity, not a musical one, and it holds the
  records below plus sources, Sessions, presets and the other files devices read. Its standard matches are a DCAT
  **Dataset** and a Frictionless **Data Package**, since the ontology will align with those
  standards.
- Each item in a song dataset is a **file** (model §6.11): the song doc, the lead sheet, lyrics, a
  chart, a GP or MIDI file, a PDF, a recording. Its standard matches are a DCAT Distribution and a Frictionless
  Data Resource; "artifact" and "resource" are only `alt` labels (Tim, 2026-12-06). A file we write has a schema (the song doc, the lead sheet); a file from elsewhere
  has only a format, and is a source. The dataset's **descriptor**, `dataset.toml`, says what the
  dataset holds and points to each file (§4.7).

### 4.2 Options for the master

Here are the options explored:

| | A. MusicXML as the master (via music21) | B. Our own format only | C. Our own master, MusicXML as an export |
|---|---|---|---|
| What it is | One `.musicxml` per song holding parts, chord symbols (`<harmony>`), rehearsal marks, meter, tempo, key | A TOML lead sheet in our terms, plus the song doc | B, plus a generated MusicXML (and MIDI) for programs that read them |
| Standard | Yes: Logic imports and exports it ✅ (User Guide, "Import MusicXML files"), Guitar Pro 8 imports and exports it ✅ (GP8 guide, "Import and export files"), music21 reads and writes it ✅ | No | The export is standard |
| Hand-editable, diffable | No: verbose XML; Tim would edit it in another app | Yes | Yes |
| Comments, sources, confidence (✅🔶❓) | No natural place | Yes, inline | Yes |
| Partial knowledge ("chorus voicings not captured ❓") | Awkward: a score wants every bar filled | Yes | Yes |
| Our concepts (adaptation, written key, part ↔ transcription bar maps) | Partly: `<transpose>`, `<staff-details>` capo and tuning; no bar maps or provenance | Yes | Yes |
| Full notation (melody rhythm, tab techniques) | Yes | Not in v1 | In the transcriptions; MusicXML can carry it later |
| Cost | music21 as a dependency everywhere; every writer walks a music21 stream; chord-symbol parsing quirks to work round 🔶 | A schema, a parser and checks to maintain; exporters to write | B's cost, plus one exporter (music21 does the heavy lifting) |
| What we'd lose | Hand editing, comments, provenance, the plain-text habit of the repo | Free interop with notation apps | Nothing we have today |

How the imports fit under each option:

- Guitar Pro files stay sources in every option, because agents never save from GP8. Under C a
  generated MusicXML can be imported into GP8 to see the lead sheet as a score next to a tab;
  whether GP8 keeps the chord symbols on import is ❓.
- Logic can import MusicXML as MIDI regions on tracks matched by name ✅. Whether `<harmony>`
  symbols land on Logic's Chord track is ❓; today's route is block-chord MIDI regions on the Song
  track (data/setup/logic-pro.md §6.3).
- MusicXML from elsewhere (a Logic score export, a transcription) would be read as a source, the
  same as a GP or MIDI file, not as the master.

### 4.3 The records

The recommendation is option C: our own master in TOML, with MusicXML and MIDI as exports. The master is
small, written by hand and by agents, and full of provenance and unknowns, which a standard
notation format handles badly. The standard formats are good at what we need them for: moving
the music into Logic, GP8 or a notation renderer. music21 stays the engine for analysis and
export, as the [music-formats investigation](../research/music-formats/investigation.md)
suggested.

The chord vocabulary should stay aligned with a standard so the exporter is a mapping, not an
invention: chord qualities map to MusicXML `kind` values, and `chords.toml` gets that mapping as
its `match`.

The recommendation is several records, each the only home of its facts.

| Record | Holds | Doesn't hold |
|---|---|---|
| Song doc (`<song>.md`) | a short frontmatter (title, artist, project, status, concert `key`) and prose for people | structured data; anything in song time |
| Descriptor (`dataset.toml`) | every File, its role and state; coverage; open questions; the lineage log (§4.7, §4.8); adaptations; parts index (part → transcription track and bar map); Sessions (`song_bar_1` on its timeline, tempo-map source, project path); entries for presets and other device Files | anything in song time; the concert key (the song doc holds it) |
| Lead sheet (`leadsheet.toml`, name **[Q18]**) | meter, reference tempo, sections, song structure, chords, voicings per part, section centres and scales where they differ | concert key (read from the song doc), anything product-specific |
| Transcriptions (`*.gp`, `*.gp5`, `*.mid`) | the notes of parts | nothing is added to them; they're never written |
| Charts (`*-chords.md`) | nothing of their own: a chart is a view of the grid, harmony and vocal part through one adaptation. Hand-made charts and PDFs are sources (§2.8) | facts; riffs and playing notes stay as prose until a part holds them |
| Lyrics (`lyrics.md` or the Google Doc) | words | |

The song doc's prose (Structure and Voicings tables) would be generated from the lead sheet or
point to it, instead of repeating it. Whether the song doc's top-level `tuning`, `capo`, `tempo`
and `time_signature` fields go is **[Q21]**.

Car's four charts stay alternatives within one song, as model **[Q12]** defaults.

### 4.4 Sessions, presets and device files

A DAW, a plug-in or a standalone instrument can store song data in its own files, most often as
user presets. For example, Scaler 3 has 7 Sketch Lanes of 8 chords, and a lane plays each chord
for the Chord Duration ✅ (data/setup/scaler-3.md §3). Chord Duration is saved in two places
that disagree, which §7 takes up.

A **preset** stays a named, saved State (model §6.4). `Car.s3p`, `Car Rhodes chords.ezk2p` and
SD3's *Yamaha for midi* are presets.

A **Session** stays the DAW project in which a song is worked on (model §5). This proposal
gives its timeline two music facts: where song bar 1 falls on it, and the tempo map.

Where song bar 1 falls is a property of the Session's timeline (Tim, 2026-12-06): the DAW bar of
song bar 1 (`song_bar_1`). Car's is 11. A DAW position in beats is then the beats before that DAW bar plus
the song position in beats. For Car that's (11 − 1) × 4 = 40 beats before song bar 1, because
Logic runs 4/4 before it. Every plugin that follows the Session's timeline (Scaler with DAW Sync,
SD3, EZkeys) shares it.

We hypothesize that no separate entity is needed to document what a device file contains about a song (Tim, 2026-12-06). The song
dataset is a set of pointers and files, and the files a device normally reads to display, play or record music are the record (a plugin preset, a Session, a MIDI
file made for it to import). Each one's entry in the descriptor (§4.7)
adds what a writer needs: the device that reads it, the Session and track it lives in (if
any), which parts and voicings it uses, any transposition the device applies, its overrides of the
default translation (such as Scaler lane choices), and `derived_from`. Such a file is derived
from the master and never edited back into it by a tool.

A DAW project (a Session) is the biggest and most complex such file. A Logic project with SD3, Scaler and EZkeys in it holds
the whole setup for that song, every plug-in's state included, as of its last save (Tim). A
separate preset File is only needed where a setup has to live outside a Session: something a
writer produces to load, or a starting point shared across songs. While the project is open, its
live state is newer than the saved one. If
Tim changes chords in Scaler, an agent can dump the preset, show the difference, and ask.

### 4.5 How the records stay consistent

Consistency comes from checks, not copies. One command (say `song check <folder>`) runs them:

- Within the lead sheet, each section's bars match the meter, the song structure's `bar` assertions hold,
  and every chord a voiced part plays has a voicing.
- The lead sheet's chords against the song doc's `key` (`theory.py key`), with a mismatch flagged
  for Tim, not fixed.
- Charts against the lead sheet, section by section in concert pitch (`chart-compare` extended
  to take a lead sheet). Written-key charts stay generated from the concert chart with
  `chart-transpose`.
- Transcriptions against the lead sheet through each part's bar map (`theory.py sources`
  extended).
- Duration: the lead sheet's computed length (song bars, meter, reference tempos) against a
  the recording or the Session's tempo map. A mismatch with the same song structure means
  a tempo difference somewhere, which is flagged, not fixed.
- Device files against the master: dump the product file (`scaler3.py dump`, `ezkeys.py dump`)
  and compare it with what the writer would write now. A difference is drift (model §2), reported
  and never auto-resolved.

Generated files say what they were written from (lead sheet path and git commit or date) in a
header, a preset name or the translation report.

### 4.6 Example

This is what Car could look like. The syntax is a sketch to react to, not a schema.

```toml
# music/one-man-band/car/leadsheet.toml
# Concert pitch, song bars, beats = quarter notes. Key: car.md (G minor).
# Source: UG Official tab, read bar by bar 2026-12-05 🔶. The tab anticipates some changes by an
# eighth or a sixteenth; they're written on the beat.
meter = "4/4"

structure = [
  { section = "verse",       label = "Verse 1",  bar = 1 },
  { section = "chorus",                          bar = 13 },
  { section = "interlude",                       bar = 21 },
  { section = "verse-barre", label = "Verse 2",  bar = 29 },
  { section = "pre-chorus",                      bar = 35 },
  { section = "chorus-2",    label = "Chorus 2", bar = 43 },
  { section = "outro",                           bar = 51 },
  { section = "end",                             bar = 59 },
]

# Chords are written in bars: "|" is a barline, chords in a bar share it equally unless one
# gives its beats ("Gm:3 F"), "[…] x3" repeats, "(2/4)" changes the meter for that bar.
[section.verse]
kind = "verse"
tempo = 67
chords = "[Bb5/F F | Gm | Eb/G Gm | F | Cm/G F | Gm] x2"

[section.chorus]
kind = "chorus"
tempo = 78
chords = "[Bb5/F F | Gm Eb/G] x3 | Bb5/F F | Eb5"

[section.verse-barre]
kind = "verse"
tempo = 86
chords = "Bb5 F | Gm | Eb5 Gm | F | Cm F | Gm"

# … interlude, pre-chorus, chorus-2, outro, end

# Voicings: concert pitches, low to high, per part. A shape is kept as the source gave it, in
# the frame of the adaptation the part names in car.md (guitar-standard here).
[voicings.guitar]
"Bb5/F" = { notes = "F2 Bb2 F3",  shape = "113xxx" }   # Tim ✅
"F"     = { notes = "F2 A2 F3",   shape = "103xxx" }   # Tim ✅
"Gm"    = { notes = "G2 Bb2 D3",  shape = "310xxx" }   # Tim ✅
"Eb/G"  = { notes = "G2 Bb2 Eb3", shape = "311xxx" }   # Tim ✅
"Cm/G"  = { notes = "G2 C3 Eb3",  shape = "331xxx" }   # Tim ✅

[section.verse-barre.voicings.guitar]                   # the tab's barre chords
"Bb5" = { notes = "Bb2 F3 Bb3", shape = "x133xx" }
# …
```

Mama's 2/4 bar would be written in its second Bridge as
`chords = "Ab | Eb | Ab | Eb | Ab Bb | Eb | (2/4) Ab"`.

The descriptor would carry the rest, in its own file so the song doc stays readable (Tim,
2026-12-06). The entries for device files come after the notation fields:

```toml
# music/one-man-band/car/dataset.toml (sketch). The concert key is in car.md (G minor).

# notation side: how an instrument plays it
[[adaptation]]
id = "guitar-standard"
instrument = "guitar"
tuning = ["E", "A", "D", "G", "B", "E"]
written_key = "G minor"
chart = "car-chords.md"

[[adaptation]]
id = "guitar-capo3"
instrument = "guitar"
tuning = ["E", "A", "D", "G", "B", "E"]
capo = 3
written_key = "E minor"
chart = "car-capo3.md"

[[part]]
id = "guitar"
instrument = "guitar"
adaptation = "guitar-standard"
source = "UG Official tab (online)"

# studio side from here down: what each device reads
[[file]]
id = "logic"
role = "session"
device = "logic-pro"
path = "/Volumes/Samsung_X5/Oneman Band/Car-built-to-spill/Car-built-to-spill.logicx"
song_bar_1 = 11                    # DAW bar of song bar 1
tempo = "smart-tempo-map"          # follows the record; the lead sheet's tempos are reference only

[[file]]
role = "preset"
device = "scaler-3"
path = "Car"                       # Scaler preset name
session = "logic"
track = "Song"
voicings = "guitar"

[[file]]
role = "preset"
device = "ezkeys-2"
path = "Car Rhodes chords"         # EZkeys preset name; transpose read from it (+1)
session = "logic"
voicings = "guitar"

[[file]]
path = "car-sections.mid"
role = "export"
device = "logic-pro"               # imported onto the Song track
session = "logic"
track = "Song"
```

Two choices in this sketch need Tim: voicings stored as concert pitches with the shape alongside
(**[Q19]**), and the bar-string chord notation (**[Q23]**).

### 4.7 The descriptor

The song dataset has one descriptor, `dataset.toml`, next to the song doc, and it is the only place that says which Files the dataset
holds, what role each plays, and what state each is in (Tim, 2026-12-06). It also records what
hasn't been collected yet, and the open questions and warnings, so an agent can see at a glance
what's known, what's missing and what to distrust. Today this is scattered across each song doc's
"Files" and "Notes" prose and the ❓ marks in it.

Each entry describes one File, or one File that's wanted but not there yet:

| Field | Means | Examples |
|---|---|---|
| `path` or `url` | where it is: in the folder, on another drive, online | `car-chords.md`; `/Volumes/Samsung_X5/…`; the UG Official tab |
| `role` | what it is to the song (to be renamed, since "role" is kept for arrangement roles, **[Q45]**) | `lead-sheet`, `lyrics`, `chart`, `transcription`, `recording`, `session`, `preset`, `export` |
| `layers` | which layers it's evidence for (§2.7, §2.8) | a drum MIDI track: `time-grid`, `rhythm`, `parts` |
| `status` | its collection state | `present`, `wanted` (not collected yet), `missing` (listed but not found), `external` (lives elsewhere; may need a drive mounted), `not-needed` (decided against), `retired` (kept, but no longer used) |
| `decided` | the event that settled this entry, if any: its timestamp | `2026-12-06T12:00:00` |
| `schema` or `format` | a schema if we write it, a format if it's a source | `leadsheet`; `gp7`, `pdf-image` |
| `derived_from` | for any File, what it was made from and with what (generated, exported or transcribed) | `car-capo1.md` ← `car-chords.md` (`chart-transpose`) |
| `same_as` | another File that's the same transcription, so it isn't a second opinion | a MIDI exported from the GP file |
| `confidence` | ✅ 🔶 🧪 ❓, as everywhere in the repo | |
| `issues` | warnings: what to distrust and why | "image only, no text layer"; "Verse 2 disagrees with the Official tab"; "written at capo 1" |

Next to the File entries, the descriptor keeps a coverage summary, one line per layer, saying how
complete it is and from which sources. It also keeps the song's open questions, each with an id
and what it's about, so prose can refer to them instead of repeating them.

It also keeps a **lineage log**: a plain, append-only record of where the dataset's Files and
facts came from and what happened to them, in the spirit of agent observability (Tim, 2026-12-06). Its format and rules are in §4.8. Decisions are events too: "we won't
need a GP file for this one", "the rhythm layer isn't needed for a song we only strum", "the capo 1
preset is retired". A decision settles something that would otherwise stay open, so the check
stops flagging it. The dated "Notes" logs already in some song docs (Mama's) are the narrative version of
this.

This is how Car's descriptor might begin, with today's facts:

```toml
[[file]]
path = "leadsheet.toml"
role = "lead-sheet"
status = "wanted"

[[file]]
path = "car-chords.md"
role = "chart"
adaptation = "guitar-standard"
status = "present"
confidence = "🔶"
issues = ["Verse 2 chords (Bb Bb/A Gm) disagree with the Official tab"]

[[file]]
path = "car-capo1.md"
role = "chart"
adaptation = "guitar-capo1"
derived_from = "car-chords.md"     # chart-transpose

[[file]]
path = "car tab.pdf"
role = "transcription"
format = "pdf-image"
status = "present"
issues = ["image only, no text layer; transcribed by eye to car-tab.md"]

[[file]]
url = "UG Official tab"
role = "transcription"
status = "external"
layers = ["time-grid", "harmony", "parts"]
issues = ["plays only in UG's player; can't be downloaded"]

[[file]]                           # drums, for the feel
role = "transcription"
format = "midi"
layers = ["time-grid", "rhythm", "parts"]
status = "wanted"

[[file]]
role = "recording"
status = "wanted"

[[file]]
path = "car-sections.mid"
role = "export"
derived_from = "progression.toml"
issues = ["written at capo 1 (F# minor); Scaler is now concert G minor"]

[[file]]
path = "~/Library/Scaler Music/Scaler 3/Presets/User/Car capo 1.s3p"
role = "preset"
status = "retired"
decided = 2026-12-06T12:00:00          # the decide event in the log (§4.8)

[coverage]
time-grid = "partial: sections and bars from the Official tab 🔶; 4/4 assumed; tempo per section"
harmony   = "complete 🔶 (Official tab shapes)"
rhythm    = "missing: feel and pushes not captured"
parts     = "partial: verse voicings ✅ (Tim); chorus shapes ❓"
words     = "present; three lines corrected from the tab ❓"

[[question]]
id = "car-q1"
about = "lyrics.md"
text = "Check the three corrected lyrics against the record"
status = "open"

[[question]]
id = "car-q2"
about = "session:logic"
text = "What's in Logic bars 1–10, and is it part of the song structure?"
status = "open"

[[question]]
id = "car-q3"
about = "ezkeys-2"
text = "Keep EZkeys at +1 with F# minor chords, or move to concert?"
status = "open"
# a question a decision closed: status = "decided", decided = <its event's timestamp>

# [[event]] entries: the lineage log, format in §4.8
```

The descriptor is declared state, and `song check` (§4.5) observes the folder against it. That
check reports Files in the folder that aren't listed, listed Files that aren't there, external
paths it can't reach (an unmounted drive), generated Files older than what they were derived
from, and open questions and `wanted` Files. It stays quiet about anything a decide event has settled:
a `not-needed` File, a `retired` preset, a decided question. A difference is drift: it's reported, and nothing is changed without Tim.

The descriptor lines up with the standards the ontology will use: the Frictionless Data Package
descriptor (its list of resources), DCAT (Dataset and Distribution), PROV-O and OpenLineage for `derived_from`
(`prov:wasDerivedFrom`) and the lineage log, and the W3C Data Quality Vocabulary for `issues` and confidence. It lives in its own file, not the song doc's frontmatter, so the song doc stays easy to read
(Tim, 2026-12-06, **[Q37]**).

### 4.8 Lineage log

The lineage log is a flat list of events, one per thing that happened, newest last. It is the
dataset's data lineage: what each File and fact came from, what produced or changed it, who did
it, and why something was decided, retired or skipped (Tim, 2026-12-06). It's meant to
be light: enough to see what an agent or Tim did to a dataset, when, and why, without the weight
of architecture decision records (Tim, 2026-12-06). Each event has four required fields and an
optional `kind`:

| Field | Means | Examples |
|---|---|---|
| `at` | when (ISO date and time) | `2026-12-06T12:00:00` |
| `by` | who: Tim, or the agent and the session or skill it ran in | `Tim`; `agent:dataset-check` |
| `kind` | optional: what sort of event, from a short suggested list | `decide`, `propose`, `observe`, `write`, `skip` |
| `about` | what it concerns: File paths, roles, layers, Units, question ids | `["Car capo 1.s3p", "scaler-3"]` |
| `note` | one sentence, in plain words | "Retired: Scaler stays in concert key; transpose with Semi" |

An event can also give `used` and `generated` (the provenance of a generated File). Nothing else
is required, and `kind` stays optional so entries keep one shape without forcing a category
(Tim, 2026-12-06).

Git already records every change to a File in the repo: who, when and the diff. So the log
doesn't repeat it. It holds what git can't see: decisions, observations, things skipped, and writes
to Files outside the repo (Scaler and EZkeys presets, Logic projects, Drive bounces). A commit can
be cited in `note` when an event goes with one.

Because git carries the lineage, agent work on a dataset goes through branches and pull requests
(Tim, 2026-12-06):

- Each run works in its own git worktree and branch, never in Tim's working copy, which he edits
  directly and which may hold uncommitted work.
- The pull request is the confirmation step. Its diff is the dry run, its description says what was
  observed and what is proposed, and merging it is Tim's acceptance. A change he rejects is a
  closed pull request, which is lineage too.
- Commits carry trailers that make the lineage queryable with `git log`, for example
  `Dataset: car` and `Kind: write`. In-repo events then need no entry in the lineage log.
- Agents never merge. Opening branches and pull requests for dataset work needs Tim's standing
  agreement, since the repo's rule today is to commit only when asked (**[Q41]**).

These rules keep it honest:

- The log only grows. A later event about the same thing wins, so a new `decide` replaces an
  earlier one without editing it.
- An agent logs its own `observe`, `write` and `skip` events as it works, and `propose` when it
  suggests a decision. Only Tim's word makes a `decide` event.
- The descriptor's state is derived from the log, git and what the check observes: a File with a
  `decide` event saying it isn't needed shows as `not-needed`, and the check stops flagging it.

The log maps onto the two lineage standards for when the ontology formalizes it. In PROV-O an
event is a `prov:Activity`, `by` is a `prov:Agent` (an agent working for Tim is
`prov:actedOnBehalfOf`), and `used` and `generated` are `prov:used` and `prov:wasGeneratedBy`. In
OpenLineage, the song dataset and its Files are *datasets*, a writer or skill is a *job*, and a
`write` event is a *run* with inputs (`used`) and outputs (`generated`).

```toml
[[event]]
at = 2026-12-06T12:00:00
by = "Tim"
kind = "decide"
about = ["~/Library/Scaler Music/Scaler 3/Presets/User/Car capo 1.s3p", "scaler-3"]
note = "Retired: Scaler presets stay in the concert key; transpose with Semi, not the instruments"

[[event]]
at = 2026-12-06T12:01:00
by = "agent:scaler3"
kind = "write"
about = ["scaler-3"]
used = ["progression.toml"]
generated = ["Car.s3p", "Car.aupreset"]
note = "Rewrote Car in concert G minor with timed lane loops"

[[event]]
at = 2026-12-06T15:30:00
by = "agent:dataset-check"
kind = "propose"
about = ["car-q3"]
note = "EZkeys could move to concert like Scaler; waiting on Tim"
```

---

## 5. Translation to devices

### 5.1 How the data marks the crossing

The data tells an agent where it stands by where a fact lives and by how its fields are named:

- Anything in the lead sheet is in song time and concert pitch, in reference terms. No product
  term appears in it: no lanes, Chord Duration, `start_bar`, ticks or MIDI note numbers.
- Adaptations name their frame: `instrument`, `tuning`, `capo`, and the `written_key` that
  follows. A shape is only valid inside the adaptation that names it.
- The files devices read, and their descriptor entries, hold every number that only means something to one program, using
  that program's exact terms (from the solution glossary) next to the reference term.
- Field names carry the frame when two frames meet: `song_bar` vs `daw_bar`, `concert` vs
  `written`, `transpose` (device) vs `capo` (adaptation).

A writer is the only place a crossing happens. Each writer takes the master plus one file's descriptor
entry, applies the translations below, and prints a translation report: what it took, what it
changed (offset, transpose), and what it had to drop or approximate.

### 5.2 Where device knowledge lives

Each translation draws on what the studio knows about the device: its vocabulary, its
capabilities, and how it interprets music decisions and recordings (Tim, 2026-12-06). Most of that
already exists, kept in four places:

- The developer's manual, converted to Markdown, in `data/manuals/`.
- Tim's setup doc for the device, in `data/setup/`: how it's set up, read and controlled.
- Mapping data files that scripts and skills read, such as the SD3 kit map
  (`agents/sd3/midi-maps/yamaha-for-midi.toml`), the drum roles (`agents/sd3/roles.toml`) and the
  developer-term glossary ([glossary.md](glossary.md)).
- The writers and readers in skills and `agents/`, which apply all of this so the device plays the song
  properly.

The [device architecture](../research/studio-device-architecture.md#2-integration) sets out how
that knowledge is discovered and kept as integration data. This section only uses it.

### 5.3 Translations

These are the translations worked out so far:

| Translation | Needs | Example |
|---|---|---|
| Song time → DAW time | the Session's `song_bar_1` and the DAW's meter before it | Car: song bar 1 = Logic bar 11 = beat 40 |
| Song time → plugin time | the plugin's unit and timeline | Scaler: 960 ticks a beat; EZkeys and SD3: beats from the loop start, plus the loop's `Offset` |
| Concert → sounding target | the target's transposition, read from its State where possible | EZkeys Car: Semitone +1, so write concert − 1 (F♯ minor) to sound G minor |
| Concert → written key | the adaptation's capo and tuning | Car capo 3: E minor shapes (`theory.py written-key`) |
| Voicing ↔ shape | the adaptation's tuning and capo | F2 Bb2 F3 = `113xxx` in standard tuning |
| Chord symbol → the product's chord form | the product's chord vocabulary | EZkeys: `Note root bass minor` + `No3`; Scaler: notes only, names inferred; Logic Chord track: root, type, extensions, bass |
| Song structure → the product's containers | the product's capacity and units | Scaler: a chord's song-time length ÷ Chord Duration = its lane slots, at most 8 a lane and 7 lanes; EZkeys: one `MidiLoop` per section |
| Meter → the product's grid | whether the product handles meter changes | today's writers assume 4/4; until they read the lead sheet's meter they must refuse a song that changes it 🔶 |

Where a translation needs a setting the target already stores, the writer reads it from the
target's files instead of a song record. That follows the repo rule that live state beats saved
state, and saved state beats notes. EZkeys' transpose sits in the template preset's `SAMPLER`
block 👁, so the EZkeys writer reads it there.

Scaler's Chord Duration shows the other case: a setting that is a translation unit, not song
data. The notation states each chord's real length in song time ("F for 2 beats"). Chord
Duration is how long Scaler plays one lane slot, so it only exists at the crossing: it turns
song-time lengths into lane slots. The Main Track doesn't use it; its chords keep their own
lengths ✅. So Chord Duration belongs in the Scaler preset's descriptor entry (or one studio-wide Scaler
setting, **[Q30]**), and the writer must write the same value into the preset's `chordDuration`
that it used to lay out the lanes, so the two can't disagree.

### 5.4 Translation summary

| Target | Role | Takes from the master | Adds (its own) | Can't represent | Where its settings live |
|---|---|---|---|---|---|
| Scaler 3 | plays chords and palettes | form and chords (Main Track); section loops (Sketch Lanes); one part's voicings; scale from key; where song bar 1 falls on the Session's timeline | lane layout, Chord Duration, Semi, voice grouping, performances, sounds | tempo (follows the host ✅); more than 7 lanes or 8 chords a lane; chord lengths in a lane; its own chord names (inferred from notes); meter changes ❓; lyrics | `.s3p` / `.aupreset` (state, including its own `chordDuration` 👁); `settings.pref` (global Chord Duration 👁); the Logic project (instance state) |
| EZkeys 2 | plays keys parts from grooves | form (a `MidiLoop` and Song Part per section); chord symbols (ChordList, ChordPanel); voicings as placeholder block chords; meter | grooves (the performance), instrument library, Tuning transpose, mixer | extensions beyond maj/min/5 in today's writer (ChordParts codes unread ❓); slash chords if chords come only from MIDI ✅🧪 | `.ezk2p` / `.aupreset` (`SAMPLER` transpose, Song Track); Logic project |
| Superior Drummer 3 | plays drums | the drum part from a transcription, remapped to the kit; where song bar 1 falls on the Session's timeline; section names for loops | kit, mixer, MIDI In preset, grooves | anything harmonic; tempo (follows the host) | `.sd3p` / `.aupreset`; kit presets in `S3Presets`; `agents/sd3/midi-maps/` |
| Logic Pro | plays and records (the Session) | song structure (section regions → markers); meter changes (Signature List); concert key (key signature); parts from transcriptions. The section regions carry no notes: the Song track hosts Scaler 3, and the chords live in Scaler (Tim, 2026-12-06) | tempo map (Smart Tempo from the record), where song bar 1 falls on its timeline, instruments on template tracks, mix, takes | tempo, signatures and markers from a MIDI file imported into a session ✅ (setup §5.2); chord symbols on the Chord track by our route ❓ | the `.logicx` project and its alternatives; the midi-import template |
| Guitar Pro 8 | source; target only through MusicXML import ❓ | nothing today; a MusicXML export later | the transcriber's parts, tuning and capo per GP Track, section markers, tempo | — (as a source, it's what it is) | the GP file (never saved by agents); playback settings (relative tonality, speed) are session-only 🔶 |
| Chord charts | documents (views) | chords per section in concert pitch; adaptation for written-key versions | lyric alignment, riffs and tabs, strumming, playing notes | durations (only implied by lyric position) | the `.md` header lines (`Tuning:`, `Key:`, `Capo:`, `Voicings:`) |
| MusicXML / MIDI exports | interchange | everything in the lead sheet; voiced parts as notes | nothing | provenance and unknowns (MusicXML); symbols and sections (MIDI keeps only markers and notes) | the export file, regenerated, never edited |
| Theory agent | reader (checks and analysis) | all of it | key estimates, part centres and modes, positions (advice view) | — | `data/theory/*.toml` |

### 5.5 What each setup doc gets

Each software's setup doc would get one section with the same four parts, so it describes the
software in relation to the master:

1. What it reads from the song records, and through which writer.
2. What it adds that only it holds (its own musical content and settings).
3. What it can't represent, and what the writer does about it (drop, approximate, refuse).
4. Where its settings live, and which of them the writer reads instead of asking.

The notes below are the content for those sections, from what the setup docs already say.

In Scaler 3 with DAW Sync on, the Main Track's bar 1 plays at host bar 1 ✅, so the writer
puts song bar 1 at the Session's `song_bar_1` (beat 40 for Car) and has no `start_bar` of its
own. A lane's chords take the Chord Duration ✅, so the writer takes it from the Scaler
preset's entry, writes it into the preset's `chordDuration`, and fills each lane by Tim's rule of 2026-12-06: the section's repeating loop
(the `[…]` group in the lead sheet) where it fits 8 slots, otherwise each chord once as a palette.
The Scaler preset's entry can override a lane. Scaler names chords from their notes, so a voicing that
leaves out the 3rd can show another name. Whether Semi is saved per lane, and where, is ❓. Scenes
aren't written ❓.

EZkeys 2's ChordPanel must hold the chord symbols ✅🧪, so the writer always writes symbols
from the lead sheet, never relies on EZkeys inferring them from MIDI. The block chords are a
placeholder a groove replaces 🔶. The instrument's transpose is read from the template's
`SAMPLER transpose` line and the chords are written at concert − transpose, which replaces the
`--capo` flag. How grooves fill a section of another length is ❓.

For Superior Drummer 3, the writer (`sd3.py from-mid`) puts the groove at host bar 1 today
(`Offset 0`). On a tempo map with the song later in the project, it takes where song bar 1 falls on the Session's
timeline as the loop `Offset`. The kit and note map are SD3 settings, chosen per Session.

In Logic Pro, section regions and markers come from the song structure (`sections_mid.py`), at
where song bar 1 falls on the Session's timeline. The regions are empty: they name the sections and mark their bars, nothing
else. The Song track hosts Scaler 3, so any note in a region would be played into it, and the
chords live in Scaler, not in Logic (Tim, 2026-12-06). Meter changes and the key
signature come from the lead sheet and the song doc; the agent sets them in the Signature List
(setup §6.3). The tempo map stays Logic's. Whether chords can go onto the global Chord track by
script, or through a MusicXML import, is ❓; the Chord track would let Session Players follow the
song.

Guitar Pro 8 is a source. The parts index maps each GP Track to a part and gives the bar
map onto song bars. Its section markers are evidence for the song structure, not the song structure itself
(Mama's GP5 names don't match the song structure after bar 26). A MusicXML export of the lead sheet
could be imported into GP8 as a new file for viewing, never saved over a transcription.

A chord chart is a view of the grid, the harmony layer and the vocal part, through one
adaptation: which chord fires under which word follows from their timing (§2.7). The written-key
charts come from the same view with a capo or tuning applied. Hand-made charts and the PDFs stay as
sources: the best evidence for chord names and section names, and for which chord a word falls
under (**[Q25]**).

---

## 6. Migration plan

The steps below run in order, and each one ends with a check that the outputs are unchanged.
Nothing is written until the design is agreed.

1. Agree this design and answer the open questions.
2. Write the lead sheet format spec. Its home is **[Q24]**, together with the shared loader: a
   neutral module (for example `agents/song/leadsheet.py`) that parses the lead sheet and song doc,
   expands repeats, counts song bars with the meter, spells voicings, and exposes chords,
   sections, song structure and where song bar 1 falls on each timeline. It belongs to no plugin agent.
3. Convert the three progression files (Car, The Killing Moon, Mama, I'm Coming Home) into lead
   sheets, moving `start_bar` to the song doc's Session and dropping `lane_beats`. Lane lists that
   differ from the derived rule move to the Scaler preset's entry. Check by expanding both and
   comparing chord by chord.
4. Point the writers at the loader: `scaler3.py`, `ezkeys.py` and `sections_mid.py`. Scaler's lane
   logic moves into `scaler3.py`, which takes Chord Duration from the Scaler preset's entry and writes it
   into the preset. `ezkeys.py`
   reads its transpose from the template. `--capo` stays only as an override. Check with
   `--dry-run` and `dump` that each preset comes out the same as the one written from the
   progression, except where a stale setting is fixed on purpose (§7).
5. Add `song check` (§4.5), reusing `chart-compare` and `sources`.
6. Retire `progression.toml` and `scaler3.load_spec`, after the outputs match.
7. Rewrite the docs:
   - [agents/scaler/README.md](../../agents/scaler/README.md): remove the Progression TOML
     section; describe the Scaler preset's entry and its lane rule.
   - [agents/ezkeys/README.md](../../agents/ezkeys/README.md): read the lead sheet; transpose
     from the template.
   - [data/setup/scaler-3.md](../../data/setup/scaler-3.md) §3 and §5,
     [ezkeys-2.md](../../data/setup/ezkeys-2.md) §3,
     [superior-drummer-3.md](../../data/setup/superior-drummer-3.md) §2.2,
     [logic-pro.md](../../data/setup/logic-pro.md) §5 and §6.3,
     [guitar-pro-8.md](../../data/setup/guitar-pro-8.md) §1: add the four-part section from §5.5
     and replace progression references.
   - `scripts/sections_mid.py` docstring.
   - The song docs for Car, The Killing Moon and Mama: frontmatter cut to title, artist, project,
     status and key, with adaptations moving to `dataset.toml` (split from the device Files, Sessions
     added); Files sections replaced by the descriptor; Structure and Voicings tables pointing to
     the lead sheet.
   - `kb`: no change for now. Once there's a body of structured data (descriptors, lead sheets),
     kb will be redesigned around it rather than adapted to read it (Tim, 2026-12-06).
   - [music/README.md](../../music/README.md): the lead sheet as a song-folder file, in plain
     terms, once the format is settled.
   - The ontology: the agreed entities into [model.md](model.md) §4.4 and §5 (and §10 "Where
     things live"); new solution terms into [glossary.md](glossary.md) (Scaler *Main Track*,
     *Sketch Lane*, *Chord Duration*, *Semi*; EZkeys *Song Track*, *ChordPanel*, *Semitone*; SD3
     *Song Track*; Logic *Chord track*; GP *Track*; MIDI *track*), each mapped to a reference
     concept.
   - [CLAUDE.md](../../CLAUDE.md) "Where things live": one line for the lead sheet, after the
     format is settled.

### 6.1 Dataset check skill

The next session builds a lightweight skill that runs on any song dataset, derives its current
state, and builds out the pieces that aren't there yet (Tim, 2026-12-06). Most of the 69 song
folders have none of this: only Car, The Killing Moon and Mama, I'm Coming Home even have a
progression file. So the skill's first job on most folders is to produce a first descriptor.

What it should do, in order:

1. Inventory the folder, plus the external paths the song doc already names (`logic:`, `drive`,
   the Scaler and EZkeys presets mentioned in it).
2. Classify each File: role, format or schema, and the layers it's evidence for, using the
   readers that exist (`gp_read.py`, `midi_dump.py`, `theory.py sources`), and spot image-only
   PDFs and transcriptions that are the same as another (`same_as`).
3. Read the descriptor if there is one, observe the folder against it, and derive the updated
   state: present, missing, unlisted, unreachable, stale generated Files, coverage per layer, and
   issues.
4. Report: what's there, what's missing, what to distrust, which questions are open, and which
   decisions settle what.
5. Build out: draft the missing descriptor (and later a lead sheet seed) for Tim to review. It
   works in its own worktree and branch, commits with lineage trailers, and opens a pull request;
   Tim merges or closes it (§4.8). It never overwrites a File without saying so in the pull
   request, and never logs a decision except as a `propose` event.

It stays light: a `SKILL.md` in `.claude/skills/` that tells the agent how to judge, plus one
small script that does the deterministic part (inventory, classification, comparison) and prints
text. The descriptor is its own file, `dataset.toml` (Q37, decided). Before building, the session
needs an answer to **[Q39]** (the lineage log fields). Car, Mama and one bare folder are the test datasets.

## 7. What the current data shows

Reading the current files turned up these, which the migration should settle. Each needs Tim's
confirmation before anything changes.

- Chord Duration is saved in two places, and they disagree 👁 2026-12-06. `settings.pref` says 1
  beat. Every preset says 4 beats, copied from the template by `scaler3.py`, including `Car`,
  whose lanes were laid out for 1 beat. Which one Scaler plays when a preset loads is ❓: load
  `Car` and read Chord Duration. If the preset's value wins, Car's lanes play each slot 4 beats
  long; if the global one wins, The Killing Moon's and Mama's lanes (laid out for 4) play at a
  quarter length.
- `sections_mid.py` writes each section's chords into its region, so the section regions on Car's
  Song track played notes into Scaler; the first set was also at capo 1 (F♯ minor). Tim's rule
  (2026-12-06): section regions carry no notes. The script needs changing to match (§6).
- `car-chords.md`'s second verse (`Bb Bb/A Gm…`) disagrees with the lead-sheet facts in car.md's
  Structure table, which the song doc already notes. That's the kind of drift §4.5 would flag.
- The Killing Moon's progression lists each section once with no song structure, while its GP file runs 178
  bars with sections to bar 93. Its lead sheet would need the full song structure.
- Mama has a 2/4 bar at song bar 62, and every writer assumes 4/4. Scaler and the MIDI writers
  count in beats, so the chords may still land on the right beats while the bar lines after bar 62
  are off by two beats in the plugin's own view 🔶 ❓.
- Car's Logic bars 1–10 come before song bar 1. Whether they hold the record's intro (car-tab.md
  has an opening riff), and whether that intro belongs in our song structure, is ❓ (**[Q27]**).

## 8. Open questions

Each question gives the default this proposal assumes until Tim decides.

- **[Q18]** What should the time-based master be called, and its file? *Default:* **lead sheet**,
  `leadsheet.toml`, a reference concept with `alt` labels "chart", "chord chart", "song map". It
  holds song structure and chords now and can take melody and lyrics later. Alternatives: `score.toml`,
  `structure.toml`, `music.toml`.
- **[Q19]** Should a voicing be stored as concert pitches (with the shape alongside, in a named
  adaptation's frame) or as a shape only? *Default:* pitches, because every program needs
  pitches, and the shape changes with each capo or tuning while the pitches don't. Tim still
  enters shapes, and a tool spells them.
- **[Q20]** ~~Should device settings for a song live in the song doc's frontmatter or in their own file?~~
  *Decided (Tim, 2026-12-06):* in the descriptor, `dataset.toml`, with the other structured data.
- **[Q21]** Should the song doc's top-level `tuning`, `capo`, `tempo` and `time_signature` go?
  *Default:* yes. Tuning and capo are per adaptation, and tempo and meter are time-based and
  belong in the lead sheet. The concert `key` stays, as decided.
- **[Q22]** Should Car's EZkeys stay transposed +1 with chords written at F♯ minor, or move to
  concert like Scaler (Semitone 0, chords in G minor)? *Default:* either works in this design. The
  writer reads the transpose from the preset and compensates, so it becomes a setting on the preset's entry,
  not a separate "capo 1" adaptation.
- **[Q23]** Should chords be written as bar strings (`"Bb5/F F | Gm"`) or as `chord:beats` tokens,
  as today? *Default:* bar strings. They read like a chart, carry barlines and repeats, and make
  bar counts checkable. `chord:beats` stays possible inside a bar (`Gm:3 F`).
- **[Q24]** Where should the lead sheet's spec and the shared loader live? *Default:* the spec in
  `docs/theory/` while the format settles, the loader in a new `agents/song/`.
- **[Q25]** Should charts be generated from the lead sheet as views, or stay hand-written and
  checked? *Default:* generated (concert and written-key versions, possibly as ChordPro), since
  word-under-chord alignment is timing on the grid (§2.7). Hand-made charts and PDFs become sources.
- **[Q26]** Should melody and lyrics go into the master later, and in what form? *Default:* not in
  v1. When needed, a melody part could live in a MusicXML file referenced from the parts index.
- **[Q27]** Does song time follow our song structure or the original record? *Default:* our
  song structure: song bar 1 is the first bar we play. A cut or added section changes song bars, and the
  bar maps to the record and to transcriptions absorb the difference.
- **[Q28]** Is the Scaler lane rule (the section's loop where it fits 2 bars at the global Chord
  Duration, otherwise a palette) the default for every song, with per-song overrides in the Scaler
  preset's entry? *Default:* yes, as Tim chose for Car on 2026-12-06.
- **[Q29]** Should Logic's global Chord track become a target, so Session Players follow the
  song? *Default:* test how chords can get onto it (by script, Chord ID from a region, or MusicXML
  import) before deciding ❓.
- **[Q30]** Is Chord Duration one studio-wide Scaler setting that every song's lanes are laid out
  for, or chosen per song in the Scaler preset's entry? *Default:* per song, written into each
  preset, because presets already save their own value. That holds only if a loaded preset's value
  is the one Scaler plays (❓, §7).
- **[Q31]** Where do a song's words live? *Default:* `lyrics.md` (or the Google Doc) stays the
  canonical text, and the vocal part's events point into it by line and syllable.
- **[Q32]** How much rhythm should the lead sheet hold? *Default:* pushes and anticipations on the
  changes, the feel per section (straight or swung; eighths, sixteenths or triplets; half time),
  and an optional comping or strum pattern. Accents and stops later.
- **[Q33]** Is the song's tempo a reference value per section, or a full tempo map? If a map,
  is it exported from the Logic Session's Smart Tempo map into the grid, or left as a fact of that
  one Session? *Default (revised 2026-12-06, after Tim's point that the recording won't
  match any documentation until it's tempo-mapped):* reference values per section stay in the
  lead sheet as the nominal tempo. Each tempo-mapped recording gets a **tempo map** of its own
  in the dataset (song bar and beat → seconds, with the recording's path), listed in the
  descriptor with `derived_from` the Session where it was mapped. The Session's tempo map is
  Logic's copy of it. Its format is a MIDI file holding only tempo and time-signature events
  (`<song>_tempo-map_<recording>.mid`, name to agree), since a tempo map can be saved as part of
  a MIDI file (Tim). Logic's MIDI export keeps the Smart Tempo map in full 🧪 (2026-12-06, Car:
  one region with one note across the song, File > Export > Selection as MIDI File gave 39 tempo
  events, the 4/4 signature and the 8 section markers from Logic's Marker track, as start points without lengths; bar 11 computes to 0:36.26 against Logic's
  01:00:36:06). The tempo map lives in Logic's Global Tempo track (Tim). Its bars are bars on
  Logic's timeline, so the dataset's copy also needs where song bar 1 falls on it (Logic bar 11).
- **[Q34]** Should the layer model be tested on Some Might Say first (chart, GP and MIDI)?
  *Default:* yes, as a scratch script outside the repo: build the grid from GP master bars and the
  MIDI drums, the harmony from the GP chords and the chart, the vocal part from GP syllables, then
  generate a chord-over-lyrics chart and compare it with some-might-say-chords.md.
- **[Q35]** Compound terms such as "song doc", "song bar", "song time" and "song key" mean the
  song or the song dataset, not the Work. Should they be renamed, or kept as everyday labels with
  the model saying what they resolve to? *Default:* keep them; "song doc" is the song dataset's
  descriptor, and "song bar" counts the song's song structure. Since song became the working unit
  (Tim, 2026-12-06), they already resolve to it.
- **[Q36]** A song dataset today is one folder per song per Project. When a song Tim wrote is
  played by two Projects (a Hot Fog version and a one-man-band version), or exists as a demo and
  an album take, are those two songs sharing a Work or one song with two arrangements?
  *Decided (Tim, 2026-12-07):* one song with two versions, though no song is shared between
  Projects today. Still open: where do the Work's record and each version's lead sheet live?
  *Default:* one song dataset per Project folder (one lead sheet each, named after the take when
  there's more than one); the Work's facts live in the song doc of the song dataset that wrote it,
  and the others link to it.
- **[Q37]** ~~Should the descriptor live in the song doc's frontmatter or in its own file?~~
  *Decided (Tim, 2026-12-06):* its own file, `dataset.toml`. The song doc stays readable: a short
  frontmatter and prose. Adaptations, parts, Sessions and presets move there too.
- **[Q38]** Should Files that live outside the folder (Logic projects, Scaler and EZkeys presets,
  bounces on Drive, rehearsal recordings on the RAID) be listed in the descriptor? *Default:* yes,
  as `external`, so one place answers "what do we have for this song, and where".
- **[Q39]** Is "lineage log" the right name (Tim: it "feels like lineage"; the alternatives are
  event log or activity log), and are the four required fields (`at`, `by`, `about`, `note`) enough,
  with `kind` optional? *Default:* yes. It replaces the heavier decision record format drafted
  earlier, and leaves to git what git already records.
- **[Q40]** What should the dataset check skill be called, and should it cover only song datasets
  or any folder with a descriptor? *Default:* `dataset-check`, song datasets first.
- **[Q41]** May agents create worktrees, branches, commits and pull requests for dataset work
  without asking each time, as long as they never merge? How are pull requests grouped?
  *Default:* yes, as a standing agreement recorded in CLAUDE.md. One pull request per dataset for
  changes, and one per Project for the first bootstrap of descriptors across many folders.
- **[Q45]** The descriptor's `role` field (lead sheet, chart, transcription…) clashes with
  "role", which is kept for arrangement roles (model §4.5). What should it be called? *Default:*
  `purpose`.
- **[Q46]** How are a song's trial arrangements stored while it's under construction, and when
  does one become a song of its own? *Default:* each trial arrangement that changes the song structure
  gets its own lead sheet in the dataset (`leadsheet-<name>.toml`), listed in the descriptor with
  status `wanted` or `present`; the one Tim chooses becomes `leadsheet.toml` and the others are
  marked `retired`, with a `decide` event in the lineage log. An arrangement becomes a separate
  song only when both are kept going, such as a band version and a one-man-band version (whether
  that's the right line is part of **[Q36]**).
- **[Q48]** What are the two kinds of bar number called? The relative one is settled (Tim,
  2026-12-06): a bar on a device's **timeline**, qualified by the device when it matters ("Logic
  bar 11", "GP bar 44"), with where song bar 1 falls as a property of the timeline. The name for
  the canonical count from the arrangement's start stays open. *Default:* **song bar** (already
  used here, and part of Q35).
