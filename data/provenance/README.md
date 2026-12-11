# Provenance records

A provenance record says where data came from, in the terms of the W3C
[PROV-O](https://www.w3.org/TR/prov-o/) standard. It goes on two kinds of write, and nowhere
else:

- an ontology dataset being created or edited;
- a file outside the repo being written.

Inside the repo, git and each pull request's checks carry the rest. The design and its reasons
are in [foundations §2](../../docs/plans/foundations.md#2-prov-o-records).

## Terms

Field names are the PROV-O property names without the `prov:` prefix, so compiling them to RDF
later is mechanical. The studio uses these terms and no others:

| Field | PROV-O meaning | Value | Example |
|---|---|---|---|
| `wasDerivedFrom` | The data was made by transforming another source | A URL or a repo path | `"https://example.org/instruments.rdf"` |
| `hadPrimarySource` | The data restates a first-hand source, such as a manual section | A repo path with a line anchor, or a URL | `"data/manuals/plugins/Soundtoys-Crystallizer-Manual.md#L210"` |
| `used` | The run read these inputs to make the data | A list of paths or URLs | `["music/one-man-band/car/leadsheet.toml"]` |
| `wasGeneratedBy` | The run that made the data | A run id | `"run:device-capture/2026-12-12-soundtoys-crystallizer"` |
| `generatedAtTime` | When the data was made | A TOML local date-time | `2026-12-12T10:00:00` |
| `wasAttributedTo` | The agent responsible for the data | An agent id or a person | `"agent:device-capture"`; `"Tim"` |
| `actedOnBehalfOf` | The person an agent worked for | A person | `"Tim"` |
| `wasRevisionOf` | The prior version a write replaced | A path to the kept copy | `"~/Library/Scaler Music/Scaler 3/Presets/User/Car.s3p.2026-12-15.bak"` |

These id forms fill the values:

- A run is `run:<process>/<record file name without .toml>`. It names the run's observability
  record in [data/runs/](../runs/README.md), which explains how the data was made.
- An agent is `agent:<process>`, after the skill or script that ran.
- A person is their name, such as `"Tim"`.
- A source in the repo is its repo-relative path. A manual line is `<path>#L<line>`.
- A source outside the repo is a URL, or an absolute path with `~` for the home folder.

## Ontology datasets

An ontology dataset carries its own provenance, because anyone using a vocabulary expects to see
where each concept and label came from. These are the ontology datasets:

- the imported published ontologies in `data/ontologies/`;
- the device catalogs in [data/catalogs/](../catalogs/README.md);
- [concepts.toml](../../docs/ontology/concepts.toml) and the gear vocabulary;
- the SSSOM mapping sets, which use SSSOM's own provenance fields instead.

Provenance sits at two levels. The dataset as a whole has a `[provenance]` table. Each concept or
label that came from somewhere specific has its own `prov` inline table, which holds only what
differs from the dataset's table.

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

When a later run edits the dataset, it updates `generatedAtTime` and `wasGeneratedBy` in the
`[provenance]` table. It also sets `prov` on each entry it added or changed. Git keeps the earlier
values.

## Writes outside the repo

A write outside the repo gets a record that names the file written, the inputs used, the agent,
the run and the time. For example, a Scaler preset written from a song's lead sheet gets one.

The records live in one file per target app, named after the app's unit id, such as
`data/provenance/scaler-3.toml`. Each write appends one `[[write]]` entry, and entries are never
edited.

```toml
[[write]]
entity = "~/Library/Scaler Music/Scaler 3/Presets/User/Car.s3p"
used = ["music/one-man-band/car/leadsheet.toml", "music/one-man-band/car/car.md"]
wasGeneratedBy = "run:scaler-write/2026-12-15-car"
generatedAtTime = 2026-12-15T10:00:00
wasAttributedTo = "agent:scaler-write"
actedOnBehalfOf = "Tim"
wasRevisionOf = "~/Library/Scaler Music/Scaler 3/Presets/User/Car.s3p.2026-12-15.bak"
```

`entity` is the path of the file written. `wasRevisionOf` appears only when the write replaced a
file, and names the prior copy the write kept, as the
[rules for writes](../../docs/plans/docs-to-infrastructure.md#writes) require.
