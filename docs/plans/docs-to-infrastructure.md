# Docs to infrastructure

> This is the index of the plans approved by Tim on 2026-12-10. Implementation is a separate step
> that Tim starts. The plans themselves change nothing.

The studio's design lives in prose across three docs: [song-model.md](../ontology/song-model.md),
[studio-device-architecture.md](../research/studio-device-architecture.md) and
[studio-vocabulary.md](../research/studio-vocabulary.md). Every agent has to re-read and interpret
them. These plans move that design into data that agents query and skills that act on it. Each doc
ends up retired or cut down to the rationale behind data that lives somewhere else.

## 1. Approach

Tim set the approach on 2026-12-10.

- The first phase of every dataset is a pilot subset with some variety. It doesn't cover every
  device or song. The aim is to learn before processing the whole system and the repo.
- The work builds toward the studio's build-and-maintain agents, whose job is to capture and
  update data. They start as thin skills with a lot of human-in-the-loop (HITL) checking.
- Every run ends by judging how to improve the skill, the code or the dataset.
- The most grounded data comes first: the devices and the published ontologies. Capturing it is
  mostly mechanical.
- Measuring how much of the mechanical output Tim has to correct gives a baseline for how much
  curation each kind of data needs.

## 2. Pilot set

These six devices make up the device pilot.

| Device | Why it's in the pilot | What exists today |
|---|---|---|
| Logic Pro | The DAW is the central host and hub | Inventory unit `logic-pro`; three Apple user guides; a setup doc with an AppleScript section; 9 reviewed vocab terms; the [DAW survey](../research/daw-survey/README.md). No setup TOML |
| Superior Drummer 3 | It stands for virtual instruments | Inventory unit; manual; trial setup TOML; `sd3.py`, `roles.toml`, `midi-maps/`; 5 vocab terms |
| Guitar Pro 8 | It stands for songs and notation | Inventory unit; user guide; setup doc; 58 unreviewed draft vocab terms and a log; `gp_read.py`. No setup TOML |
| UAD Console | It is the mixer app with a live engine | Inventory unit; mirrored manual; a trial setup TOML that has gone stale; `engine-schema.json`; snapshots; 12 reviewed and 63 draft vocab terms |
| UAD Neve 1073 | It is an audio effect with Unison, a plug-in that also sets the Apollo's preamp hardware | No inventory unit. Four bundles are installed: `UAD Neve 1073`, `UAD Neve 1073 Legacy`, `UAD Neve 1073SE Legacy` and `uaudio_neve_1073`, probably the native UADx version 🔶. The UAD plug-ins manual covers it from line 17787 |
| Soundtoys Crystallizer | It stands for the Soundtoys effects | Inventory unit; manual; the only hand-built catalog, with 26 entries. Rebuilding it mechanically and comparing gives the first curation measure |

The published-ontology pilot covers four sources:

- SKOS and SSSOM, with the semapv justification values;
- the MusicBrainz Instrument list, and its Work and Recording identity;
- the AU and VST3 categories of the pilot plug-ins, read from their bundles;
- archive copies of the Music Ontology and Studio Ontology files, which may not be found.

Tim's direction to make the published ontologies available locally answers [V4] for this subset.
Whether to mirror more stays open.

The song pilot is Car, Mama, and `music/club-business/carry-on/`, a folder with only a song doc.
It comes last.

## 3. Rules every plan follows

These rules come from [CLAUDE.md](../../CLAUDE.md) and from Tim's decisions while the plans were
reviewed.

### Live surfaces and test writes

- Live surfaces stay read-only throughout this work. That means the UA Mixer Engine (one throttled
  connection on TCP 4710, one call at a time), Logic over AppleScript, and MIDI to gear. Opening an
  app or a plug-in is Tim's step, or one he approves.
- An agent may prove a write capability on a test file of its own, or on a copy of an existing
  file, and read the result back. For example, it can copy an SD3 preset or a Logic project to a
  test name, write to the copy and dump it.
- It never writes the original. It marks the result 🧪 with the date, and it removes or names its
  test files so they can't be mistaken for Tim's.

### Writes

- A write to a file outside the repo follows five steps:
  1. Write it to the scratchpad first.
  2. Show the difference.
  3. Ask Tim.
  4. Write it, keeping the prior file.
  5. Read it back.
- A write in the repo goes on a branch in a worktree, and the diff is the dry run.
- Whether agents may open those branches and pull requests without asking each time is [Q41].
  Until Tim answers, they ask. Agents never merge.

### Provenance

Provenance, in the shape set by [foundations.md](foundations.md), goes on every write that
persists as data for later agents, and on nothing else.

### Tools and data

- New Python runs with `uv run` and declares its dependencies in a PEP 723 block, and new config is
  TOML.
- Code is shared by loading a module by path, the way `ezkeys.py` loads `scaler3.py`. The plans add
  no package and no `pyproject.toml`.
- Existing tools are extended before new ones are added. That means `scripts/inventory.py`,
  `scripts/vocab.py`, `agents/theory/theory.py`, the trial setup TOMLs, concepts.toml, and the
  device and inventory skills.
- Claim marks are ✅ 🔶 🧪 ❓, and unknowns stay `?`.
- The ontology stays out of entry-point READMEs.
- Nothing grows past its pilot until Tim has read the pilot's run reviews and said so.

## 4. Plans and order

| Phase | Plan | What it delivers | Runs in parallel with |
|---|---|---|---|
| 0 | [foundations.md](foundations.md) | The lineage spec and script, the run-review include, and draft schemas for integrations and catalogs | Nothing. It is small and comes first |
| 1 | [grounded-capture.md](grounded-capture.md) | Two thin skills, `ontology-import` and `device-capture`, run over the pilot set, with a curation baseline | Its two skills run side by side |
| 2 | [mappings-and-coverage.md](mappings-and-coverage.md) | SSSOM mapping sets for the pilot devices, and a thin coverage check | Phase 1's later devices |
| 3 | [configuration.md](configuration.md) | The configuration half of the pilot devices' setup TOMLs, SD3's mappings out of the code folder, and outcomes | Phase 2 |
| 4 | [song-datasets.md](song-datasets.md) | `dataset-check` on the song pilot, then the lead sheet and the writers | Phase 3 |

The smallest slice that delivers something usable is phase 0 plus the Crystallizer and Neve 1073
runs of `device-capture`. It gives two plug-in catalogs, one rebuilt and one new, with integration
records and a measured curation rate. That is enough to judge the skill before it meets Logic.

The six workstreams from the original brief map onto the phases this way:

| Workstream | Where it went |
|---|---|
| 1. Song datasets | Phase 4 |
| 2. Lineage and provenance | Phase 0 |
| 3. Integration data | Phase 1 (`device-capture`) |
| 4. Configuration | Phase 3 |
| 5. Vocabulary | Phase 1 (`ontology-import`, catalogs) and phase 2 |
| 6. Device facts out of song-model | Phase 1, during each pilot device's run |

## 5. Open questions by phase

Each plan lists its blocking questions with the default from the source doc and what changes if
Tim picks differently. This table only says where each one is.

| Phase | Questions |
|---|---|
| 0 | [Q39], [V2], [Q41], [A1], [A4] |
| 1 | [A2], [V4] beyond the pilot |
| 2 | [V1], [V3], [V5], [V7], [V8], [V9], the `implements` predicate |
| 3 | [A3], whether device mappings move (device architecture §7, unnumbered) |
| 4 | [Q18], [Q19], [Q21]–[Q25], [Q27]–[Q30], [Q32], [Q33], [Q36], [Q38], [Q40], [Q45], [Q46], [Q48] |

## 6. Corrections found while checking

The plans were checked against the files on 2026-12-10. Most "exists today" claims hold. These
didn't, and each plan fixes the ones in its scope.

### Song model

- There are 67 song folders, not 69. Six have no song doc.
- `scaler3.load_spec` doesn't read `start_bar` or `scale`; `cmd_write` does.
- No writer writes `chordDuration` today. The doc describes it as if one did.
- `ezkeys.py` ignores `start_bar`, so the song isn't placed at the Session's bar.
- `sd3.py` doesn't read GP files. Only `gp_read.py` and `theory.py` do.
- Car's `tempo` and `time_signature` are empty, and Mama's song doc has no Voicings table.
- [music/README.md](../../music/README.md) says PDFs live in `_pdfs/`, but 11 are tracked in song
  folders.

### Device architecture

- The inventory already records eight virtual audio connections. What's missing is virtual MIDI.
- The skill-authoring guide already covers starting conditions and the `compatibility` field, but
  the doc lists both as missing.
- Other files have gone stale:
  - `uad-console.toml` still marks `engine-set` ❓ and lists `ua-midi-control` as a control path.
  - `uad-console.md:20` and `:273` are out of date.
  - `software.toml` still describes the UA Midi Control path.
  - control.md still says no write has been tried.
- The `stream-deck-app` version reads 6.8.1 in `software.toml` and 7.6.1 in `controllers.toml`.

### Studio vocabulary

- 84 inventory units carry `kinds`, not 86.
- concepts.toml also has `defined_in`, `note` and `gray`, which the doc's field list leaves out.
- Q47 is cited in concepts.toml but defined nowhere.
- `implements` isn't used as a relation anywhere.
- gear-vocabulary.md says "Nothing uses it yet", but `inventory.py` parses it.
- The doc's VST3 figure of 208 of 394 bundles with subcategories didn't reproduce. Only 7 of 170
  bundles have `moduleinfo.json`. The doc's figure needs re-checking.
