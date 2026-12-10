# Guitar Pro 8 vocabulary derivation log

This log records how `guitar-pro-8.toml` was derived from `docs/ontology/concepts.toml` (90 concepts) and the Guitar Pro 8 User Guide (`data/manuals/daw-video/Guitar-Pro-8-user-guide.md`, 8542 lines). The vocabulary has 58 terms mapping to 50 distinct concepts. Manual citations are `M#Lnnn`, where M is the manual path.

## (a) Triage

Triage kept 62 concepts as plausible and skipped 28.

The 62 kept concepts were song, work, release, artist, recording, arrangement, song-structure, orchestration, section-kind, section, section-occurrence, song-bar, timeline, beat, meter, tempo, tempo-map, absolute-time, concert-key, written-key, scale, chord, chord-symbol, voicing, shape, transposition, part, arrangement-role, instrument-kind, tuning, capo, adaptation, instrument-map, voice, lead-sheet, chart, transcription, lyrics, document, midi-file, gp-file, file, media-file, derived-from, format, physical-instrument, virtual-instrument, preset, emulation, parameter, state, session, track, region, marker, port, channel, insert, main-mix, stem, technique and multitrack.

The 28 skipped concepts, each with a one-word reason:

| Concept | Reason |
|---|---|
| cover | extrinsic |
| arrangement-of | legal |
| performance | offstage |
| project | Tim-specific |
| event | offstage |
| song-dataset | repo-internal |
| descriptor | repo-internal |
| lineage-event | repo-internal |
| studio | out-of-scope |
| device | meta |
| unit | inventory |
| plug-in | standalone |
| daw | category |
| function | meta |
| scope | meta |
| plug-in-instance | standalone |
| signal | hardware |
| connection | hardware |
| bus | absent |
| monitor-mix | absent |
| submix | absent |
| vca-group | absent |
| virtual-channel | absent |
| alt-monitors | hardware |
| mono-sum | absent |
| direct-out | absent |
| return | absent |
| scenario | studio-routing |

## (b) Concept checks

Of the 62 kept concepts, 39 were found, 11 were ambiguous and 12 had no term. Found and ambiguous together give the 50 mapped concepts.

### Song

- **song**: ambiguous. "Song Information" / "Song inspector" (M#L1328) is the file's metadata. The same panel is also called "Score Inspector" (M#L4991), so the match is `related`.
- **work**: ambiguous. The "Words" and "Music" credit fields (M#L1342) are the only trace of a Work.
- **release**: found. "Album" (M#L1340) is a text field.
- **artist**: found. "Artist" (M#L1336) is the performer; "Words" and "Music" are the writers.
- **recording**: found. The audio track holds an audio file (M#L5171). Audio export is a render, which is `related` but is not a recording.

### Structure and time

- **arrangement**: no term. In GP, "arrangement" means bar layout (M#L1688) or a tab "arrangement" (M#L2237), which are false friends.
- **song-structure**: ambiguous. No single term covers it. It is spread across bars, sections, repeats, alternate endings and directions (M#L4081).
- **orchestration**: no term. The set of tracks implies it.
- **section-kind**: no term. Section names are free text, and the letter is only an index.
- **section**: ambiguous. A GP "section" is a marker per placement (M#L1720), so a reusable section definition is missing.
- **section-occurrence**: found as a `close` match to GP "section". Tim's Steppin' Stone has three "Chorus" sections.
- **song-bar**: ambiguous. A GP bar is a written bar, before repeats are unrolled (M#L1634). The manual does not say how bars are numbered.
- **timeline**: found as `related`, through "master track" and "bar" (M#L1724).
- **beat**: ambiguous, a false friend. GP's editing "beat" is a rhythmic slot of any duration (M#L1646). The rhythm primer uses "beat" for a quarter note (M#L337).
- **meter**: found. "Time signature" (M#L1384).
- **tempo**: found. "Tempo" (M#L4383).
- **tempo-map**: found. Tempo automations (M#L2157) and sync points (M#L409) form two competing tempo maps.
- **absolute-time**: found. "Timer" (M#L3381); the audio track also shows a "Duration".

### Harmony

- **concert-key**: ambiguous. "Key signature" (M#L1360) gives the sounding key only when "Concert tone" is on, and it often stays at its default.
- **written-key**: found, through "Transposition tonality" (M#L1458) and the stylesheet option "Capo and shifted tunings impact standard notation" (M#L1410).
- **scale**: found. "Scale" / "Scale Engine" (M#L6123).
- **chord**: found, as `related`. The GP chord element sits on one beat and has no duration (M#L3359).
- **chord-symbol**: found. "chord name" (M#L6073).
- **voicing**: found, as `related` via "chord diagram".
- **shape**: found. "chord diagram" (M#L6029).
- **transposition**: found, but split three ways: "Transposition tonality" (written vs sounding), "Transpose" (an edit that rewrites notes) and "relative tonality" (a playback offset).

### Players

- **part**: found, as `close` via "track". The GP "voice" is a sub-line inside a part.
- **arrangement-role**: no term.
- **instrument-kind**: found. "instrument" / "instrument type" (M#L1482).
- **tuning**: found. "Tuning" (M#L1893).
- **capo**: found. "Capo" (M#L1929); GP adds a "partial capo".
- **adaptation**: ambiguous. No term exists. The nearest is a track's tuning, capo, transposition and chord library taken together.
- **instrument-map**: found. "MIDI and tablature correspondance" (M#L2287).
- **voice**: no term. GP's "Voices" is a false friend; singing is just a track with lyrics.

### Notation

- **lead-sheet**: no term.
- **chart**: ambiguous. The nearest is "Slash" notation plus chord names.
- **transcription**: found, as `related` via "score", "Transcriber" and tablature.
- **lyrics**: found. "Lyrics" (M#L3411).
- **document**: found, as `related` via "Stylesheet" (the page rendering).
- **midi-file**: found. "MIDI export" (M#L5918).
- **gp-file**: found. "score" (M#L1280).

### Data

- **file**: no term. GP uses "file" generically.
- **media-file**: found, as `related` via the audio track.
- **derived-from**: found, as `related` via MIDI export.
- **format**: found. ".gp" and older formats (M#L5819), and ASCII Tab.

### Devices

- **physical-instrument**: found, as `related` via "Line-in" (M#L5097).
- **virtual-instrument**: found, as `related` via "RSE" and "sound bank". RSE is never expanded in the manual.
- **preset**: found. "user sound preset", "Tuning Preset", "template" and "sound".
- **emulation**: ambiguous. "Signature sounds" are inspired by artists' tones rather than modelled devices.
- **parameter**: no term worth recording. Effect settings exist, but there is no named concept for them.
- **state**: no term.

### Sessions and mixing

- **session**: no term, a false friend. "Open last session documents" (M#L1290) means the files left open when the app was last closed.
- **track**: found. "track" (M#L1468); "audio track" is narrower.
- **region**: no term.
- **marker**: found. "section" (M#L1720): the manual says "Sections are markers".
- **port**: found. "MIDI port" (M#L5045).
- **channel**: found, as `close` via "Soundboard" rows. GP's "MIDI channel" means something different.
- **insert**: found. "effect chain" / effect slots (M#L4755).
- **main-mix**: found, as `related` via "mastering" (M#L4991).
- **stem**: found, as `close` via the audio export option for one file per track.
- **technique**: found, as `related` via "playing style". The sense differs.
- **multitrack**: no term, a false friend. "Multitrack view" (M#L1224) shows all tracks at once.

## (c) Gaps

These GP terms matter to how songs are written, learned or exported, but map to no concept.

| GP term (manual) | Why it matters | Proposed concept / nearest |
|---|---|---|
| Voices, multivoice (L1781) | Up to 4 rhythmic layers in one track (bass + melody in fingerpicking); part extraction must merge or split them | New: **notation layer** (avoid "voice", which we use for singing); nearest `part` |
| Notation type: standard / tablature / slash (L1562) | Decides how a part is read; slash is chart-like | New: **notation type** (staff notation, tab, slash, chord chart) under `document` or `transcription` |
| Staves, Clef, grand staff (L1566, L2406) | Tells keys from guitar; clef changes can be transposing | New: **staff**; nearest `instrument-kind` |
| Repeat open/close, Alternate endings, Directions (D.C., D.S., Coda, Fine) (L4081) | The written form is compressed; playback "unrolls" it. Our song-structure and song-bar assume the unrolled order | New: **written form** vs **played order** (unrolled), with a mapping of written bar to song bar; nearest `song-structure` |
| Anacrusis (L2426) | Pickup bar; our song-bar puts it at 0 | New: **pickup** (now only a parenthetical in `song-bar`) |
| master track (L1724) | Holds sections, tempo and master automations for all tracks | Nearest `timeline` (and Logic's Global tracks); maybe **global track** |
| Automations: tempo, volume, pan; sound change (L2119, L4893) | Volume and pan changes in a score; sound changes mark tone switches (clean → dist) | New: **automation**; sound change is nearest `preset` (preset change over time) |
| Triplet Feel (L2440) | Swing/shuffle feel written straight; key for drums and SD3 grooves | New: **feel** (straight / swing / shuffle) in structure-and-time |
| Free time bars (L2454) | Rubato bars break bar→seconds maths | Nearest `meter` / `tempo-map` |
| Effects-related symbols: bend, slide, palm mute, let ring, harmonics, vibrato (L2790) | Most of a tab's information when learning a part | New: **articulation** (playing technique on a note); `technique` is about processing/arranging |
| Dynamics / Nuances (L2782) | Loudness markings | New: **dynamics**, or fold into articulation |
| Playback speed: relative speed, Fixed BPM, Progressive speed / speed trainer, loop, count-in (L4399) | How Tim practises from a file without changing it | New: **practice playback** (playback tempo offset); nearest `tempo` |
| Song inspector / Track inspector, Multitrack view, display modes (Page, Parchment, Screen) (L1029, L1204) | The views an agent reads state from | Device UI, not music; maybe a `view` concept on the studio side; nearest `scope` |
| Stylesheet (L3451) | Page layout, tuning display, chord diagram display | New: **score layout**; nearest `document` |
| Chord diagram library (L6109) | The shapes one track uses | Nearest `adaptation` (it's the "chart or shapes it uses") |
| Partial capo (L1929) | A capo on some strings | Narrower than `capo`; none |
| Playing style: Pick, Finger, Picking, Bass Slap (L1600) | How a part is played | Nearest `arrangement-role`/`technique`; maybe an attribute of `adaptation` |
| Sync points (L409) | Tie a score to a recording | Covered by `tempo-map` (close); maybe a **alignment** relation between a recording's timeline and song bars |
| Sound / sound bank / RSE / effect chain / pedalboard / mastering (L4633) | GP's built-in player | Mapped loosely to `preset`, `virtual-instrument`, `insert`, `main-mix` |
| mySongBook (L7366), Transcriber field | Where a file came from and who made it | Nearest `derived-from`; maybe a **source** attribute on `file` |
| Scale diagram, Find scales from selection (L6153, L6163) | Key/scale analysis tool | Covered by `scale`; the analysis feeds `concert-key` |
| Template (L877) | Default tracks for new scores | Mapped `preset` close |
| Instrument views: fretboard, keyboard, drumkit (L6449) | Learning views | None needed |
| Tuner, Fretlight, Line-in (L6613, L6647, L5095) | Device features | None needed |

## (d) Hard cases

1. GP's "section" covers three of our concepts: `marker`, `section-occurrence` and `section`. The manual says sections "are markers" tied to bars of the master track, so `marker` is `same`. Each one is also one placement with a start bar, which matches `section-occurrence`. GP has nothing that defines a section once for reuse, so `section` can only be `related`. I mapped the term to all three. The `marker` concept already lists "GP section" as an example, which supports this.
2. GP's "beat" is a false friend. Our `beat` is a quarter note. In the manual's rhythm primer a GP beat is the same thing (L337), but in the editing model a beat is a rhythmic slot holding a chord or rest of any length (L1646, "creates a new beat whose duration is the same as that of the preceding beat"). One word covers two meanings in one manual, and only one of them matches ours. I mapped it `related`, low confidence.
3. Transposition is spread over three GP terms with different models. "Transposition tonality" is a standing written-versus-sounding offset per track (our sense). "Transpose" (Tools) rewrites the notes, which changes the music, not the mapping. "relative tonality" is a playback-only offset, like a device's Semitone setting. Two more settings sit on top: the "Concert tone" display switch and the stylesheet option "Capo and shifted tunings impact standard notation". These decide whether the key signature shows the concert key or the written key. As a result, "Key signature" cannot map cleanly to either `concert-key` or `written-key` without knowing both settings. I mapped it `close` to both.
4. Repeats and directions differ from our model. Our `song-structure` and `song-bar` assume a linear, unrolled bar order. GP stores the compressed written form and unrolls it for playback (L4091), and the audio track ignores repeats entirely (L5219). GP bar numbers therefore match neither song bars nor the timeline bars of a DAW. We have no concept for written form versus played order, and the manual does not state how bars are numbered with a pickup.
5. "track" sits between `track` and `part`. GP says a track "is equivalent to an instrument participating in the score" (L1468), which reads like `part` (or even `instrument-kind`). It also has GP "voices" inside it and can hold several sounds. The `track` concept already names "Guitar Pro track", so `same` there and `close` to `part`.
6. Several other choices were close calls. "Song" vs "score" in the inspector naming (Song inspector at L1037, Score Inspector at L4991) made the `song` mapping uncertain. The "chord" score element has no duration, while our `chord` is "a harmony sounding for a length of song time". It is really a chord symbol on a beat. "Voices" collides with our `voice` (singing). "session" and "Multitrack view" are false friends for our `session` and `multitrack`.
7. Some concept definitions are written around Tim's own use, which made them hard to match. `adaptation` ("one way an instrument kind plays the song") and `lead-sheet` describe our derived artefacts, not things a notation editor names. They yield no term, or only a vague `related` (the chord diagram library), and both were hard to decide.

## (e) Effort

The work took about 30 manual lookups: one heading sweep (about 600 headings), about 18 targeted region reads (mostly 50–200 lines each) and about 5 grep batches for terms and line numbers. The manual's headings are good, so heading-first routing worked well.

The concept groups varied in difficulty:

- **Easy groups.** Tempo, meter, tuning, capo, scale, chord symbol, shape (chord diagram), lyrics, MIDI export, formats and presets each have one clearly defined GP term, so these went quickly. Most were found from the heading list alone.
- **Medium groups.** The device and mixing concepts were medium. GP's sound engine (RSE, sound, effect chain, mastering, Soundboard) maps only loosely onto studio concepts, and most of those concepts are out of scope anyway.
- **Hard groups.** Structure and time (section, song bar, beat, song structure, timeline) and harmony keys and transposition were hard. GP's model differs from ours in each: written versus unrolled form, the editing "beat", and concert versus transposed display controlled by two separate settings.
- **Players group.** This group was mixed. Tuning, capo and instrument were easy. Part, voice and adaptation were hard because of false friends and definitions centred on Tim's use.
- **Song group.** This group was trivial but thin: only metadata fields.

The gaps (about 20) are mostly notation-level concepts that a tab editor names and our ontology has not yet needed. These are notation layer, notation type, staff, articulation, feel, pickup, written form versus played order, automation and practice playback.
