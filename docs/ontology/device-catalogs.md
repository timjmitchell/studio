# Device catalogs

> 🚧 This is a proposal (2026-12-08), like everything in [docs/ontology/](README.md). The first
> catalog is [Soundtoys Crystallizer](../../data/catalogs/soundtoys-crystallizer.toml). The
> mappings and the generator aren't built yet. Since 2026-12-10 the catalog schema is
> [data/catalogs/README.md](../../data/catalogs/README.md), which reshapes catalogs as SKOS
> concept schemes. Where this doc and the schema differ, the schema holds.

A device catalog is an index of one studio device's entities, like the index at the back of a
book. It lists the things and named features the device has, in the developer's words, and points
to where the manual explains each one and where Tim's studio implements it. It's the canonical
vocabulary for that device, as defined by its own sources, so it would be true in anyone's
studio apart from the pointers to Tim's.

Examples are Universal Audio Console's "Cue", which would be more commonly understood as a
"monitor mix" or a "headphone mix", and Logic's "Summing Stack", which might be more commonly
understood as a "track group" combined with a "submix". Mappings link these terms to our
canonical concepts in [concepts.toml](concepts.toml) and to each other, so that agents can quickly
and easily translate across devices. This helps with what is already documented in the studio,
but also helps when new products and devices are added, or when agents are called on to
investigate options for new products and devices to solve a particular problem.

The catalogs also help an agent resolve names for gear used in the studio. "The Mellotron", "an
aux channel" or "an EZkeys groove" are terms that refer to devices and to particular components of
those devices, and the agent has to identify which device and which component is meant. Often a
term combines concepts: "the Mellotron" may refer to a virtual instrument plug-in on a particular
track in a DAW session. A phrase like "Let's try a guitar amp on the Mellotron to give it grit"
means that the agent needs to identify the track where the Mellotron is, find its plug-in insert
slot, pick a slot after it, and locate a guitar amp plug-in to route in series. The words might
name the original instrument the device emulates (Mellotron), or a more generic instrument, such
as the orchestration role it's playing ("strings").

## What a catalog holds

- A catalog holds nouns only: the things a device has (a channel, a session, a preset), its
  named features (Unison, Flex Time, Cue Mirror) and its controls (Splice, Recycle, Mix). A
  useful test is whether you can say "the X" or "an X".
- It holds every noun the manual gives a heading or a glossary entry, whether other devices have
  the same thing or not. Nouns seen only on the device's panel or in its files go in too, with
  that observation as the source.
- Procedures stay out. How to do something in one app is in its manual, one hop from the entry.
  How to do something across the studio, or toward one of Tim's goals, is a skill or an agent.
- Each entry has the term exactly as the developer writes it, its kind (thing, feature or
  control), its section in the manual, and a one-line meaning taken from that section.
- An entry can point to Tim's studio: the files, presets, user note and preferences where he
  implements it.
- A catalog records the developer's claims: the general concepts its sources say the device and
  each entry are or do, in their words, such as Crystallizer's "granular echo synthesizer", or
  Low Cut's "high-pass filter". They're the device's own statements, so they belong to the
  catalog, and they're where mappings to concepts start.
- A catalog also records what the device is based on, as its own sources say: the original it
  emulates or recreates, its maker, its year and the sources. Crystallizer's says it recreates the
  Eventide H3000's Reverse Shift effect (circa 1986). It's critical context for an agent choosing
  an effect.
- A device gets its inventory unit before its catalog is made, so the inventory stays the one
  door.

A catalog is a shallow query surface. An agent finds a term in one lookup, then follows a pointer
into the manual or the studio for the detail. A term missing from a catalog sends the agent to the
manual (through the kb skill), the device's files and live state, and the developer's website.

## Pointers to Tim's studio

- A catalog's `[studio]` table points to the device as Tim has it: the inventory unit, the setup
  doc, where it's installed, its settings file and its preset folders.
- An entry's `studio` list points to the parts of the studio that implement that one entry, such
  as the preset folders for "preset", or the setups in the
  [preferences](../studio/preferences.md) that use a Console cue.
- A pointer names a location id from the device's setup TOML (`uad-console.engine-ini`) once the
  device has one. Until then it gives the path.
- The setup TOML's `holds` field points the same way from the other side, so one can be
  generated from the other.

## Mappings

- Mappings are separate datasets, in the shape of SSSOM. Each one links a subject (a catalog
  entry, such as `soundtoys-crystallizer:Recycle`) to an object (a concept, another catalog's
  entry, or a named model) with a predicate.
- The predicates are the SKOS ones (same, close, narrower, broader, related) plus `emulates`,
  which links the original a catalog names to the shared list of named models.
- Each mapping records its author (an agent or Tim), a confidence and a justification. Tim's review
  is recorded on the mapping.
- Agents make mappings as they need them. Building an agent for Console, for example, maps the
  Console terms that agent uses.
- A concept that entries from several devices map to is a common target. That's where agents
  translate between devices, and where they find targets for actions.
- Mappings are written in TOML and exported as SSSOM TSV for other tools.

## How a catalog is generated

Generating a catalog is mechanical, so an agent can do it and re-run it at any time.

1. The agent walks the converted manual's headings and glossary, and adds an entry for each noun
   with its section, page and one-line meaning.
2. It adds nouns from the device's panel and files that the manual doesn't cover, with the
   observation as the source.
3. It reads the machine for the `[studio]` table, starting from the device's inventory unit: the installed bundles and versions, the
   settings file and the preset folders (🏷).
4. It records what the device is based on, from the manual and the developer's pages, with a
   year from a source.
5. It points entries at the studio where the match is plain, such as "preset" to the preset
   folders. Tim looks over those pointers.
6. A check confirms that every manual reference and every path exists.

## Named models and emulation

Emulation links follow the Audio Effect Ontology (AUFX-O, 2016), with three additions of ours:
named models, emulation and a year.

1. The audio effect is what a device does, such as compression, reverb, EQ or delay. It's a
   proposed concept (`audio-effect`), matched to `aufx:Effect` and the Studio Ontology's
   `AudioEffect`.
2. The design is the level agents filter on. Compressors can be FET, opto, VCA or vari-mu,
   reverbs plate, spring or chamber, and EQs tube or passive. Delays can be tape or
   bucket-brigade, and keyboards include string machines and tape-replay keyboards. Designs are
   concepts, in a small SKOS tree under each effect or instrument kind. They match `aufx:Model`,
   which AUFX-O defines as "an algorithm or mechanism that reproduces an effect".
3. The named model is a particular original, such as the 1176, the LA-2A or the Mellotron M400.
   Models are in a shared list that Tim curates. AUFX-O has no class for them, and the nearest is
   `aufx:ProductFamily`.
4. The revision is where the original's circuit lives, as in the 1176's Rev A, Rev E and AE, or
   the LA-2A's Gray and Silver. Revisions sit under their model and are close to
   `aufx:Implementation`.
5. The product is what emulates the original, such as UAD 1176 Rev A, Arturia Mellotron V or
   Logic's Compressor set to Vintage FET. Its catalog names the original, and an `emulates`
   mapping links that to a revision, a model or a design in the shared list.
6. The unit is Tim's install, and the instance is the copy on track 4 in one session. They're
   recorded in the inventory and read from live state.

- The year belongs to the original and sits on the model or the revision. It gives a sense of
  vintage or modern, so a decade is often enough, with `circa = true` when it's approximate.
- Years come from a source (the developer's page usually gives the original's year), never from
  memory. The Timeline ontology's `tl:atYear` can carry it in an export.

## What the experiment showed

On 2026-12-07 three agents drafted vocabularies from the concepts and the manuals alone: UAD
Console (blind, scored against the 12 hand-made terms), Ableton Live and Guitar Pro 8.

- Each draft took about 5 minutes and 20 to 35 manual lookups.
- Finding terms was easy. Choosing the relation (same, close, narrower, broader, related) took
  most of the time. That's why catalogs are now mechanical and mappings come later, when an agent
  needs them.
- Every product agreed with the concepts in some places and differed in others, and each had
  false friends. "Session" differed in all three, UA's "monitor mix" is the main mix, and Live's
  "Cue" is a solo.
- Some drafts proposed concepts that were missing, such as send, tap point and mix source.

## What exists now

- The [Crystallizer catalog](../../data/catalogs/soundtoys-crystallizer.toml) is the first one.
- The hand-made vocabularies in [vocab/](vocab/) (29 terms for 5 devices) hold terms and their
  mappings together. Their terms become catalog entries, and their `maps_to` lists become each
  device's first mapping set. The readable view is the generated [glossary](glossary.md).
- The three drafts and their logs are in [vocab/drafts/](vocab/drafts/): UAD Console (63 terms),
  Ableton Live (53) and Guitar Pro 8 (58). Their terms can seed those catalogs.

## The plan

1. Review the Crystallizer catalog and settle the format.
2. Write the generator and the check, then catalog the devices with user notes: Console, SD3,
   Logic Pro, EZkeys, Scaler and the Boss units.
3. Split the hand-made vocabularies into catalogs and mapping sets, and move `vocab.py` to the
   mappings, with the SSSOM export.
4. Write the plug-in probe, so the inventory lists every installed plug-in.
5. Add `audio-effect` and `design` to [concepts.toml](concepts.toml), start the named-models list,
   and pilot `emulates` on keyboards and compressors.
6. Teach the [device skill](../../.claude/skills/device/SKILL.md) to look up the catalog before
   searching the manual.

## Open questions

- ❓ Is "design" the right word for the filter level, or does Logic's "circuit type" fit better?
- ❓ Should Logic's own instruments and effects get catalog entries, even though they're inside
  Logic and not separate plug-ins?
- ❓ Where do Kontakt libraries go? They're sound libraries inside one plug-in.
