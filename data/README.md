# Data conventions

The studio's data is TOML, organized so that it can compile into a graph later. There is no graph
database yet. These conventions make the compile mechanical when it comes: every thing has a
stable id, references are ids, and relationships are explicit edges. The design and its reasons
are in [foundations §3](../docs/plans/foundations.md#3-data-conventions).

| Folder | Holds |
|---|---|
| [inventory/](inventory/README.md) | Units, their ports, places and connections. It's the one door to each device |
| [catalogs/](catalogs/README.md) | One catalog per device: its vocabulary, in the developer's words |
| [runs/](runs/README.md) | Agent observability records, one per run |
| [provenance/](provenance/README.md) | PROV-O records for writes outside the repo, and the provenance spec |
| [user-notes/](user-notes/README.md) | Tim's notes on each device |
| [manuals/](manuals/INDEX.md) | Developer manuals, converted to Markdown |

## Ids

Every thing has a stable id. An id is a lowercase slug, with hyphens between words, and it doesn't
change once other data refers to it. Ids of things that belong to something else carry the
owner's id and a colon.

| Thing | Id form | Example |
|---|---|---|
| Unit | `<slug>` | `apollo-x8` |
| Port | `<unit>:<port>` | `apollo-x8:line-out-3` |
| Place | `<slug>` | `amp-shelves` |
| Catalog entry | `<device>:<term>`, with the term as a slug | `boss-es-8:patch` |
| Rig | `rig:<slug>` | `rig:studio` |
| Concept | `<slug>`, in [concepts.toml](../docs/ontology/concepts.toml) | `monitor-mix` |
| Run | `run:<process>/<record file name>` | `run:device-capture/2026-12-12-soundtoys-crystallizer` |
| Agent | `agent:<process>` | `agent:device-capture` |

## References

- A reference to another thing is its id, never prose. For example, a unit's place is
  `place = "desk"`, not `place = "on the desk"`.
- A reference that isn't known yet is `"?"`. An agent never fills one in by guessing.
- A reference to a file is its repo-relative path. A file outside the repo is an absolute path,
  with `~` for the home folder. A line in a file is `<path>#L<line>`.
- A thing's own attributes stay with the thing. Its name, status, version and notes are
  attributes.

## Edges

A relationship between two things is an edge. An edge has `from`, `to` and `relation`, and may
carry attributes of its own.

```toml
edges = [
  { from = "boss-es-8:program-change", to = "boss-es-8:patch", relation = "selects" },
]
```

- An edge names both ends by id. An end that isn't known yet is `"?"`.
- Anything that lies between two things belongs on the edge, not on either thing. For example, a
  cable's connector type is an attribute of the connection.
- A file of edges that all share one relation may leave `relation` out, and says so in its
  header. Every edge in `connections.<rig>.toml` is a `connects_to`.
- A single-valued reference field on a thing is a shorthand for an edge from that thing. For
  example, `part_of = "pedalboard"` on a unit is the edge
  `{ from = "<unit>", to = "pedalboard", relation = "part_of" }`. The compile expands it.

## Relations

`relation` comes from this list. It starts with the relations the inventory, the catalogs and the
vocabularies already use. A pilot run that needs a new relation proposes it in its observability
record, and adds it here once Tim agrees. Each relation will map to a standard predicate when the
graph is compiled. The candidates below are a first guess, and `?` means none has been chosen.

| Relation | Means | Used today in | Candidate predicate |
|---|---|---|---|
| `connects_to` | A signal or data path runs from one port to another | `connections.studio.toml` (every edge) | ? |
| `located_in` | A unit sits in a place | The inventory's `place` field | RO `located in` 🔶 |
| `in` | A place sits inside a larger place | `places.toml`'s `in` field | RO `located in` 🔶 |
| `part_of` | A thing is a component of a larger thing | The inventory's `part_of` field; concepts.toml's `part_of` | BFO `part of` 🔶 |
| `runs_on` | Software runs on a computer | The inventory's `runs_on` field | ? |
| `controls` | One unit sends control to another | The inventory's `controls` field | ? |
| `emulates` | A device models an original piece of gear | The inventory's `emulates` field | ? |
| `recreates` | A device recreates one effect or algorithm of an original | The Crystallizer catalog's `[[original]]` | ? |
| `selects` | One catalog entry chooses an instance of another, such as Program Change and Patch | The catalog example in [foundations §3.1](../docs/plans/foundations.md#31-catalogs) | ? |
| `broader` | The `from` concept is narrower than the `to` concept | concepts.toml's `broader` field; the vocab files | `skos:broader` ✅ |
| `narrower` | The inverse of `broader` | The vocab files | `skos:narrower` ✅ |
| `related` | Two concepts are associated, but neither is broader | The vocab files | `skos:related` ✅ |

Mapping relations between vocabularies, such as `same` and `close` in the vocab files, are not
edges here. They move to SSSOM mapping sets in phase 2, which carry their own predicates.

## Values and marks

- Data carries no claim marks. The marks ✅ 🔶 🧪 ❓ stay a convention for prose, such as this
  README and the comments in a TOML file.
- An unknown value is `"?"` in data and `?` in prose.
- Data carries no evidence fields, such as `seen`, `proof` or `built_by`. The evidence for data
  is the data itself, plus the checks that passed in its pull request. Each dataset drops its
  evidence fields when it is next migrated.
- Times are TOML local date-times, such as `2026-12-12T10:00:00`. A date alone is a TOML local
  date.

## Checks

`uv run scripts/check.py` runs every check that doesn't need the studio running, including the
inventory, vocabulary and observability record checks. It runs on every pull request too.
