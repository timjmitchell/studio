# Foundations

> This is phase 0 of the [docs-to-infrastructure plans](docs-to-infrastructure.md) (approved
> 2026-12-10). It is small and comes before everything else, because every later phase persists
> data and every skill ends with a run review.

## 1. Lineage

The lineage log becomes one shared spec at `data/lineage/README.md`.
[Song-model §4.8](../ontology/song-model.md#48-lineage-log) and
[studio-vocabulary §5.5](../research/studio-vocabulary.md#55-provenance-for-what-persists)
describe the same format, and both shrink to their rationale and a link.

### 1.1 Event shape

An event has four required fields and three optional ones, as both docs already agree:

```toml
[[event]]
at = 2026-12-11T10:00:00          # required
by = "agent:device-capture"       # required: "Tim" or "agent:<skill-or-script>"
kind = "write"                    # optional: decide | propose | observe | write | skip
about = ["data/catalogs/uad-neve-1073.toml"]   # required
used = ["data/manuals/plugins/UAD-Plug-Ins-Manual.md#L17787"]  # optional
generated = []                    # optional
note = "Drafted 41 entries from the manual headings; Tim kept 30, edited 8, dropped 3"  # required
```

The rules carry over from song-model §4.8:

- The log only grows, and a later event about the same thing wins.
- Agents log their own `observe`, `propose`, `write` and `skip` events.
- Only Tim's word makes a `decide` event.

Provenance goes only on writes that persist as data for later agents (Tim, 2026-12-10).

### 1.2 Where logs live

Under the default for [V2], each dataset keeps its own log.

- `data/lineage/catalogs.toml`, `integrations.toml` and `ontologies.toml` hold the events for the
  phase 1 data.
- Song datasets keep their events in their own `dataset.toml` (phase 4).

The future query command reads every log, so moving to a single log later changes paths, not
callers.

### 1.3 Git trailers

A commit that persists data carries the trailers `Dataset: <id>` and `Kind: <kind>`, so an
in-repo write needs no event. Events hold what git can't show: decisions, observations, skips, and
writes to files outside the repo. Whether agents may make those commits and pull requests without
asking each time is [Q41].

### 1.4 Evidence fields already on records

Several records already carry their own evidence fields, and they stay where they are:

- the setup TOMLs' `proof`, `seen` and `on_version`;
- the catalog's `built` and `built_by`;
- SSSOM's author, reviewer and justification.

A check needs this evidence on each fact, and SSSOM defines its own fields. The spec maps each
field to PROV-O. A change to one comes with an event or a trailered commit. This is a design
choice made in the plan, not an open question in the docs, so Tim confirms it before the spec is
written.

### 1.5 Script

`scripts/lineage.py` is both a command and a module that other scripts load by path, as
`theory.py` loads `gp_read.py`. It uses the standard library only.

| Command | Job |
|---|---|
| `uv run scripts/lineage.py append LOG --by --kind --about --note [--used --generated]` | Appends one event as text, keeping the file's comments, because `tomllib` can't write. It refuses a `decide` event whose `by` isn't `Tim` |
| `uv run scripts/lineage.py check [LOG…]` | Checks the required fields, that `at` never goes backwards, that `kind` comes from the list, and that only Tim decides |

The `query` command waits until there are enough events to need it.

To check the script, back-fill Car's decision of 2026-12-06 retiring `Car capo 1.s3p` into a
scratch log, then run `check` on it.

## 2. Run review

The run review is the first include, at `.claude/skills/_includes/run-review.md`.
[skill-authoring.md](../skill-authoring.md) defines the folder, but it doesn't exist yet. Every
build-and-maintain skill ends with these steps:

1. Count the run:
   - what the script drafted;
   - what Tim accepted unchanged, edited, dropped or added by hand;
   - the questions raised.

   These counts are the curation baseline.
2. Judge what to improve in each of three places:
   - **the skill:** a step that confused the session, or a decision with no default;
   - **the code:** work a script could have done instead of the session, or got wrong;
   - **the data:** a schema field that was missing, or one that was never used.
3. Propose the improvements to Tim. Apply only the ones he approves, each as its own commit.
4. Append one entry to `docs/skill-runs/<skill>.md` with the date, the target, the counts and the
   decisions.

skill-authoring.md keeps a skill's history out of the skill itself, so `docs/skill-runs/` is
where that history goes.

## 3. Draft schemas

These schemas are drafts. The first run of `device-capture` refines them, and the run review
records each change.

### 3.1 Integrations

Each device gets an integration record at `data/integrations/<device>.toml`. That follows the
example the device architecture gives for [A1]. The record holds facts that are true for any
studio running that device at that version.

```toml
device = "uad-neve-1073"
[[surface]]      # id, level = 1..4 (open standard, de facto, OS, device), standard, what,
                 # proof, seen, on_version
[[capability]]   # id, surface, direction = "read" | "write" | "monitor", what, tool, rules,
                 # confirm, proof, seen, on_version, check
[[constraint]]   # id, applies_to = [capability ids], what, proof, seen, on_version
[[location]]     # generic paths and formats, as in the trial TOMLs
[[bundle]]       # plug-ins only: format, path, au_type, au_subtype, manufacturer,
                 # vst3_subcategories, version
```

The record changes the trial setup TOMLs in three ways:

- `[[read]]` and `[[control]]` become one `[[capability]]` table with a `direction`. `monitor`
  covers subscriptions such as the engine's `subscribe`.
- `[[constraint]]` is new. For example, "the Stream Deck MIDI plugin 4.4 hangs on Mackie
  feedback" is a constraint.
- The terms for direction and level stay a fixed list in the schema until Tim answers [A2].

### 3.2 Catalogs

Catalogs keep the shape of
[soundtoys-crystallizer.toml](../../data/catalogs/soundtoys-crystallizer.toml). That shape is
`[studio]`, `[[original]]`, `[[claim]]`, and `[[entry]]` with term, kind, section, page, meaning
and values.

The plan gives device entities one home:

- the `[[term]]` rows in [vocab/](../ontology/vocab/) join the catalogs;
- their `maps_to` mappings move to SSSOM in phase 2.

This needs Tim's agreement, because the device skill currently calls vocab/ "the catalog".

## 4. Blocking questions

| Question | Default | If Tim picks differently |
|---|---|---|
| **[Q39]** Is "lineage log" the right name, with four required fields and `kind` optional? | Yes | The spec, the folder name and `check` change |
| **[V2]** Is there one log, or one per dataset? | The doc has none. The plan uses one per dataset | One `data/lineage/log.toml`, and song descriptors hold no events |
| **[Q41]** May agents branch, commit and open pull requests without asking each time? | Yes, recorded in CLAUDE.md | Each commit is asked for. The trailers still apply |
| **[A1]** Do integrations get their own folder? | The doc's example, `data/integrations/` | With a layer tag, both halves stay in the setup TOML, with `layer = "integration"` on each table |
| **[A4]** Does capability development get skills of its own? | The doc has none. Tim's direction of 2026-12-10 points to new thin skills | As modes, the same steps go into the device and inventory skills |

## 5. Dependencies

Phase 0 depends on nothing. Every later phase depends on it.

## 6. Progress

Agents check items off and add notes as
[the index §7](docs-to-infrastructure.md#7-working-through-the-plans) sets out.

### 6.1 Checklist

- [ ] Tim has answered [Q39], [V2], [Q41], [A1] and [A4]
- [ ] Tim has confirmed that the evidence fields stay on their records (§1.4)
- [ ] Tim has agreed that the vocab/ terms join the catalogs (§3.2)
- [ ] If [Q41] is yes, the standing agreement is recorded in CLAUDE.md
- [ ] `data/lineage/README.md` holds the lineage spec, including the PROV-O mapping of the evidence fields
- [ ] Song-model §4.8 and studio-vocabulary §5.5 are cut to their rationale and a link
- [ ] `scripts/lineage.py append` works
- [ ] `scripts/lineage.py check` works
- [ ] Check passed: Car's 2026-12-06 decision back-filled into a scratch log passes `check`
- [ ] `.claude/skills/_includes/run-review.md` is written
- [ ] The integration schema draft is written down, in `data/integrations/README.md`
- [ ] The catalog schema draft is written down, beside the Crystallizer catalog

### 6.2 Changes to the plan

None yet.
