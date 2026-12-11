# Grounded capture

> This is phase 1 of the [docs-to-infrastructure plans](docs-to-infrastructure.md) (approved
> 2026-12-10). It depends on [foundations.md](foundations.md). It builds two thin
> build-and-maintain skills and runs them over the pilot set. Both skills end with the run review.

The devices and the published ontologies are the most grounded data the studio has. Capturing them
is mostly mechanical, so this phase also measures how much of the mechanical output Tim has to
correct. That measure is the baseline for how much curation each kind of data needs.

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
   - the pilot devices' catalog entities, once [§2](#2-device-capture) has produced them.
4. Mark each term with one of four judgements:
   - **match:** it anchors a concept we already have;
   - **fills a gap:** it covers something the docs list as missing, such as section kinds, studio
     actions or feel;
   - **mechanics:** it is about labels, mappings or provenance;
   - **out of scope.**
5. Report to Tim:
   - the counts by class and by judgement, and the share in scope;
   - examples of each judgement;
   - collisions with Tim's terms. For example, a standard's "cue" or "project" may mean something
     else than his.
   - a proposed scope: the whole source, a named subset, matches only, or skip. A named subset
     might be some branches or one value list. Matches only means just the URIs for the `match`
     fields.
6. Tim judges whether the taxonomy is useful and how much of it to bring in. His answer is
   recorded as a `decide` event.

The run review compares the agent's proposed scope with Tim's choice. That comparison is the first
measure of how far the agent's judgement can be trusted.

`uv run scripts/ontologies.py analyse ID` does the counting and the mechanical part of the
classifying: label and alt-label matches against concepts.toml, and the hierarchy's branches. The
session judges the rest. If Tim wants to keep the report, it is saved to
`docs/research/ontologies/<id>-analysis.md`.

### 1.2 Import

The import brings in only the scope Tim chose.

- The registry is `data/ontologies/sources.toml`. It has one `[[ontology]]` per source, with
  `id`, `name`, `url`, `licence`, `version`, `fetched`, `format` and `scope`.
- `uv run scripts/ontologies.py fetch ID` downloads the source into a fresh folder,
  `data/ontologies/<id>/`, and keeps the original file. Anything that parses the download runs
  with `-I`.
- `uv run scripts/ontologies.py extract ID --scope …` writes `data/ontologies/<id>/terms.toml`.
  It holds one `[[term]]` per class or concept, with `uri`, `label`, `definition` and `broader`,
  for the chosen scope only.
  - It uses `rdflib` for RDF, and the SSSOM spec's own YAML for SSSOM.
  - The registry entry records the scope and links the `decide` event.

### 1.3 Pilot sources

The analysis runs on one source at a time. Each scope is decided before the next source starts, so
what one analysis teaches shapes the next.

1. SKOS core.
2. The SSSOM model and the semapv justification values.
3. The MusicBrainz Instrument list, through its API or data dump, after its licence is checked.
4. Archive copies of the Music Ontology, Event, Timeline, Keys and Chord ontologies, and the Studio
   Ontology. This step stops at what can be found, and records a `skip` event for the rest.

### 1.4 Writes and confirmation

Tim approves each source, its licence and its scope before anything lands in the repo. The data
lands on a branch, and the `decide` and `write` events go in `data/lineage/ontologies.toml`.

### 1.5 Check on real data

`uv run scripts/vocab.py check` is extended to resolve each concepts.toml `match` against the local
terms, and to report the prefixes it can't resolve. Today none of the 44 concepts with a `match` can
be checked, so the number it resolves is the measure.

## 2. device-capture

`device-capture` captures one device's grounded data: its catalog of entities and its integration
record. It is a thin skill, and Tim checks each step. It runs once per pilot device and ends with
the run review.

### 2.1 Steps

1. Run `uv run scripts/inventory.py show <unit>`.

   If the device has no unit, as the Neve 1073 doesn't, follow the capture workflow in
   [docs/studio/inventory.md](../studio/inventory.md) §7. Tim confirms the new unit. Then run
   `uv run scripts/inventory.py check`.
2. Run the probe, `uv run scripts/inventory.py plugins <unit>`, which writes `[[bundle]]` rows:
   - it reads each component's `Info.plist` `AudioComponents` with `plistlib`;
   - it reads VST3 `moduleinfo.json` with `json5`, where the file exists. On this Mac only 7 of 170
     VST3 bundles have one.
   - for an app, it reads the version from the app bundle.
3. Run `uv run scripts/catalog.py build <unit>`, which drafts the catalog:
   - it turns the manual's headings and glossary into draft `[[entry]]` rows with section and line;
   - it fills `[studio]` from the inventory and the probe.

   The session drafts the meanings, and Tim reviews them in batches.
4. Draft the integration record. Its facts come from the trial setup TOML, the setup doc and
   [agents/control.md](../../agents/control.md), and each keeps its proof.
   - A fact with no proof is marked ❓ and never filled in.
   - A live read adds proof only through a read-only path: one engine call at a time, or an
     AppleScript read.
   - A file-write capability is proven on a test file or a copy, never on the original, and
     recorded 🧪 with the date.
5. Run `uv run scripts/inventory.py check`, which is extended to validate catalogs and
   integrations. It checks:
   - fields and unique ids;
   - that each `applies_to` resolves;
   - that each manual reference resolves;
   - each `on_version` against the unit's version.
6. Run the run review.

### 2.2 Pilot devices in order

The devices run in this order, simplest and best-evidenced first.

1. Crystallizer comes first. Its catalog is rebuilt mechanically and compared with the hand-built
   one. Every hand-built entry should be found again. The misses and the extras are the first
   curation measure.
2. The Neve 1073 becomes a new inventory unit.
   - Four bundles map to one product, which tests `[[bundle]]` with legacy and native variants.
   - Its manual section starts at line 17787 of the UAD plug-ins manual.
   - Its Unison capability, setting the Apollo's preamp from the plug-in, ties it to Console, so
     its run leads into Console's.
3. Superior Drummer 3's trial TOML gives up its integration half to `data/integrations/`. Its 5
   vocab terms join the catalog.
4. UAD Console's integration record is corrected from the Stream Deck bridge evidence of
   2026-12-09:
   - `engine-set` becomes 🧪;
   - `subscribe` is added as 🧪;
   - `ua-midi-control` is retired with an event.

   Its 12 reviewed and 63 draft vocab terms join the catalog for Tim's review.

   `uv run scripts/inventory.py check --versions` should flag the engine schema, whose
   `on_version` is 12.0.0 against Console's 11.9.0. That mismatch is real today, so it tests the
   version check.
5. Guitar Pro 8's 58 draft terms are reviewed into the catalog. Its integration record says what
   `gp_read.py` can read from GP files, and that agents never save from Guitar Pro.
6. Logic Pro is the largest, so its pilot is limited in scope.
   - The catalog draft covers only what the [DAW survey](../research/daw-survey/README.md) covers:
     tracks, regions, the mixer and the global tracks.
   - The integration record starts from what control.md §3 and
     [logic-pro.md §6](../../data/setup/logic-pro.md#6-control-from-an-agent) prove.
   - logic-pro-mcp (github.com/MongLong0214/logic-pro-mcp, MIT), a third-party MCP server, is a
     second source for Logic's integration facts. Tim chose on 2026-12-10 to use it as a
     reference, not to install it. It is the best resource found so far on how Logic's controls
     work through Accessibility, key commands and menus.
   - Its observation records (`docs/observations/*.json`, evaluated at commit e07273b) say which
     Accessibility element, key command or menu reaches what, on which Logic build. Each route
     becomes a `[[capability]]` with its surface: Accessibility, key command, menu or AppleScript.
   - Each finding enters as 🔶 with the record id and commit, and becomes 🧪 only after a retest
     on this studio's en-US Logic 13. Most of its records come from ko-KR Logic 12.3 and 13.0 on
     one host.
   - Its Mackie Control feedback readback is unproven there, so it stays ❓ here.
   - The pilot doesn't try to cover the whole of Logic.

### 2.3 Writes and confirmation

All writes are repo files on a branch. Each batch of entries is shown to Tim before it's written,
and his edits are counted for the baseline. Each write gets one event in
`data/lineage/catalogs.toml` or `integrations.toml`.

### 2.4 Device facts from song-model

Song-model holds device facts in two sections, and each pilot device's run moves its share into
the device's setup doc:

- §3.2, the decisions in force;
- §5.5, what each setup doc gets.

| Setup doc | What moves |
|---|---|
| [logic-pro.md](../../data/setup/logic-pro.md) | The §5.5 section on what Logic reads, what it adds, what it can't represent, and where its settings live, including the rule that section regions carry no notes |
| [superior-drummer-3.md](../../data/setup/superior-drummer-3.md) | The §5.5 section, including the `Offset` placement |
| [guitar-pro-8.md](../../data/setup/guitar-pro-8.md) | The §3.2 rule that agents never save from GP8, and the §5.5 section on GP as a source |

The Scaler and EZkeys parts wait until those devices join a later pilot.

- Each fact keeps its claim mark.
- What a writer doesn't yet do is marked as proposed. For example, no writer writes
  `chordDuration` today.
- After the move, the song-model sections keep only a link for these devices.

### 2.5 Corrections in scope

These stale facts are fixed in the run where their device comes up:

- the UA Midi Control note in `data/inventory/software.toml` and the `stream-deck-app` version
  there (6.8.1, against 7.6.1 in `controllers.toml`), in the Console run;
- [uad-console.md](../../data/setup/uad-console.md) lines 20 and 273, in the Console run;
- control.md's "no write has been tried yet", in the Console run;
- device architecture §6 and §7, which list the starting-conditions pattern as missing although
  [skill-authoring.md](../skill-authoring.md) covers it, at the end of the phase.

## 3. Check for the phase

The phase is done when five things hold:

- `uv run scripts/inventory.py check` passes.
- Each pilot device has a catalog and an integration record.
- `uv run scripts/inventory.py capabilities --md` regenerates the pilot devices' rows of control.md
  §1 between generated markers.
- `docs/skill-runs/` holds a run review for each device and each ontology source, with counts.
- The counts give a first curation baseline for each kind of device: DAW, instrument, notation,
  mixer app and effect.

## 4. Docs that shrink

- Device architecture §5 to §7 become pointers for the pilot devices.
- Song-model §3.2 and §5.5 shrink for Logic, SD3 and Guitar Pro 8.
- The pilot devices' files in vocab/ retire once their terms are in the catalogs.

## 5. Blocking questions

| Question | Default | If Tim picks differently |
|---|---|---|
| **[A2]** Where do terms for directions, roles and levels of proof go? | A fixed list in the schema: three directions and levels 1 to 4 | If they go into the controlled vocabulary, `direction` and `standard` become concept ids that `check` validates |
| **[V4]** Should published ontologies be mirrored locally? | Tim's direction answers this for the pilot sources | Mirroring more is decided after the pilot's run reviews |
| Do vocab/ terms join the catalogs ([foundations §3.2](foundations.md#32-catalogs))? | Yes | vocab/ stays, and catalogs hold only what the generator finds |

## 6. Dependencies

This phase depends on phase 0. Phase 2 starts once the first catalogs exist. `inventory.py` is
also changed in phase 3, so the edits to it go in sequence.

## 7. Progress

Agents check items off and add notes as
[the index §7](docs-to-infrastructure.md#7-working-through-the-plans) sets out. The two skills
have separate checklists, so sessions running side by side don't edit the same lines.

### 7.1 ontology-import

- [ ] `scripts/ontologies.py analyse`, `fetch` and `extract` work
- [ ] `data/ontologies/sources.toml` exists
- [ ] `.claude/skills/ontology-import/SKILL.md` is written to skill-authoring.md
- [ ] SKOS: analysis reported, Tim's scope decided, imported, run review written
- [ ] SSSOM and semapv: analysis reported, Tim's scope decided, imported, run review written
- [ ] MusicBrainz: licence checked, analysis reported, Tim's scope decided, imported, run review written
- [ ] Queen Mary archives: searched, then imported or skipped with an event, run review written
- [ ] `vocab.py check` resolves concepts.toml matches against the local terms, and the count is noted here

### 7.2 device-capture tools

- [ ] `inventory.py plugins` writes `[[bundle]]` rows
- [ ] `scripts/catalog.py build` drafts a catalog
- [ ] `inventory.py check` validates catalogs and integration records
- [ ] `inventory.py check --versions` flags `on_version` mismatches
- [ ] `inventory.py capabilities --md` regenerates control.md §1 rows between markers
- [ ] `.claude/skills/device-capture/SKILL.md` is written to skill-authoring.md

### 7.3 device-capture runs

- [ ] Crystallizer: catalog rebuilt and compared with the hand-built one
- [ ] Crystallizer: integration record written
- [ ] Crystallizer: run review written
- [ ] Neve 1073: inventory unit added, with Tim confirming
- [ ] Neve 1073: four bundles probed, catalog written
- [ ] Neve 1073: integration record written, including Unison
- [ ] Neve 1073: run review written
- [ ] SD3: integration half moved out of the trial TOML
- [ ] SD3: catalog written, with its 5 vocab terms
- [ ] SD3: song-model device facts moved into the setup doc
- [ ] SD3: run review written
- [ ] UAD Console: integration record corrected (`engine-set`, `subscribe`, `ua-midi-control`)
- [ ] UAD Console: catalog written, with its reviewed and draft vocab terms
- [ ] UAD Console: `check --versions` flags the engine schema
- [ ] UAD Console: stale facts in software.toml, uad-console.md and control.md fixed
- [ ] UAD Console: run review written
- [ ] Guitar Pro 8: catalog written from the 58 draft terms
- [ ] Guitar Pro 8: integration record written
- [ ] Guitar Pro 8: song-model device facts moved into the setup doc
- [ ] Guitar Pro 8: run review written
- [ ] Logic Pro: catalog written for the parts the DAW survey covers
- [ ] Logic Pro: integration record written from control.md, setup §6 and logic-pro-mcp
- [ ] Logic Pro: logic-pro-mcp findings retested on en-US Logic 13, with 🧪 dates
- [ ] Logic Pro: song-model device facts moved into the setup doc
- [ ] Logic Pro: run review written

### 7.4 Phase check

- [ ] `inventory.py check` passes
- [ ] Every pilot device has a catalog and an integration record
- [ ] The curation baseline for each kind of device is summarised here
- [ ] Device architecture §5 to §7 point to the new data for the pilot devices
- [ ] The device architecture's claim about the starting-conditions pattern is corrected
- [ ] The pilot devices' vocab/ files are retired

### 7.5 Changes to the plan

None yet.
