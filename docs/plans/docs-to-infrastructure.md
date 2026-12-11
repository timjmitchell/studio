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

## 7. Working through the plans

The plans run over many sessions, not one. Each session does one row of the table below, in its
own worktree and branch, and ends with a run review and a branch for Tim to review.

| Session | Work | Plan |
|---|---|---|
| S1 | Phase 0, after Tim answers its questions | [foundations.md](foundations.md) |
| S2 | `device-capture` on Crystallizer | [grounded-capture.md](grounded-capture.md) §2 |
| S3 | `device-capture` on the Neve 1073 | grounded-capture.md §2 |
| S4 | `device-capture` on Superior Drummer 3 | grounded-capture.md §2 |
| S5 | `device-capture` on UAD Console | grounded-capture.md §2 |
| S6 | `device-capture` on Guitar Pro 8 | grounded-capture.md §2 |
| S7 | `device-capture` on Logic Pro: the catalog | grounded-capture.md §2 |
| S8 | `device-capture` on Logic Pro: the integration record, from logic-pro-mcp and retests | grounded-capture.md §2 |
| SA | `ontology-import` on SKOS | grounded-capture.md §1 |
| SB | `ontology-import` on SSSOM and semapv | grounded-capture.md §1 |
| SC | `ontology-import` on MusicBrainz | grounded-capture.md §1 |
| SD | `ontology-import` on the Queen Mary archives | grounded-capture.md §1 |
| S9 | SSSOM mapping sets | [mappings-and-coverage.md](mappings-and-coverage.md) §1 |
| S10 | The coverage check | mappings-and-coverage.md §2 |
| S11 | Configuration, after Tim answers [A3] | [configuration.md](configuration.md) |
| S12 | `dataset-check` | [song-datasets.md](song-datasets.md) §2 |
| S13 | The lead sheet and loader, after [Q18], [Q19], [Q23] and [Q24] | song-datasets.md §3 |
| S14 | The writers | song-datasets.md §4 |

Sessions SA to SD can run alongside S2 to S8. The vocabulary corrections in mappings-and-coverage
§3 can go in during any session.

### 7.1 Starting a session

1. Read this index, then the plan for the session.
2. Read the plan's Progress section: what's checked off, the notes under each item, and the
   changes to the plan.
3. Read the earlier run reviews in `docs/skill-runs/` for the skill the session uses.
4. Create a new worktree and branch. Name the branch after the session, for example
   `s2-capture-crystallizer`.
5. Tell Tim which checklist items the session will work on.

### 7.2 Checking items off

Each plan ends with a Progress section that holds a checklist. Check off an item only when its
work is done and its check has passed on real data. Under the item, add one indented note that
tells the next agent what it needs. The note uses this pattern:

```markdown
- [x] Crystallizer catalog rebuilt and compared with the hand-built one
  - 2026-12-12 · S2 · branch `s2-capture-crystallizer` · commit `abc1234`. The generator found 24
    of the 26 hand-built entries. It missed *Splice* and *Reverse*, which the manual names only in
    a table. Tim kept 30 of the 41 drafted entries. The run review is in
    `docs/skill-runs/device-capture.md`.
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
- 2026-12-12 · S2 · `[[bundle]]` gains a `variant` field, because the Neve 1073's four bundles
  differ by DSP or native and legacy or current. Tim agreed on 2026-12-12. Changed foundations §3.1.
```

A change that touches another plan is logged in both plans. A change to the approach, the pilot
set or the rules in §1 to §3 of this index is also logged in §8 below.

### 7.4 Ending a session

1. Run the run review.
2. Update the checklist and its notes.
3. Commit with the trailers in [foundations §1.3](foundations.md#13-git-trailers), and leave the
   branch for Tim.
4. Tell Tim which items are done, what changed in the plan, and which session comes next.

## 8. Changes to the approach

Changes to §1 to §3 of this index are logged here, one dated entry each, in the pattern of §7.3.

None yet.
