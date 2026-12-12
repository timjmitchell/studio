# Grounded capture

> This is phase 1 of the [docs-to-infrastructure plans](docs-to-infrastructure.md). It was
> rewritten on 2026-12-10 after Tim answered phase 0's questions. It depends on
> [foundations.md](foundations.md). It builds two thin build-and-maintain skills and runs them over
> the pilot set. Both skills end with the run review and an observability record.

The devices and the published ontologies are the most grounded data the studio has. Capturing them
is mostly mechanical, so this phase also measures how much of the agents' output Tim has to
correct. The observability records give that measure, which is the baseline for how much curation
each kind of data needs.

## 1. ontology-import

`ontology-import` brings a published vocabulary into the repo as local data, as the manuals are
brought in. It is a thin skill, and Tim checks each step. Each source starts with an analysis, and
only the part Tim judges useful is imported.

### 1.1 Analysis

The analysis writes nothing to the repo. It is the agent's first pass at the judgement Tim makes:
whether the taxonomy is useful, and how much of it.

1. Fetch the source into the scratchpad.
2. Count what it holds: classes or concepts, properties, individuals and value lists, and the depth
   of its hierarchy.
3. Classify each term against what the docs outline. There are four targets:
   - the concepts in [concepts.toml](../ontology/concepts.toml), by group and side;
   - the domains in
     [studio-vocabulary §4.1](../research/studio-vocabulary.md#41-what-it-covers): songwriting,
     arrangement, instrumentation, music theory, time, studio practice, and sound and feel;
   - the four strands in [studio-vocabulary §1](../research/studio-vocabulary.md#1-the-funnel);
   - the pilot devices' catalog entries, once [§2](#2-device-capture) has produced them.
4. Give each term one of four judgements:
   - it matches, because it anchors a concept we already have;
   - it fills a gap the docs list as missing, such as section kinds, studio actions or feel;
   - it is mechanics, because it is about labels, mappings or provenance;
   - it is out of scope.
5. Report to Tim:
   - the counts by class and by judgement, and the share in scope;
   - examples of each judgement;
   - collisions with Tim's terms. For example, a standard's "cue" or "project" may mean something
     else than his.
   - a recommended scope: the whole source, a named subset, matches only, or skip. A named subset
     might be some branches or one value list. Matches only means just the URIs for the `match`
     fields.
6. Tim judges whether the taxonomy is useful and how much of it to bring in. The recommended scope
   and his answer go in the observability record.

Comparing the recommended scope with Tim's choice is the first measure of how far the agent's
judgement can be trusted.

`uv run scripts/ontologies.py analyse ID` does the counting and the mechanical part of the
classifying: label and alt-label matches against concepts.toml, and the hierarchy's branches. The
session judges the rest. If Tim wants to keep the report, it is saved to
`docs/research/ontologies/<id>-analysis.md`.

### 1.2 Import

The import brings in only the scope Tim chose.

- The registry is `data/ontologies/sources.toml`. It has one `[[ontology]]` per source, with
  `id`, `name`, `url`, `licence`, `version`, `fetched`, `format`, `scope` and `prefix`. A source
  with two namespaces gets one id for each, as SKOS and SKOS-XL do.
- `uv run scripts/ontologies.py fetch ID` downloads the source into a fresh folder,
  `data/ontologies/<id>/`, and keeps the original file. Anything that parses the download runs
  with `-I`.
- `uv run scripts/ontologies.py extract ID --scope …` writes `data/ontologies/<id>/terms.toml`.
  It holds one `[[concept]]` per class or concept, with `uri`, `prefLabel`, `definition` and
  `broader`, and one `[[property]]` per property, with `subPropertyOf`, `domain`, `range`,
  `inverseOf` and `characteristics` where the source gives them, and one `[[individual]]` per
  individual, such as a key or a chord quality, with its `type` and its `properties`: its values
  for the properties in scope, as named terms or literals, leaving out anonymous parts such as
  Chord's interval formulas. All of this is for the chosen scope only. A property also carries `required`, `multivalued` and `values` (the values it allows), and a term
  carries `equivalentProperty` or `equivalentClass` for a URI it borrows, where the source gives
  them.
  - It uses `rdflib` for RDF. It reads a LinkML schema, such as the SSSOM spec's own YAML, into
    the same graph, and names each field `<prefix>:<field name>`, such as `sssom:subject_id`.
    It reads a MusicBrainz JSON dump's instruments as SKOS concepts, with `altLabel` from the
    aliases and `exactMatch` from the Wikidata links, which `extract` writes too.
  - `uv run scripts/ontologies.py show ID TERM` prints one term with its fields, every chain of
    parents to the top, and its children. A scope or `show` can name a term by its label when
    its local name is an id, as MusicBrainz's MBIDs are.
  - Each file gets a `[provenance]` table, as [foundations §2.1](foundations.md#21-ontology-datasets)
    sets out.

### 1.3 Pilot sources

The analysis runs on one source at a time. Each scope is decided before the next source starts, so
what one analysis teaches shapes the next. SKOS and SSSOM come before the first device capture,
because catalogs are shaped as SKOS and mappings as SSSOM.

1. SKOS core, with SKOS-XL.
2. The SSSOM model and the semapv justification values.
3. The MusicBrainz Instrument list, through its API or data dump, after its licence is checked.
   Work and Recording identity was left out of session SC (see 7.5).
4. Archive copies of the Music Ontology, Event, Timeline, Keys and Chord ontologies, and the Studio
   Ontology. This step stops at what can be found, and the observability record lists what
   wasn't.

### 1.4 Writes and confirmation

Tim approves each source, its licence and its scope before anything lands in the repo. The data
lands on a branch, and its pull request runs the checks.

### 1.5 Check on real data

`uv run scripts/vocab.py check` is extended to resolve each concepts.toml `match` against the local
terms, and to report the prefixes it can't resolve. Today none of the 44 concepts with a `match` can
be checked, so the number it resolves is the measure.

## 2. device-capture

`device-capture` captures one device's catalog: the terms that matter for working with it, its
integration points, the relations between them, and the reference rigs its manual describes. It is
a thin skill, and Tim checks each step. It runs once per pilot device and ends with the run review.

### 2.1 Steps

1. Run `uv run scripts/inventory.py show <unit>`.

   If the device has no unit, as the Neve 1073 doesn't, follow the capture workflow in
   [docs/studio/inventory.md](../studio/inventory.md) §7. Tim confirms the new unit.
2. For a plug-in or an app, run the probe, `uv run scripts/inventory.py plugins <unit>`, which
   writes `[[bundle]]` rows:
   - it reads each component's `Info.plist` `AudioComponents` with `plistlib`;
   - it reads VST3 `moduleinfo.json` with `json5`, where the file exists. On this Mac only 7 of 170
     VST3 bundles have one.
   - for an app, it reads the version from the app bundle.
3. Run `uv run scripts/catalog.py build <unit>`, which lists candidate terms from the manual's
   headings, glossary and tables, each with its section and line. A MIDI Implementation Chart is
   parsed as a table, one candidate per message row.
4. Recommend the terms to keep, using the selection rule in §2.2, and draft each one's definition
   from its section. Tim reviews them in batches. Each recommendation is a line in the
   observability record.
5. Recommend the relations between the kept terms, and the attributes of each integration entry.
   For example, Program Change `selects` Patch, and Program Change is recognized on channels 1 to
   16.
6. Recommend the reference rigs the manual describes, with their nodes as kinds from the gear
   vocabulary.
7. Bring in the device's existing material:
   - its terms in [vocab/](../ontology/vocab/), with their reviewed state;
   - the integration facts in its trial setup TOML, its setup doc and
     [agents/control.md](../../agents/control.md). Control paths become integration entries and
     relations, and constraints attach to their entries. Each one is a recommendation, and a fact
     no source supports is left out and noted.
8. Prove what can be proved. A live read uses a read-only path only: one engine call at a time, or
   an AppleScript read. A file-write capability is proven on a test file or a copy, never on the
   original. The test is a script in the repo, and its result goes in the pull request.
9. Run `uv run scripts/check.py`, which is extended to validate catalogs. It checks:
   - fields and unique ids;
   - that each edge's ends resolve, and each `relation` is in the list;
   - that each manual reference resolves;
   - that each reference rig's kinds exist in the gear vocabulary.
10. Run the run review, and open the pull request.

### 2.2 Selection

A catalog holds only the terms that matter, not every term in the manual. Tim set three reasons for
a term to matter on 2026-12-10:

| `selected` | What it covers | Examples |
|---|---|---|
| `core` | The main thing the device does | Crystallizer's grain and pitch controls; SD3's kit, instruments and grooves |
| `integration` | Where the device meets other devices | MIDI messages, ports, file formats, AU and VST3 identity, Mackie Control, the ES-8's CTL and EXP jacks |
| `shared` | A concept many devices share, which gives a mapping its value | Patch, preset, bus, send, monitor mix, tempo, transpose |

What these mean in practice is learned from the runs. If Tim's declined recommendations cluster
under one reason, that reason is the one to sharpen, and the skill changes before the next device.

### 2.3 Pilot devices in order

The devices run in this order, simplest and best-evidenced first.

1. Crystallizer comes first. Its catalog is rebuilt and compared with the hand-built one. The
   hand-built catalog has 26 entries chosen without the selection rule. The ones the rule keeps,
   the ones it drops and the ones it adds are the first curation measure.
2. The Neve 1073 becomes a new inventory unit.
   - Four bundles map to one product, which tests `[[bundle]]` with legacy and native variants.
   - Its manual section starts at line 17787 of the UAD plug-ins manual.
   - Its Unison integration, setting the Apollo's preamp from the plug-in, is an edge to the
     Apollo's preamp entry, so its run leads into Console's.
3. The ES-8 and the ES-8 Editor run together.
   - The ES-8's MIDI implementation and its CTL, EXP and loop jacks are integration entries.
   - The "Advanced Applications" chapter of its
     [Owner's Manual](../../data/manuals/boss-roland/Boss-ES-8-Switcher.md) gives the reference
     rigs. For example, "Switching Between Two Amps", the four-cable method and "Using CC to
     control a MIDI-equipped effect unit" are each one rig.
   - The Editor is software with its own catalog. Its integration entries are its MIDI connection
     through a DIN interface and its patch library file. Its link to the ES-8 is an edge.
   - The run tests whether capabilities can be inferred from entries and edges. If an agent can't
     answer "how do I switch amp channels from Logic?" from the catalog, verbs come back as
     entries, and the change is logged in every plan it touches.
4. Superior Drummer 3's trial TOML gives up its integration facts to the catalog. Its 5 vocab terms
   join the catalog.
5. UAD Console's catalog takes its integration facts from the Stream Deck bridge evidence of
   2026-12-09:
   - the engine's `set` and `subscribe` are integration entries, proven by the bridge;
   - the UA Midi Control path is retired, as a declined recommendation with Tim's reason.

   Its 12 reviewed and 63 draft vocab terms are recommended for the catalog, under the selection
   rule.
6. Guitar Pro 8's 58 draft terms are recommended for the catalog, under the selection rule. Its
   integration entries say what `gp_read.py` can read from GP files. Its user notes keep the rule
   that agents never save from Guitar Pro.
7. Logic Pro is the largest, so its pilot is limited in scope.
   - The catalog covers only what the [DAW survey](../research/daw-survey/README.md) covers:
     tracks, regions, the mixer and the global tracks.
   - Its integration entries start from what control.md §3 and Logic's user notes §6 prove.
   - logic-pro-mcp (github.com/MongLong0214/logic-pro-mcp, MIT), a third-party MCP server, is a
     second source for Logic's integration facts. Tim chose on 2026-12-10 to use it as a
     reference, not to install it. It is the best resource found so far on how Logic's controls
     work through Accessibility, key commands and menus.
   - Its observation records (`docs/observations/*.json`, evaluated at commit e07273b) say which
     Accessibility element, key command or menu reaches what, on which Logic build. Each route is
     an integration entry with its surface. Its `prov` cites the record id and commit.
   - Most of its records come from ko-KR Logic 12.3 and 13.0 on one host. A route enters the
     catalog only after a retest on this studio's en-US Logic 13, and the retest is a script in
     the repo.
   - Its Mackie Control feedback readback is unproven there, so it stays out until tested here.
   - The pilot doesn't try to cover the whole of Logic.

### 2.4 Writes and confirmation

All writes are repo files on a branch. Each batch of recommendations is shown to Tim before it's
written, and every recommendation goes in the observability record with its outcome. Catalogs are
ontology datasets, so each gets a `[provenance]` table and per-entry `prov`.

### 2.5 Device facts from song-model

Song-model holds device facts in two sections, and each pilot device's run moves its share out:

- §3.2, the decisions in force;
- §5.5, what each setup doc gets.

Tim's decisions and methods go to the device's user notes. Facts about the device go to its
catalog.

| Device | What moves |
|---|---|
| Logic Pro | The §5.5 section on what Logic reads, what it adds, what it can't represent, and where its settings live, including the rule that section regions carry no notes |
| Superior Drummer 3 | The §5.5 section, including the `Offset` placement |
| Guitar Pro 8 | The §3.2 rule that agents never save from GP8, and the §5.5 section on GP as a source |

The Scaler and EZkeys parts wait until those devices join a later pilot. After the move, the
song-model sections keep only a link for these devices. What a writer doesn't yet do is marked as
proposed. For example, no writer writes `chordDuration` today.

### 2.6 Corrections in scope

These stale facts are fixed in the run where their device comes up:

- the UA Midi Control note in `data/inventory/software.toml` and the `stream-deck-app` version
  there (6.8.1, against 7.6.1 in `controllers.toml`), in the Console run;
- lines 20 and 273 of Console's user notes, in the Console run;
- control.md's "no write has been tried yet", in the Console run;
- device architecture §6 and §7, which list the starting-conditions pattern as missing although
  [skill-authoring.md](../skill-authoring.md) covers it, at the end of the phase.

## 3. Check for the phase

The phase is done when five things hold:

- `uv run scripts/check.py` passes.
- Each pilot device has a catalog, and the two trial setup TOMLs hold no integration facts.
- `uv run scripts/inventory.py capabilities --md` regenerates the pilot devices' rows of control.md
  §1 between generated markers, from the catalogs' integration entries and edges.
- `data/runs/` holds an observability record for each device and each ontology source.
- `uv run scripts/runs.py summary device-capture` gives a first curation baseline for each kind of
  device: DAW, instrument, notation, mixer app, effect and hardware.

## 4. Docs that shrink

- Device architecture §2 and §5 to §7 become pointers for the pilot devices. §3's rule that a
  capability involving two devices is configuration gets corrected: a developer's wiring pattern
  is a reference rig, and only Tim's instance of it is configuration.
- Song-model §3.2 and §5.5 shrink for Logic, SD3 and Guitar Pro 8.
- The pilot devices' files in vocab/ retire once their terms are in the catalogs.
- [device-catalogs.md](../ontology/device-catalogs.md) is cut to its rationale and a link to the
  catalog schema.

## 5. Blocking questions

| Question | Default | If Tim picks differently |
|---|---|---|
| What is the starting list of relations? This absorbs **[A2]** | The relations the inventory uses, plus `selects`, `reads`, `controls`, `transmits` and `recognizes`. The runs add to it | If it joins the controlled vocabulary, each relation becomes a concept id that `check` validates |
| What counts as core for each kind of device? | Learned from the runs, as §2.2 says | A written rule per kind, before the runs |
| **[V4]** Should published ontologies be mirrored locally? | Tim's direction answers this for the pilot sources | Mirroring more is decided after the pilot's observability records |

## 6. Dependencies

This phase depends on phase 0, including the user notes rename. Phase 2 starts once the first
catalogs exist. `inventory.py` is also changed in phase 3, so the edits to it go in sequence.

## 7. Progress

Agents check items off and add notes as
[the index §7](docs-to-infrastructure.md#7-working-through-the-plans) sets out. The two skills
have separate checklists, so sessions running side by side don't edit the same lines.

### 7.1 ontology-import

- [x] `scripts/ontologies.py analyse`, `fetch` and `extract` work
  - 2026-12-11 · SA · branch `sa-import-skos` · commits `26cac65`, `1438496`. Proven on SKOS and SKOS-XL. The first analysis
    dropped SKOS-XL's terms and printed them as full URIs; fixed in `1438496`. The script re-runs
    itself with `python -I` before parsing. Scope grammar: `all`, `classes`, `properties`,
    `terms:A,B`, `branch:A`. Label matching is exact or shared-word against concepts.toml
    labels and alts only, so collisions with a group name (SKOS notation vs the `notation`
    group) are found by the session, not the script.
- [x] `data/ontologies/sources.toml` exists
  - 2026-12-11 · SA · branch `sa-import-skos` · commit `1d438db`. Holds `skos` and `skos-xl`. It has a `prefix` field beyond the
    plan's list (see 7.5). Each source folder keeps the original file unmodified, with a
    `NOTICE`, because the repo is public and the W3C Document License asks for one.
- [x] `.claude/skills/ontology-import/SKILL.md` is written to skill-authoring.md
  - 2026-12-11 · SA · branch `sa-import-skos` · commits `26cac65`, then `bbf1b28`, `2778db1`, `1bbc454`, `edf2282` from the run
    review. It links the run-review include. It is still a draft by skill-authoring.md's test
    until SB runs it unchanged on a second source.
- [x] SKOS and SKOS-XL: analysis reported, Tim's scope decided, imported, observability record written
  - 2026-12-11 · SA · branch `sa-import-skos` · commits `1d438db`, `46edc57`. 38 terms (5 classes, 33 properties), judged 14 matches,
    24 mechanics, no gaps filled and none out of scope. The agent recommended `all` for both,
    and Tim chose it. Tim corrected the judgement of Collection, OrderedCollection and
    hiddenLabel, which he wants. He judged the collisions (SKOS note, notation, mapping, scope)
    settled by the prefix and the context. He didn't keep the analysis. [V7] stays open. The
    record is `data/runs/ontology-import/2026-12-11-skos.toml`.
- [x] SSSOM and semapv: analysis reported, Tim's scope decided, imported, observability record written
  - 2026-12-11 · SB · branch `sb-import-sssom` · commits `73d82b2` (LinkML reader), `b86e3df`
    (import), `8ec5b95` (analysis). SSSOM is v1.1.0a6, the schema the `sssom` validator 0.4.23
    pins, under BSD-3-Clause; semapv is v2026-06-02 under CC0. Every term of both is mechanics:
    Tim pointed out that `maps_to` and `match` are interim fields SSSOM replaces, so they convert
    rather than anchor. The agent recommended named subsets, and Tim chose them: 63 of 90 SSSOM
    terms (no registry or extension terms) and 46 of 62 semapv terms (Matching, MappingReview,
    Normalization, SimilarityMeasure). All 20 justification values resolve to imported semapv
    terms, which phase 2's check needs. The collisions (`confidence`, `license`, "mapping",
    `*_version`) are settled by the file and the context. Tim kept the analysis, in
    `docs/research/ontologies/sssom-analysis.md`. The second run needed four skill changes and
    three script changes, so the skill is still a draft until a run needs none. The record is
    `data/runs/ontology-import/2026-12-11-sssom.toml`.
- [x] MusicBrainz: licence checked, analysis reported, Tim's scope decided, imported, observability record written
  - 2026-12-11 · SC · branch `sc-import-musicbrainz` · commits `7a1de40` (JSON-dump reader),
    `194037f` (import), `5d5d956` (analysis). The instrument list is CC0 core data, from the
    JSON dump of 2026-12-09; the kept archive also holds tags and annotations under CC BY-NC-SA
    3.0, which the reader never reads, and its NOTICE covers both. Instruments only: Work and
    Recording have no vocabulary file (see 7.5). The agent judged 26 of 1,071 terms `matches`
    against Tim's notes, song docs, SD3's roles and the inventory, but Tim pointed out that those
    are notes, not the controlled vocabulary, which is curated later from the published terms
    and the device entities. So the agent recommended `all`, and Tim chose it. Tim decided to
    ignore MusicBrainz's hierarchy, which is organological and patchy (Hammond organ is under
    both organ and analog synthesizer; bass guitar isn't under guitar); it stays in terms.toml
    unused. MusicBrainz's generic *bass* suits Tim's use of the word; its *keyboard* is narrower
    than "keys", left to curation. `voice` has no counterpart. There is a cymbal but no crash,
    ride, splash, china or floor tom, which is where SD3's entities meet it. Tim kept the
    analysis, in `docs/research/ontologies/musicbrainz-instrument-analysis.md`. The third run
    needed four skill changes and two script changes, so the skill is still a draft. The record
    is `data/runs/ontology-import/2026-12-11-musicbrainz-instrument.toml`.
- [x] Queen Mary archives: searched, then imported or listed as not found, observability record written
  - 2026-12-11 · SD · branch `sd-import-queen-mary` · commits `46dac3f` (MO), `fcc78f6` (Event),
    `62a2f39` (Timeline), `c935b28` (Keys), `e6a8261` (Chord), `ee2849e` (Multitrack), `76672fd`
    (analysis). The original sites are down, so each file comes from the publishers' GitHub
    repositories, pinned by commit, and was checked against what the namespace served (Wayback
    captures and LOV harvests): Event and Multitrack are byte-identical, the rest match term for
    term. The Studio Ontology was not found apart from its Multitrack module: no file for its
    device, connectivity, mixer, microphone, signal-processing, edit or studio modules exists
    anywhere searched. MO, Event, Timeline and Chord are CC BY; Keys and Multitrack state no
    licence and are kept under the motools SourceForge project's BSD License, at Tim's choice.
    Scopes: MO's production workflow (73 of 239, without the release layer), Event without its
    inverses (10 of 21), and all of Timeline (66), Keys (53), Chord (61, with its notes) and
    Multitrack (30). `extract` now writes individuals (keys, notes, chord qualities). Tim judged
    the scope on each source's merits, not on matches. The walk-through produced his definitions
    of signal (live only), sound, transducer, recording and interval, and an open question on
    where performance ends, all in `docs/research/ontologies/queen-mary-analysis.md`. The fourth
    run needed seven skill changes and three script changes, so the skill is still a draft. The
    record is `data/runs/ontology-import/2026-12-11-mo.toml`.
- [ ] `vocab.py check` resolves concepts.toml matches against the local terms, and the count is noted here
  - 2026-12-11 · SD · not started. After SD, 24 of the 36 distinct Queen Mary match terms in
    concepts.toml have a local term. The 12 that don't are the 11 Studio Ontology terms with no
    file and `mo:media_type`, which is outside MO's scope.

### 7.2 device-capture tools

- [ ] `inventory.py plugins` writes `[[bundle]]` rows
- [ ] `scripts/catalog.py build` lists candidate terms from headings, glossaries and tables
- [ ] `scripts/check.py` validates catalogs: ids, edges, relations, manual references, reference rig kinds
- [ ] `inventory.py capabilities --md` regenerates control.md §1 rows between markers
- [ ] `.claude/skills/device-capture/SKILL.md` is written to skill-authoring.md

### 7.3 device-capture runs

- [ ] Crystallizer: catalog rebuilt and compared with the hand-built one
- [ ] Crystallizer: observability record written
- [ ] Neve 1073: inventory unit added, with Tim confirming
- [ ] Neve 1073: four bundles probed, catalog written, including the Unison edge
- [ ] Neve 1073: observability record written
- [ ] ES-8: catalog written, with its MIDI implementation and jacks as integration entries
- [ ] ES-8: reference rigs written from the Advanced Applications chapter
- [ ] ES-8 Editor: catalog written, with its edge to the ES-8
- [ ] ES-8: check passed, an agent answers "how do I switch amp channels from Logic?" from the catalogs alone, or verbs come back
- [ ] ES-8 and Editor: observability record written
- [ ] SD3: integration facts moved out of the trial TOML into the catalog
- [ ] SD3: catalog written, with its 5 vocab terms
- [ ] SD3: song-model device facts moved into the user notes and the catalog
- [ ] SD3: observability record written
- [ ] UAD Console: catalog written, with `set` and `subscribe`, and UA Midi Control retired
- [ ] UAD Console: reviewed and draft vocab terms recommended under the selection rule
- [ ] UAD Console: stale facts in software.toml, its user notes and control.md fixed
- [ ] UAD Console: observability record written
- [ ] Guitar Pro 8: catalog written from the 58 draft terms
- [ ] Guitar Pro 8: song-model device facts moved into the user notes and the catalog
- [ ] Guitar Pro 8: observability record written
- [ ] Logic Pro: catalog written for the parts the DAW survey covers
- [ ] Logic Pro: logic-pro-mcp routes retested on en-US Logic 13, and the passing ones added
- [ ] Logic Pro: song-model device facts moved into the user notes and the catalog
- [ ] Logic Pro: observability records written

### 7.4 Phase check

- [ ] `scripts/check.py` passes
- [ ] Every pilot device has a catalog, and the trial setup TOMLs hold no integration facts
- [ ] The curation baseline for each kind of device is summarised here
- [ ] Device architecture §2 and §5 to §7 point to the new data, and §3's rule is corrected
- [ ] The device architecture's claim about the starting-conditions pattern is corrected
- [ ] The pilot devices' vocab/ files are retired, and device-catalogs.md is cut down

### 7.5 Changes to the plan

- 2026-12-10 · S1 · Integration records were dropped. Integration points are catalog entries, and
  capabilities are inferred from entries and edges until the ES-8 run shows otherwise. Catalogs
  are selective, under the rule in §2.2. Reference rigs were added. The ES-8 and the ES-8 Editor
  joined the pilot. Proof fields, version checks and lineage events were replaced by checks in
  the pull request and observability records. Tim decided all of this on 2026-12-10.
- 2026-12-11 · SA · `terms.toml` gains `[[property]]` entries beside `[[concept]]`, because SKOS
  is 33 properties and 5 classes. The registry gains a `prefix` field, which `vocab.py check` needs
  to resolve terms such as `skos:exactMatch`. A source with two namespaces gets one id for each,
  so SKOS and SKOS-XL are `skos` and `skos-xl`. Tim agreed on 2026-12-11. Changed §1.2.
- 2026-12-11 · SB · `ontologies.py` reads LinkML YAML, because SSSOM publishes its schema in no
  other form. `terms.toml` gains `required`, `multivalued`, `values`, `equivalentProperty` and
  `equivalentClass`, which phase 2's mapping-set check needs. The scope grammar gains `not:A,B`,
  and `extract FILE --scope` is a dry run. Tim agreed on 2026-12-11. Changed §1.2.
- 2026-12-11 · SC · MusicBrainz's Work and Recording identity was left out of SC, which imported
  the instrument list only. MusicBrainz publishes no vocabulary file for them: its XML schema is a
  web-service grammar under CC BY-SA 2.5, and its work and relationship types are rows in the
  full database dump. Whether to take them up later stays open. Tim decided on 2026-12-11.
  Changed §1.3 and the index's pilot set.
- 2026-12-11 · SC · `ontologies.py` reads MusicBrainz JSON dumps, because MusicBrainz publishes
  no RDF. `terms.toml` gains `altLabel` and `exactMatch`, a scope can name a term by its label,
  and `show ID TERM` prints one term with its parent chains. Tim agreed on 2026-12-11. Changed
  §1.2.
- 2026-12-11 · SD · `terms.toml` gains `[[individual]]`, with `type` and `properties`, because
  the Keys and Chord ontologies hold most of their terms as individuals (keys, notes, chord
  qualities), and `extract` dropped them. Each individual is its own entry; its links to other
  named terms are kept, and anonymous nested parts (Chord's interval formulas) are left out. The
  analysis counts a namespace under the source's own, as Chord's notes are in `chord/note/`. Tim
  agreed on 2026-12-11. Changed §1.2.
