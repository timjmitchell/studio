# Docs to infrastructure

> This is the index of the plans. Tim approved the first version on 2026-12-10, and the plans were
> rewritten the same day after he worked through phase 0's questions. Implementation is a separate
> step that Tim starts. The plans themselves change nothing.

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
  update data. They start as thin skills with a lot of human-in-the-loop (HITL) checking. The
  existing skills haven't been used in earnest yet, so the capture skills start fresh.
- The most grounded data comes first: the devices and the published ontologies. Capturing it is
  mostly mechanical.
- The data is TOML, organized so that it can compile into a graph later. Every thing has a stable
  id, references are ids, and relationships are explicit edges. There is no graph database yet.

Two kinds of record come out of the work, and they have different jobs.

| Record | Job | Written when | Lives |
|---|---|---|---|
| Agent observability record | Helps improve a skill from what one run taught us | Every run of an agentic process | `data/runs/<process>/`, one small file per run |
| PROV-O record | Says where data came from, for anyone who uses it | An ontology dataset is created or edited, or a file outside the repo is written | Inside the ontology dataset, or beside the external write |

An observability record lists every recommendation the agent made, whether it was acted on or not.
A decision exists only when Tim acts on a recommendation and the change is made, so a decision
always comes with a commit. Counting recommendations by outcome gives the curation baseline: how
much of an agent's output Tim has to correct, for each kind of data.

Evidence for data in the repo is the data itself, plus the checks and tests that pass in its pull
request. Records carry no evidence fields of their own. For example, a setup TOML's `proof`,
`seen` and `on_version` fields and a catalog's `built` and `built_by` are dropped as each record is
migrated. A skill that works on a dataset needs its own kind of test, which may need Tim in the
loop. Those tests are designed when the first skill reaches them.

## 2. Pilot set

These seven devices make up the device pilot.

| Device | Why it's in the pilot | What exists today |
|---|---|---|
| Logic Pro | The DAW is the central host and hub | Inventory unit `logic-pro`; three Apple user guides; a setup doc with an AppleScript section; 9 reviewed vocab terms; the [DAW survey](../research/daw-survey/README.md). No setup TOML |
| Superior Drummer 3 | It stands for virtual instruments | Inventory unit; manual; trial setup TOML; `sd3.py`, `roles.toml`, `midi-maps/`; 5 vocab terms |
| Guitar Pro 8 | It stands for songs and notation | Inventory unit; user guide; setup doc; 58 unreviewed draft vocab terms and a log; `gp_read.py`. No setup TOML |
| UAD Console | It is the mixer app with a live engine | Inventory unit; mirrored manual; a trial setup TOML that has gone stale; `engine-schema.json`; snapshots; 12 reviewed and 63 draft vocab terms |
| UAD Neve 1073 | It is an audio effect with Unison, a plug-in that also sets the Apollo's preamp hardware | No inventory unit. Four bundles are installed: `UAD Neve 1073`, `UAD Neve 1073 Legacy`, `UAD Neve 1073SE Legacy` and `uaudio_neve_1073`, probably the native UADx version 🔶. The UAD plug-ins manual covers it from line 17787 |
| Soundtoys Crystallizer | It stands for the Soundtoys effects | Inventory unit; manual; the only hand-built catalog, with 26 entries. Rebuilding it gives the first curation measure |
| Boss ES-8 with the ES-8 Editor | It is hardware with MIDI control, and its manual is full of implementation tables and wiring patterns that involve other gear | Inventory units `boss-es-8` and `es-8-editor`; Owner's Manual, v2 supplement and Editor manual; a setup doc; `agents/es-8/es8.py`; a 2026-12-04 export of 83 patches |

The ES-8 tests two ideas the other pilot devices can't. The first is whether a device's
capabilities can be inferred from its nouns and their relations, without a separate list of verbs.
The second is the reference rig: a wiring pattern from the developer's manual, such as "Switching
Between Two Amps", whose nodes are kinds of gear rather than Tim's units.

The published-ontology pilot covers four sources:

- SKOS and SSSOM, with the semapv justification values;
- the MusicBrainz Instrument list (its Work and Recording identity was left out in session SC);
- the AU and VST3 categories of the pilot plug-ins, read from their bundles;
- archive copies of the Music Ontology and Studio Ontology files, which may not be found.

Tim's direction to make the published ontologies available locally answers [V4] for this subset.
Whether to mirror more stays open.

The song pilot is Car, Mama, and `music/club-business/carry-on/`, a folder with only a song doc.
It comes last.

## 3. Rules every plan follows

These rules come from [CLAUDE.md](../../CLAUDE.md) and from Tim's decisions on 2026-12-10.

### Live surfaces and test writes

- Live surfaces stay read-only throughout this work. That means the UA Mixer Engine (one throttled
  connection on TCP 4710, one call at a time), Logic over AppleScript, and MIDI to gear. Opening an
  app or a plug-in is Tim's step, or one he approves.
- An agent may prove a write capability on a test file of its own, or on a copy of an existing
  file, and read the result back. For example, it can copy an SD3 preset or a Logic project to a
  test name, write to the copy and dump it.
- It never writes the original. It removes or names its test files so they can't be mistaken for
  Tim's.

### Writes

- A write in the repo goes on a branch in a worktree, and the pull request's diff is the dry run.
  Agents may create worktrees, branches, commits and pull requests without asking each time
  ([Q41], answered yes on 2026-12-10). Agents never merge.
- A write to a file outside the repo follows five steps, and gets a PROV-O record:
  1. Write it to the scratchpad first.
  2. Show the difference.
  3. Ask Tim.
  4. Write it, keeping the prior file.
  5. Read it back.

### Checks

- Fitness checks, schema validation and `ruff` run in development and in each pull request. One
  command, `uv run scripts/check.py`, runs them all, and a GitHub Actions workflow runs it on every
  pull request.
- Checks that need the studio running can't run in a pull request. They are scripts in the repo
  that Tim or an agent runs on demand, and their results go in the pull request description.

### Tools and data

- New Python runs with `uv run` and declares its dependencies in a PEP 723 block, and new config is
  TOML.
- Code is shared by loading a module by path, the way `ezkeys.py` loads `scaler3.py`. The plans add
  no package and no `pyproject.toml`.
- Existing tools are extended before new ones are added. That means `scripts/inventory.py`,
  `scripts/vocab.py`, `agents/theory/theory.py`, concepts.toml, and the inventory skill.
- Data follows the conventions in [foundations §3](foundations.md#3-data-conventions): stable ids,
  references by id, and explicit edges.
- Data carries no claim marks. The marks ✅ 🔶 🧪 ❓ stay a convention for prose, and unknowns stay
  `?` in both.
- The ontology stays out of entry-point READMEs.
- Nothing grows past its pilot until Tim has read the pilot's observability records and said so.

## 4. Plans and order

| Phase | Plan | What it delivers | Runs in parallel with |
|---|---|---|---|
| 0 | [foundations.md](foundations.md) | The observability record and its run-review include, the PROV-O spec, the data conventions, the check command, and the rename of setup docs to user notes | Nothing. It comes first |
| 1 | [grounded-capture.md](grounded-capture.md) | Two thin skills, `ontology-import` and `device-capture`, run over the pilot set. Each device gets one catalog, with its reference rigs | Its two skills run side by side |
| 2 | [mappings-and-coverage.md](mappings-and-coverage.md) | SSSOM mapping sets for the pilot devices, and a thin coverage check | Phase 1's later devices |
| 3 | [configuration.md](configuration.md) | Studio rigs: Tim's wiring, device settings and mappings as one graph-shaped dataset | Phase 2 |
| 4 | [song-datasets.md](song-datasets.md) | `dataset-check` on the song pilot, then the lead sheet and the writers | Phase 3 |

The smallest slice that delivers something usable is phase 0 plus the Crystallizer and Neve 1073
runs of `device-capture`. It gives two plug-in catalogs, one rebuilt and one new, and the first
observability records. That is enough to judge the skill before it meets the ES-8 and Logic.

The six workstreams from the original brief map onto the phases this way:

| Workstream | Where it went |
|---|---|
| 1. Song datasets | Phase 4 |
| 2. Lineage and provenance | Phase 0, as observability records and PROV-O records |
| 3. Integration data | Phase 1. Integration points are catalog entries, and reference rigs come from the manuals |
| 4. Configuration | Phase 3, as studio rigs |
| 5. Vocabulary | Phase 1 (`ontology-import`, catalogs) and phase 2 |
| 6. Device facts out of song-model | Phase 1, during each pilot device's run, into its user notes |

## 5. Open questions by phase

Each plan lists its blocking questions with a default and what changes if Tim picks differently.
This table only says where each one is.

| Phase | Questions |
|---|---|
| 0 | None left |
| 1 | The starting list of relations, which absorbs [A2]; what counts as core for each kind of device; [V4] beyond the pilot |
| 2 | [V1], [V3], [V5], [V7], [V8], [V9], the `implements` predicate |
| 3 | [A3], whether device mappings move (device architecture §7, unnumbered) |
| 4 | [Q18], [Q19], [Q21]–[Q25], [Q27]–[Q30], [Q32], [Q33], [Q36], [Q38], [Q40], [Q45], [Q46], [Q48] |

Tim answered these on 2026-12-10:

- **[Q39]** The lineage log is retired. Its job splits between agent observability records and
  PROV-O records.
- **[Q41]** Yes. Agents may create worktrees, branches, commits and pull requests without asking
  each time, and never merge. CLAUDE.md records it.
- **[A1]** There is no integrations folder. A device's integration points are entries in its
  catalog, and its capabilities are inferred from those entries and their relations. If the ES-8
  run shows that inference fails, verbs come back as entries of their own.
- **[V2]** PROV-O records for writes outside the repo live in one file per target app, in
  `data/provenance/`. Ontology datasets carry their own.
- **[A4]** Capture gets new thin skills. The existing `device` skill is rewritten once the pilot
  devices have user notes, catalogs and rigs, and the `inventory` skill stays.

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

## 7. Working through the plans

The plans run over many sessions, not one. Each session does one row of the table below, in its
own worktree and branch, and ends with a pull request for Tim. A session that runs a skill also
writes an observability record for each run.

| Session | Work | Plan |
|---|---|---|
| S1 | Rewriting the plans after the phase 0 walk-through (done on branch `s1-plan-rewrite`) | This index |
| S2 | Phase 0: the observability record, the PROV-O spec, the data conventions and the check command (done on branch `s2-foundations`) | [foundations.md](foundations.md) §1 to §4 |
| S3 | Phase 0: setup docs renamed to user notes | foundations.md §5 |
| S4 | `device-capture` on Crystallizer | [grounded-capture.md](grounded-capture.md) §2 |
| S5 | `device-capture` on the Neve 1073 | grounded-capture.md §2 |
| S6 | `device-capture` on the ES-8 and the ES-8 Editor | grounded-capture.md §2 |
| S7 | `device-capture` on Superior Drummer 3 | grounded-capture.md §2 |
| S8 | `device-capture` on UAD Console | grounded-capture.md §2 |
| S9 | `device-capture` on Guitar Pro 8 | grounded-capture.md §2 |
| S10 | `device-capture` on Logic Pro, from the manuals and the DAW survey | grounded-capture.md §2 |
| S11 | `device-capture` on Logic Pro, from logic-pro-mcp and retests | grounded-capture.md §2 |
| SA | `ontology-import` on SKOS | grounded-capture.md §1 |
| SB | `ontology-import` on SSSOM and semapv | grounded-capture.md §1 |
| SC | `ontology-import` on MusicBrainz | grounded-capture.md §1 |
| SD | `ontology-import` on the Queen Mary archives | grounded-capture.md §1 |
| S12 | SSSOM mapping sets | [mappings-and-coverage.md](mappings-and-coverage.md) §1 |
| S13 | The coverage check | mappings-and-coverage.md §2 |
| S14 | Studio rigs, after Tim answers [A3] | [configuration.md](configuration.md) |
| S15 | `dataset-check` | [song-datasets.md](song-datasets.md) §2 |
| S16 | The lead sheet and loader, after [Q18], [Q19], [Q23] and [Q24] | song-datasets.md §3 |
| S17 | The writers | song-datasets.md §4 |

Sessions SA to SD can run alongside S4 to S11. SA and SB come before S4, because catalogs are
shaped as SKOS. The vocabulary corrections in mappings-and-coverage §3 can go in during any
session.

### 7.1 Starting a session

1. Read this index, then the plan for the session.
2. Read the plan's Progress section: what's checked off, the notes under each item, and the
   changes to the plan.
3. Read the earlier observability records in `data/runs/` for the skill the session uses.
4. Create a new worktree and branch. Name the branch after the session, for example
   `s4-capture-crystallizer`.
5. Tell Tim which checklist items the session will work on.

### 7.2 Checking items off

Each plan ends with a Progress section that holds a checklist. Check off an item only when its
work is done and its check has passed on real data. Under the item, add one indented note that
tells the next agent what it needs. The note uses this pattern:

```markdown
- [x] Crystallizer catalog rebuilt and compared with the hand-built one
  - 2026-12-12 · S4 · branch `s4-capture-crystallizer` · commit `abc1234`. The skill
    recommended 24 entries and found 22 of the 26 hand-built ones. It missed *Splice* and
    *Reverse*, which the manual names only in a table. Tim acted on 20 and declined 4. The record
    is `data/runs/device-capture/2026-12-12-soundtoys-crystallizer.toml`.
```

The note gives the date, the session, the branch and the commit. It then says what was done,
where the result is, what was surprising, and anything left open. An item that is partly done
stays unchecked, and its note says what remains. An item that turns out not to be needed is
struck through, with a note saying why and who decided.

### 7.3 Changing the plan

A plan is a starting point, and a session will find things the plan didn't foresee. When the work
calls for a change, follow these steps:

1. Stop and tell Tim what you found, and propose the change.
2. If Tim agrees, edit the plan's body so it says what is now true.
3. Add an entry under "Changes to the plan" at the end of the plan's Progress section.
4. Add, remove or reword checklist items to match.

A change entry follows this pattern:

```markdown
- 2026-12-12 · S5 · `[[bundle]]` gains a `variant` field, because the Neve 1073's four bundles
  differ by DSP or native and legacy or current. Tim agreed on 2026-12-12. Changed foundations §3.
```

A change that touches another plan is logged in both plans. A change to the approach, the pilot
set or the rules in §1 to §3 of this index is also logged in §8 below.

### 7.4 Ending a session

1. Write an observability record for each skill the session ran, following the run-review
   include.
2. Update the checklist and its notes.
3. Run `uv run scripts/check.py`, commit, push, and open a pull request for Tim.
4. Tell Tim which items are done, what changed in the plan, and which session comes next.

## 8. Changes to the approach

Changes to §1 to §3 of this index are logged here, one dated entry each, in the pattern of §7.3.

- 2026-12-10 · S1 · The plans were rewritten rather than patched, because no implementation had
  started. Tim's answers in the phase 0 walk-through replaced the lineage log with observability
  and PROV-O records, removed evidence fields from records, folded integration records into the
  catalogs, added reference rigs and studio rigs, renamed setup docs to user notes, and added the
  ES-8 and the ES-8 Editor to the pilot.
- 2026-12-11 · SC · The published-ontology pilot dropped MusicBrainz's Work and Recording
  identity, because MusicBrainz publishes no vocabulary file for them. Tim decided on
  2026-12-11. Changed §2, and logged in grounded-capture §7.5.
