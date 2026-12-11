# Foundations

> This is phase 0 of the [docs-to-infrastructure plans](docs-to-infrastructure.md). It was
> rewritten on 2026-12-10 after Tim answered its questions. It comes before everything else,
> because every later phase writes data, and every skill ends with an observability record.

## 1. Agent observability records

An agent observability record says how one run of a skill went against what the skill says
should happen, what it cost in tokens, and what to change because of it. Its job is to improve the
skill, the code and the data from what the run taught us. It works like telemetry: small, one file
per run, written by the run itself. A run is one execution of a process, as in OpenLineage, and a
PROV-O Activity.

A skill's prose says what it is for, and its numbered steps declare the path the session should
take. A **finding** is a gap between that and what happened, noticed by the agent during the run
or spotted by the operator. Tim set this framing on 2026-12-11. For example, the agent reads an
error in a dataset and makes the wrong choice, or it spends time and tokens searching for context
that isn't clearly indexed.

### 1.1 Shape

The spec lives at `data/runs/README.md`, and records live at
`data/runs/<process>/<date>-<target>.toml`.

```toml
run = { at = 2026-12-12T10:00:00, process = "device-capture", version = "abc1234", model = "claude-opus-5-5", operator = "Tim", target = "soundtoys-crystallizer", result = "partly", session = "…", turns = [1, 48], tokens = { input = 96, cache_write = 182340, cache_read = 3120554, output = 31877, requests = 48 } }

finding = [
  { id = "f1", step = "3", expected = "Read AU and VST3 identity from the bundles", happened = "Searched three manuals for the AU subtype first", gap = "off-path", noticed_by = "agent", turns = [12, 17], tokens = { … } },
]

rec = [
  { what = "Make step 3 say to read the bundle before any manual", area = "skill", outcome = "acted", commit = "def5678", from = ["f1"] },
]
```

The fields mean this:

- `process` is the skill, script or other agentic process. `version` is the git commit of that
  process when the run started.
- `model` is the model id the run used, and `operator` is the person who reviewed it.
- `result` is how the run went against the skill's purpose: `met`, `partly` or `not-met`.
- `session` is the Claude Code session, and `turns` the run's first and last request in it.
- `finding` holds one line per gap. `step` is the skill step, or `purpose`. `gap` is `off-path`
  (the agent left the path), `path-failed` (it followed the path and the path didn't work) or
  `no-path` (the skill doesn't cover the case). `noticed_by` is `agent` or `operator`.
- `rec` holds one line per recommendation the agent made, whether or not it was acted on. `from`
  names the findings it answers.
- `area` is where the recommendation goes: the `skill` (with its includes, hooks and settings),
  the `code` (scripts) or the `data` (datasets, databases).
- `outcome` is `acted`, `declined` or `open`. `why` is optional.
- `commit` appears only when the outcome is `acted`, and names the commit that made the change.

Tokens are measured, not estimated. `scripts/runs.py` reads them from the session's transcript:
input, cache writes, cache reads, output and requests, for the run and for each finding's turns.
They stay separate, because every request re-reads the whole context. Cache reads grow with
context size × requests, and cache writes show what new material a run pulled in.

The counts that make up the curation baseline are derived from the `rec` lines, and the counts of
findings by gap from the `finding` lines. They aren't stored.

Records are written for runs of skills. Pull requests are merged with a merge commit, never
squashed, so the commits that records name stay in the history.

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

1. Recall the run from `runs.py turns`, not from memory.
2. Judge how the run went against the skill's goal and instructions, and set `result`.
3. List the findings: each gap between what the skill says should happen and what happened.
4. List every recommendation the run made, with its outcome so far and the findings it answers.
5. Judge where each recommendation would go: the skill, the code or the data.
6. Propose the recommendations to Tim. Apply only the ones he approves, each as its own commit, and
   set their outcome to `acted` with the commit.
7. Write the record to `data/runs/<process>/`, fill in its tokens with `runs.py tokens`, and check
   it.

skill-authoring.md keeps a skill's history out of the skill itself, so `data/runs/` is where that
history goes.

### 1.4 Script

`scripts/runs.py` uses the standard library only.

| Command | Job |
|---|---|
| `uv run scripts/runs.py session` | Prints this repo's most recent session id |
| `uv run scripts/runs.py turns [SESSION]` | Lists the session's requests, numbered, with tool calls, tokens and the operator's messages, so findings can be placed |
| `uv run scripts/runs.py tokens FILE` | Fills in the run's and each finding's tokens from the transcript |
| `uv run scripts/runs.py check [FILE…]` | Checks the fields and their lists, that every `acted` line names a commit that exists, that `from` names findings, and that tokens match the transcript where it's on the machine |
| `uv run scripts/runs.py summary PROCESS` | Gives a process's results, findings by gap, recommendations by outcome and area (the curation baseline) and tokens per run |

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

These records live in one file per target app, such as `data/provenance/scaler-3.toml`, because
these writes cluster by app. Tim chose this on 2026-12-10, which answers what was left of [V2].

Each write is one entry. Its `entity` field is the path of the file written. When the write
replaced a file, `wasRevisionOf` names the prior copy that the write rules keep.

### 2.3 Spec

The spec lives at `data/provenance/README.md`. It lists the PROV-O terms the studio uses, with
their meaning and an example of each:

- `wasDerivedFrom`, `hadPrimarySource` and `used`, for sources;
- `wasGeneratedBy` and `generatedAtTime`, for the activity and its time;
- `wasAttributedTo` and `actedOnBehalfOf`, for the agent and the person it worked for;
- `wasRevisionOf`, for the prior copy a write outside the repo replaced.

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

- `ruff check` over the repo's Python, with a pinned ruff version and the rule set in
  `ruff.toml` (syntax errors and pyflakes to start);
- `uv run scripts/inventory.py check`;
- `uv run scripts/vocab.py check`;
- `uv run scripts/runs.py check`;
- `uv run scripts/check_theory.py`;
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

Phase 0 has no blocking questions left. Tim answered [Q39], [Q41], [A1], [A4] and [V2] on
2026-12-10.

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
- [x] Tim has answered what is left of [V2]
  - 2026-12-10 · S1 · branch `s1-plan-rewrite`. One file per target app, in `data/provenance/`.
    §2.2 says so.
- [x] `data/runs/README.md` holds the observability record spec
  - 2026-12-11 · S2 · branch `s2-foundations` · commits `d7b8d6b`, `8581ea3` and the one that
    closes this item. After Tim's reframe, a record measures a run of a skill against what the
    skill says should happen. It holds a `result`, findings (step, expected, happened, gap,
    noticed_by) and recommendations that name their findings. Tokens are read from the session
    transcript for the run and each finding. The spec also sets the path rules (a `-2` suffix for
    a second run on the same day), the `run:<process>/<file>` id that `wasGeneratedBy` uses, and
    merge commits rather than squashes. Records are for runs of skills only; plan sessions don't
    write them (see 8.2).
- [x] `scripts/runs.py check` and `summary` work
  - 2026-12-11 · S2 · commit `8581ea3`. It has `check`, `session`, `turns`, `tokens` and
    `summary`. `check` confirms the fields, the folder and file name, that `version` and each
    `acted` commit exist, that `from` names findings, and that tokens match the transcript where
    it's on the machine; in CI it says it skipped that. It was tested on good and bad records in
    the scratchpad, and on a trial record of this session, which caught a changed token figure.
    `turns` shows messages sent mid-turn too, which the transcript stores as `queue-operation`
    lines.
- [x] `.claude/skills/_includes/run-review.md` is written
  - 2026-12-11 · S2 · branch `s2-foundations`. It has eight steps, with Tim's wording for judging
    the run and for where a recommendation goes. No skill links it yet; S4's `device-capture` is
    the first. These recommendations from S2 are still open:
    - Start a fresh session for each plan session rather than resuming one after more than an
      hour. S2 resumed after 12 hours, and one request wrote 125,373 tokens of context again.
    - Have `runs.py tokens` set `run.at` from the transcript. S2 guessed its start time and was
      30 minutes out.
    - Widen ruff's rules one family at a time, starting with bugbear (B).
    - Add a provenance check to `check.py` once the first provenance data exists.
- [x] `data/provenance/README.md` holds the PROV-O spec
  - 2026-12-10 · S2 · branch `s2-foundations` · commit `d7b8d6b`. It gives the seven terms from §2.3 and the id forms for
    runs, agents, people and sources. Writes outside the repo are `[[write]]` entries in
    `data/provenance/<app unit id>.toml`. It adds `entity` and `wasRevisionOf`, which Tim agreed
    to; see 8.2. No dataset carries provenance yet, so nothing checks it.
- [x] `data/README.md` holds the data conventions, with the starting list of relations
  - 2026-12-10 · S2 · branch `s2-foundations` · commit `d7b8d6b`. It starts with 12 relations, taken from the inventory's
    fields (`place`, `in`, `part_of`, `runs_on`, `controls`, `emulates`), the connections file
    (`connects_to`), the Crystallizer catalog (`recreates`), the §3.1 example (`selects`) and
    SKOS. Only the SKOS ones have a settled predicate. The rest are `?` or a 🔶 guess from RO and
    BFO. A single-valued field such as `part_of` is a shorthand for an edge, so the inventory
    doesn't change.
- [x] The catalog schema is written down, beside the Crystallizer catalog
  - 2026-12-10 · S2 · branch `s2-foundations` · commit `d7b8d6b`. It's `data/catalogs/README.md`. It keeps `kind` (thing,
    feature, control) from the old catalog, and adds `line` beside `section`. The field names
    for integration entries are left for the ES-8 run in S6. device-catalogs.md now points to it.
    The Crystallizer catalog is unchanged until S4 rebuilds it.
- [x] `uv run scripts/check.py` runs every check, and the GitHub Actions workflow runs it on a pull request
  - 2026-12-10 · S2 · branch `s2-foundations` · commit `d7b8d6b`. It runs ruff, the inventory, vocab, runs and theory
    checks. `ruff.toml` selects only E9 and F, and check.py pins ruff 0.17.7, because that
    version's defaults flag 51 style issues across the agents. Two dead assignments in
    `theory.py` were removed. The workflow checks out full history, so `runs.py` can find the
    commits records name. None of the checks reads a path that exists only on the studio Mac.
- [x] Check passed: S2's own pull request passes the workflow
  - 2026-12-10 · S2 · branch `s2-foundations` · PR #20. Run 48718040063 passed all five checks
    on GitHub's Ubuntu runner.
- [x] Song-model §4.8 and studio-vocabulary §5.5 are cut to their rationale and a link to the two specs
  - 2026-12-10 · S2 · branch `s2-foundations` · commit `d7b8d6b`. Both keep the reasons and link
    `data/runs/` and `data/provenance/`. Studio-vocabulary's three other lineage-log references
    were updated, and [V2] now records Tim's answer. Song-model §4.7 still mentions the lineage
    log; song-datasets §3 rewrites it.
- [x] Setup docs are renamed to user notes, and nothing outside the plans and git history refers to `data/setup`
  - 2026-12-11 · S3 · branch `s3-user-notes` · the commit that closes this item. `data/setup/`
    is now `data/user-notes/` (a `git mv`, so history follows), and the inventory and the
    Crystallizer catalog's `[studio]` table use `user_notes` instead of `setup`. `inventory.py`
    reads the new field. The kb store is now `user-notes` (`--store user-notes`), and the old
    `kb/indexes/setup.json` was deleted. Outside the plans, "setup doc" now reads "user note"
    and the device skill's "setup files" reads "user notes". The two trial TOMLs keep the name
    "setup TOML" until they split in phase 1. The inventory skill never named the folder, so it
    didn't change. The fetch scripts for UAD Console and MIDI Guitar 3 and `ua_snapshot.py` now
    write the new path, and old snapshots and the two mirrored manual indexes were updated to
    match. The plans still say `data/setup` where they describe the rename.

### 8.2 Changes to the plan

- 2026-12-10 · S1 · The lineage log, its script and git trailers were replaced by observability
  records (§1) and PROV-O records (§2). Integration records were dropped in favour of catalog
  entries with edges (§3.1). The data conventions (§3), the check command (§4) and the user notes
  rename (§5) were added. Tim decided all of this on 2026-12-10.
- 2026-12-10 · S2 · Tim agreed on 2026-12-10, and §1.1, §2.2, §2.3 and §4 now say so. The provenance spec adds
  `entity` and `wasRevisionOf` for writes outside the repo (§2.2). `wasRevisionOf` names the
  prior copy the write rules keep. The check command also runs `scripts/check_theory.py` (§4).
  Ruff uses a pinned version and a chosen rule set (§4). The process name `plan-session` and the
  merge-commit rule were added to the records spec (§1.1).
- 2026-12-11 · S2 · An observability record measures a run against what the skill says should
  happen, as findings with a gap of `off-path`, `path-failed` or `no-path`, noticed by the agent or
  the operator. A run gains a `result`, and token use is measured from the session transcript, not
  estimated. Tim decided this on 2026-12-11. Changed §1, §1.1, §1.3 and §1.4.
- 2026-12-11 · S2 · Plan sessions don't write observability records, because a record measures a
  run against a skill and a plan session has none. Their progress is in the checklist notes and
  the change logs. The process name `plan-session` was dropped, and the index's §7 and §7.4 now
  ask for a record for each skill a session runs. Tim decided this on 2026-12-11. Changed §1.1.
