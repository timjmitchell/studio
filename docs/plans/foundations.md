# Foundations

> This is phase 0 of the [docs-to-infrastructure plans](docs-to-infrastructure.md). It was
> rewritten on 2026-12-10 after Tim answered its questions. It comes before everything else,
> because every later phase writes data, and every skill ends with an observability record.

## 1. Agent observability records

An agent observability record says what one run of an agentic process recommended and what came
of each recommendation. Its job is to improve the skill, the code and the data from what the run
taught us. It works like telemetry: small, one file per run, written by the run itself.

### 1.1 Shape

The spec lives at `data/runs/README.md`, and records live at
`data/runs/<process>/<date>-<target>.toml`.

```toml
run = { at = 2026-12-12T10:00:00, process = "device-capture", version = "abc1234", model = "claude-opus-5-5", operator = "Tim", target = "soundtoys-crystallizer" }

rec = [
  { what = "Add Splice as a control", area = "data", outcome = "acted", why = "It is a mode, not a control", commit = "def5678" },
  { what = "Split the reverb section into two entries", area = "skill", outcome = "declined", why = "The manual groups them on purpose" },
  { what = "Parse tables, not just headings", area = "code", outcome = "open" },
]
```

The fields mean this:

- `process` is the skill, script or other agentic process. `version` is the git commit of that
  process when the run started.
- `model` is the model id the run used, and `operator` is the person who reviewed it.
- `rec` holds one line per recommendation the agent made, whether or not it was acted on.
- `area` is where the lesson goes: the `skill`, the `code` or the `data`.
- `outcome` is `acted`, `declined` or `open`. `why` is optional.
- `commit` appears only when the outcome is `acted`, and names the commit that made the change.

The counts that make up the curation baseline are derived from the `rec` lines. They aren't
stored.

### 1.2 Decisions

A decision exists only when Tim acts on a recommendation and the change is made. A choice that
changes nothing is a declined recommendation. For example, choosing not to define a term is a
declined recommendation to define it, with Tim's reason in `why`. A choice that settles a state
has to be written into the data. For example, a song file that isn't needed gets
`status = "not-needed"` in its descriptor.

### 1.3 Run review

The run review is the first include, at `.claude/skills/_includes/run-review.md`.
[skill-authoring.md](../skill-authoring.md) defines the folder, but it doesn't exist yet. Every
build-and-maintain skill ends with these steps:

1. List every recommendation the run made, with its outcome so far.
2. Judge what each lesson improves: the skill, the code or the data.
3. Propose the improvements to Tim. Apply only the ones he approves, each as its own commit, and
   set their outcome to `acted` with the commit.
4. Write the record to `data/runs/<process>/`.

skill-authoring.md keeps a skill's history out of the skill itself, so `data/runs/` is where that
history goes.

### 1.4 Script

`scripts/runs.py` uses the standard library only.

| Command | Job |
|---|---|
| `uv run scripts/runs.py check [FILE…]` | Checks the fields, that `outcome` and `area` come from their lists, and that every `acted` line names a commit that exists |
| `uv run scripts/runs.py summary PROCESS` | Counts recommendations by outcome and area across a process's records, which is the curation baseline |

## 2. PROV-O records

A PROV-O record says where data came from, in the terms of the W3C PROV-O standard. It goes on two
kinds of write, and nowhere else:

- an ontology dataset being created or edited;
- a file outside the repo being written.

Inside the repo, git and the pull request's checks carry the rest.

### 2.1 Ontology datasets

An ontology dataset carries its own provenance, because anyone using a vocabulary expects to see
where each concept and label came from. The ontology datasets are:

- the imported published ontologies in `data/ontologies/`;
- the device catalogs in `data/catalogs/`, which are each device's vocabulary;
- [concepts.toml](../ontology/concepts.toml) and the gear vocabulary;
- the SSSOM mapping sets, which use SSSOM's own provenance fields instead.

Provenance sits at two levels. The dataset as a whole has a `[provenance]` table, and each concept
or label that came from somewhere specific has its own `prov` inline table.

```toml
[provenance]
wasDerivedFrom = "https://example.org/instruments.rdf"
generatedAtTime = 2026-12-11T10:00:00
wasAttributedTo = "agent:ontology-import"
actedOnBehalfOf = "Tim"
wasGeneratedBy = "run:ontology-import/2026-12-11-musicbrainz"

[[concept]]
id = "soundtoys-crystallizer:pitch"
prefLabel = "PITCH"
prov = { hadPrimarySource = "data/manuals/plugins/Soundtoys-Crystallizer-Manual.md#L210", wasGeneratedBy = "run:device-capture/2026-12-12-soundtoys-crystallizer" }
```

`wasGeneratedBy` names the observability record of the run, which links a piece of data to the
explanation of how it was made.

### 2.2 Writes outside the repo

A write outside the repo gets a PROV-O record that names the file written, the inputs used, the
agent, the run and the time. For example, a Scaler preset written from a song's lead sheet is one.

Where these records live is the open part of [V2]. The default is one file per target app, such as
`data/provenance/scaler-3.toml`, because these writes cluster by app. The alternative is the
dataset the write belongs to. For example, a song's Scaler preset would be recorded in that song's
`dataset.toml`.

### 2.3 Spec

The spec lives at `data/provenance/README.md`. It lists the PROV-O terms the studio uses, with
their meaning and an example of each:

- `wasDerivedFrom`, `hadPrimarySource` and `used`, for sources;
- `wasGeneratedBy` and `generatedAtTime`, for the activity and its time;
- `wasAttributedTo` and `actedOnBehalfOf`, for the agent and the person it worked for.

Field names are the PROV-O property names without the `prov:` prefix, so compiling them to RDF
later is mechanical.

## 3. Data conventions

The data is TOML, organized so that it can compile into a graph later. The conventions live at
`data/README.md`.

- Every thing has a stable id. Units already do, such as `apollo-x8`, and ports are `unit:port`.
  Catalog entries are `device:term`, such as `boss-es-8:patch`, and rigs are `rig:<id>`.
- References are ids, never prose. A reference that isn't known yet is `"?"`.
- A relationship between two things is an explicit edge, with `from`, `to` and `relation`, as
  `connections.studio.toml` already does.
- A thing's own attributes stay with the thing. Anything between two things is an edge.
- `relation` comes from a short list in the spec. The list starts with the relations the inventory
  already uses, and the pilot runs add to it. Each relation will map to a standard predicate when
  the graph is compiled.

### 3.1 Catalogs

A catalog is one device's vocabulary: the terms that matter for working with it, in the
developer's words. It keeps the core of
[soundtoys-crystallizer.toml](../../data/catalogs/soundtoys-crystallizer.toml), reshaped as a SKOS
concept scheme.

- Each entry is a concept with an `id`, a `prefLabel` in the developer's spelling, `altLabel` for
  other spellings, a `definition` taken from the manual, and its manual section and line.
- Each entry says why it was selected, as `selected = "core"`, `"integration"` or `"shared"` (see
  [grounded-capture §2.2](grounded-capture.md#22-selection)).
- An integration entry carries the attributes an agent needs to act on it. For example, a MIDI
  message entry says whether the device transmits or recognizes it, on which channels and with
  which range.
- Edges between entries carry the device's capabilities. For example, Program Change `selects`
  Patch. A capability isn't stored as its own entry unless the ES-8 run shows it can't be
  inferred.
- A `[[constraint]]` attaches to the entry it concerns. For example, "the Stream Deck MIDI plugin
  4.4 hangs on Mackie feedback" attaches to the plugin's Mackie Control entry.
- A plug-in's `[[bundle]]` rows record the format, path, AU type and subtype, manufacturer, VST3
  subcategories and version, read from the bundle.
- A `[[reference_rig]]` records a wiring pattern the developer's manual describes. Its nodes are
  kinds of gear, and its edges follow the conventions above.
- The `[[original]]` and `[[claim]]` tables stay as they are.
- `[provenance]` and per-entry `prov` follow §2.

The `[[term]]` rows in [vocab/](../ontology/vocab/) join the catalogs. Their reviewed state
carries over, and their `maps_to` mappings move to SSSOM in phase 2.

The fields `built`, `built_by` and the `🏷` marks in the Crystallizer catalog's `[studio]` table
are dropped when it is rebuilt. Facts about Tim's copy, such as where his presets live, move to
studio rigs in phase 3.

## 4. Check command

`uv run scripts/check.py` runs every check that doesn't need the studio running:

- `ruff check` over the repo's Python;
- `uv run scripts/inventory.py check`;
- `uv run scripts/vocab.py check`;
- `uv run scripts/runs.py check`;
- the catalog checks that phase 1 adds.

A GitHub Actions workflow, `.github/workflows/check.yml`, runs the same command on every pull
request. If a check reads a path that exists only on the studio Mac, it skips that part in CI and
says so.

## 5. User notes

The setup docs in `data/setup/` become user notes, in `data/user-notes/`. A user note is Tim's
know-how for one device: his conventions and decisions, the methods he uses, and what he has
learned from using it. For example, the ES-8's patch naming code, SD3's rule to remap with a MIDI
In preset, and the ES-8 Editor's recovery steps are user notes.

The other content of today's setup docs moves out over the following phases:

- control paths, file formats and constraints go to the device's catalog in phase 1;
- presets, banks, templates and settings go to the studio rigs in phase 3;
- the two trial setup TOMLs split between the catalog and the rigs.

The rename is its own session, before any capture run, because every later session writes to the
new paths. It changes these:

- the folder, and the inventory's `setup` field, which becomes `user_notes`;
- [CLAUDE.md](../../CLAUDE.md), the `device` and `inventory` skills, and the kb index;
- the links across docs and agents.

`uv run scripts/check.py` passing, and `grep -r "data/setup"` finding nothing outside the plans and git history,
are the check.

## 6. Blocking questions

| Question | Default | If Tim picks differently |
|---|---|---|
| **[V2]** Where do PROV-O records for writes outside the repo live? | One file per target app, in `data/provenance/` | They live in the dataset the write belongs to, such as a song's `dataset.toml` |

## 7. Dependencies

Phase 0 depends on nothing. Every later phase depends on it.

## 8. Progress

Agents check items off and add notes as
[the index §7](docs-to-infrastructure.md#7-working-through-the-plans) sets out.

### 8.1 Checklist

- [x] Tim has answered [Q39], [Q41], [A1] and [A4]
  - 2026-12-10 · S1 · branch `s1-plan-rewrite`. Answers are in the index §5. The plans were
    rewritten to match, rather than patched.
- [x] CLAUDE.md records the standing agreement for [Q41]
  - 2026-12-10 · S1 · branch `s1-plan-rewrite`. Added to its Conventions section.
- [ ] Tim has answered what is left of [V2]
- [ ] `data/runs/README.md` holds the observability record spec
- [ ] `scripts/runs.py check` and `summary` work
- [ ] `.claude/skills/_includes/run-review.md` is written
- [ ] `data/provenance/README.md` holds the PROV-O spec
- [ ] `data/README.md` holds the data conventions, with the starting list of relations
- [ ] The catalog schema is written down, beside the Crystallizer catalog
- [ ] `uv run scripts/check.py` runs every check, and the GitHub Actions workflow runs it on a pull request
- [ ] Check passed: S2's own pull request passes the workflow
- [ ] Song-model §4.8 and studio-vocabulary §5.5 are cut to their rationale and a link to the two specs
- [ ] Setup docs are renamed to user notes, and nothing outside the plans and git history refers to `data/setup`

### 8.2 Changes to the plan

- 2026-12-10 · S1 · The lineage log, its script and git trailers were replaced by observability
  records (§1) and PROV-O records (§2). Integration records were dropped in favour of catalog
  entries with edges (§3.1). The data conventions (§3), the check command (§4) and the user notes
  rename (§5) were added. Tim decided all of this on 2026-12-10.
