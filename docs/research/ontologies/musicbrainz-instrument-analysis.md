# MusicBrainz instrument analysis

This is the analysis behind the 2026-12-11 import of the MusicBrainz instrument list, from session
SC of [grounded-capture §1](../../plans/grounded-capture.md#1-ontology-import). Tim approved the
source, its licence and the scope on 2026-12-11. The imported data is in
[data/ontologies/musicbrainz-instrument/](../../../data/ontologies/musicbrainz-instrument/), and the
run's record is `data/runs/ontology-import/2026-12-11-musicbrainz-instrument.toml`.

## 1. What the source is

The instrument list is a set of terms of a domain: 1,064 musical instruments and the 7 types that
group them. It is the first source imported that names things in the music itself. SKOS, SSSOM
and semapv were machinery for vocabularies.

Importing it gives `instrument-kind` a published layer to match against, with a stable URI for each
instrument, such as `mbi:aa3b54ec-9cc8-409c-a2d9-f960e65bf5f5` for the Rhodes piano. Until now
the only match was `mo:Instrument`, from a Music Ontology file that hasn't been found. 966 of the
instruments also carry an `exactMatch` to Wikidata, which is a route to Hornbostel–Sachs and to
names in other languages later.

The plan's pilot set also named MusicBrainz's Work and Recording identity. Tim kept this session
to the instruments. MusicBrainz has no vocabulary file for Work and Recording: its XML schema
([mmd-schema](https://github.com/metabrainz/mmd-schema)) is a grammar for its web-service format,
under CC BY-SA 2.5, and its work types and relationship types are rows in the multi-GB database
dump.

## 2. File, version and licence

MusicBrainz publishes no RDF or schema file for its instruments, only its web service and its
data dumps. The instrument entity is one 458 KB file in each JSON dump, so a single download gets
the whole list. A dump's folder is dated and doesn't change, so its URL pins the version as a tag
would. The file is from the dump of 2026-12-09 (`20261209-001001`, schema 31), and its sha256
matches MusicBrainz's `SHA256SUMS`.

`scripts/ontologies.py` gained a reader for it. Each instrument becomes a `skos:Concept`:

| MusicBrainz field | terms.toml field |
|---|---|
| MBID | `uri`, `https://musicbrainz.org/instrument/<mbid>` |
| name | `prefLabel` |
| aliases, in English or with no locale | `altLabel` |
| description | `definition`, with MusicBrainz's HTML as published |
| disambiguation comment | `scopeNote` |
| `subtype` and `children` relations to another instrument | `broader` |
| Wikidata URL | `exactMatch`, as a Wikidata entity URI |
| type (Wind instrument, …) | `broader`, to a top concept at `urn:uuid:<type id>`, for an instrument with no instrument above it |

MusicBrainz publishes no URL for a type, so a type's URI is a URN formed from its id. The reader
leaves out images, other URLs, links to areas, artists and labels, and the instrument relations
outside the hierarchy (`parts`, `derivation`, `hybrid of`, `related to`, `invented` and origin).

The instrument data is MusicBrainz core data, under CC0 1.0
([Data License](https://musicbrainz.org/doc/About/Data_License)). The archive also holds the tags
of 739 instruments and the annotations of 49, which MusicBrainz classes as supplementary data
under CC BY-NC-SA 3.0, although the archive ships only a CC0 `COPYING`. The reader never reads
them. Tim chose to keep the archive unmodified, and its NOTICE credits MusicBrainz and states both
licences.

## 3. MusicBrainz's hierarchy

The hierarchy sorts instruments by how they make sound, in the tradition of organology, and
editors add it one link at a time. Tim's notes sort instruments by how a player thinks of them.
Tim decided to ignore the hierarchy: it stays in terms.toml as published, and the studio uses the
instruments only as leaves.

Hammond organ shows how the hierarchy can disagree with itself. It has two parents, and each leads
to a different type:

```text
Wind instrument  (type)                  Electronic instrument  (type)
└── wind instruments                     └── analog synthesizer
    └── organ                                ├── Minimoog, Moog
        ├── pipe organ, reed organ           ├── clavioline, ondioline, trautonium
        └── electronic organ                 └── Hammond organ
            ├── farfisa, telharmonium
            └── Hammond organ
```

Bass guitar shows the gaps where no editor added a link. Bass guitar isn't under guitar, and synth
bass is far away under synthesizer:

```text
String instrument  (type)                 Other instrument  (type)
├── guitar                                └── bass  (the generic credit)
├── bass guitar
│   ├── electric bass guitar              Electronic instrument  (type)
│   ├── acoustic bass guitar              └── … synthesizer
│   └── fretless bass                         └── bass synthesizer
└── double bass
```

These are the counts under each type, by following `broader` to the top. 34 instruments have two
or more parents, 4 of them reach two types, and claviorganum has neither a parent nor a type.

| Type | Instruments |
|---|---|
| String instrument | 366 |
| Wind instrument | 321 |
| Percussion instrument | 299 |
| Electronic instrument | 42 |
| Ensemble | 20 |
| Other instrument | 14 |
| Family | 5 |

## 4. Judgements

The judgements were made against Tim's notes, song docs, SD3's drum roles and the inventory's
kinds, because concepts.toml has only one concept here, `instrument-kind`, and MusicBrainz's
instruments are values of it. Tim pointed out that this layer is the controlled vocabulary still
to come. It will be curated once the published terms come in from the top and the device entities,
such as SD3's kit pieces, from the bottom. So the judgements are a first guess at what curation
will look at, not a filter, and the scope is the whole list.

| Judgement | Terms | Share |
|---|---|---|
| `matches` | 26 | 2.4% |
| `fills-gap` | 0 | |
| `mechanics` | 0 | |
| `out-of-scope` | 1,045 | 97.6% |

The script found 125 terms with an exact or shared-word match. Nearly all were noise from
"guitar", which also appears in Tim's labels "Guitar Pro file", "my guitar" and "how the guitar
plays it".

These instruments are out of scope by the rule but plausibly needed by a song: trumpet, tenor
saxophone, trombone, violin, cello, clavinet, mellotron, vibraphone, congas, Minimoog, drum
machine, sampler, talkbox and pedal steel guitar. The 7 types and grouping entries such as "wind
instruments" and "membranophone" are out of scope because the hierarchy is ignored.

These are the 26 matches, with where the studio names each one.

| Instrument | URI | Named in |
|---|---|---|
| guitar | `mbi:63021302-86cd-4aee-80df-2270d54f4978` | concepts.toml alt, song docs |
| electric guitar | `mbi:7ee8ebf5-3aed-4fc8-8004-49f4a8c45a87` | song docs (`instrument: guitar`) |
| acoustic guitar | `mbi:00beaf8e-a781-431c-8130-7c2871696b7d` | song docs (`instrument: guitar`) |
| guitar synthesizer | `mbi:0282b785-f94a-4f7e-b51d-062152ac6700` | inventory kind `guitar-synth` |
| bass | `mbi:6505f98c-f698-4406-8bf4-8ca43d05c36f` | song docs (`instrument: bass`) |
| bass guitar | `mbi:17f9f065-2312-4a24-8309-6f6dd63e2e33` | song-model §2 |
| electric bass guitar | `mbi:0b9d87fa-93fa-4956-8b6a-a419566cc915` | song docs (`instrument: bass`) |
| piano | `mbi:b3eac5f9-7859-4416-ac39-7154e2e8d348` | model §4.5, song-model §2 |
| electric piano | `mbi:75b8297f-d9fe-455d-85cf-d62843f14da5` | model §4.5 |
| Rhodes piano | `mbi:aa3b54ec-9cc8-409c-a2d9-f960e65bf5f5` | model §4.5 alt, song-model §2 |
| Wurlitzer electric piano | `mbi:faf35fe4-cbd2-497b-a5a3-40bc2c59c446` | model §4.5 alt (Wurli) |
| organ | `mbi:55a37f4f-39a4-45a7-851d-586569985519` | concepts.toml alt, model §4.5 |
| Hammond organ | `mbi:0fa6ef90-4c92-4456-9965-ad3f96c51db3` | model §4.5 alt |
| farfisa | `mbi:40243f27-1011-491b-8b06-28c48749b960` | model §4.5 alt |
| reed organ | `mbi:20443ce3-cde1-4968-b7cc-65e45bb9714f` | model §4.5 |
| harmonium | `mbi:c43c7647-077d-4d60-a01b-769de71b82f2` | model §4.5 alt |
| pipe organ | `mbi:39d85868-3476-45cc-94d0-3d43e3135921` | model §4.5 |
| synthesizer | `mbi:4a29230c-5ab5-4eff-ac59-4a253f3561a0` | song docs (Scaler), model §4.5 |
| drums (drum set) | `mbi:12092505-6ee1-46af-a15a-b5b468b6b155` | song-model §2, SD3 |
| snare drum | `mbi:947cca7d-74c6-4044-b6cc-71a1180d0b28` | SD3 roles.toml |
| bass drum | `mbi:e78b40c0-acc8-4db8-911a-adf991e0c73d` | SD3 roles.toml (kick) |
| hi-hat | `mbi:6d328aab-3bee-4d9d-b400-e1e71ff96f37` | SD3 roles.toml |
| tom-tom | `mbi:80eb5b78-b3eb-401a-b774-6a922cfee238` | SD3 roles.toml |
| cymbal | `mbi:0fe1a768-45ba-49e4-8363-14db8e73ca85` | SD3 roles.toml (crash, ride, splash, china) |
| tambourine | `mbi:4431f7b0-69a4-49ee-b84f-15dda19fb70c` | SD3 roles.toml |
| strings | `mbi:32eca297-dde6-45d0-9305-ae479947c2a8` | model §4.5 |

MusicBrainz has *cymbal* but no crash, ride, splash or china, and no floor tom, all of which SD3's
roles.toml uses. That is where SD3's entities and MusicBrainz will meet in curation.

## 5. Collisions

The namespace prefix settles a collision in data, and "MusicBrainz bass" settles it in prose.
Tim's answers on 2026-12-11 changed the first reading of both candidates.

- MusicBrainz's *bass* is the generic credit for any bass instrument. Tim agreed that this is how
  he uses the word: a synth bass is still a bass, and the device, the notation and the track's
  data (audio or MIDI, the plug-in, the label) say which one. So it is a good anchor, not a
  collision.
- MusicBrainz's *keyboard* is one electronic instrument, which holds synthesizer and Hammond organ
  but not piano. Tim noted that players say "keys" or "keyboard player" for someone who covers
  piano, electric piano, organ and synth. That is a real difference, left to curation.

The `voice` concept has no counterpart. MusicBrainz records vocals as a relationship attribute,
outside the instrument list, and its *voice synthesizer* is a synth. So `voice` can't take a
match from this source.

## 6. Scope

The judgements first pointed to the 26 matches. The agent recommended `all` once Tim set out the
layers, and Tim chose it: 1,071 terms, the hierarchy kept as published but unused. Leaving out the 7 types
(`all` with `not:` the seven, 1,064 terms) would have left every top-level instrument's `broader`
pointing outside the file.

The full term table can be regenerated with `uv run scripts/ontologies.py analyse
musicbrainz-instrument`.
