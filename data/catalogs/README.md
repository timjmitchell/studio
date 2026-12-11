# Device catalogs

A catalog is one device's vocabulary: the terms that matter for working with it, in the
developer's words. Each catalog is a SKOS concept scheme, one file per device, named after the
device's inventory unit: `data/catalogs/<unit>.toml`. The design and its reasons are in
[foundations §3.1](../../docs/plans/foundations.md#31-catalogs), and the
`device-capture` skill builds catalogs as
[grounded-capture §2](../../docs/plans/grounded-capture.md) sets out.

This README is the schema. [soundtoys-crystallizer.toml](soundtoys-crystallizer.toml) predates
it, and it is rebuilt to this schema in session S4. Until then it is the only catalog, and it
still uses the older `[[entry]]` shape that
[device-catalogs.md](../../docs/ontology/device-catalogs.md) describes.

## Rules

- A device gets its inventory unit before its catalog, so the inventory stays the one door.
- Every id, reference and edge follows the [data conventions](../README.md).
- A catalog holds facts that would be true in anyone's studio. Facts about Tim's copy, such as
  where his presets live, go to the studio rigs in phase 3.
- A catalog carries no evidence fields and no claim marks. `built`, `built_by`, `seen` and the
  `🏷` marks are dropped.
- Procedures stay out. The manual says how to use each entry, one hop away through its `section`
  and `line`.

## File layout

A catalog has these parts, in this order. Only the header and `[provenance]` are required.

| Part | Holds |
|---|---|
| Header keys | `device`, `developer`, `manual`, `manual_url` |
| `[provenance]` | Where the catalog as a whole came from, as [data/provenance/](../provenance/README.md) sets out |
| `[[original]]` | What the device is based on, as its own sources say |
| `[[claim]]` | What the developer says the whole device is or does |
| `[[bundle]]` | One row per installed plug-in bundle |
| `[[concept]]` | One row per entry |
| `[[edge]]` | Relations between entries |
| `[[constraint]]` | Limits and known problems, each attached to one entry |
| `[[reference_rig]]` | Wiring patterns the developer's manual describes |

### Header keys

| Key | Holds |
|---|---|
| `device` | The inventory unit id |
| `developer` | The developer's name, as it writes it |
| `manual` | The repo path of the converted manual |
| `manual_url` | Where the developer publishes the manual |

### `[[concept]]`

| Field | Required | Holds |
|---|---|---|
| `id` | Yes | `<device>:<term>`, with the term as a slug, such as `soundtoys-crystallizer:pitch` |
| `prefLabel` | Yes | The term in the developer's spelling, such as `PITCH` |
| `altLabel` | No | A list of other spellings the developer or its files use |
| `kind` | Yes | `thing`, `feature` or `control` |
| `definition` | Yes | One sentence, taken from the manual section |
| `section` | Yes | The manual's heading, as it appears in the converted manual. `"?"` when the manual doesn't cover the entry |
| `line` | Yes | The line of that heading in the converted manual. `"?"` with `section` |
| `selected` | Yes | Why the entry is in the catalog: `core`, `integration` or `shared` |
| `values` | No | The named settings of a switch or menu |
| `claims` | No | General concepts the developer says this entry is or does, in its words |
| `prov` | No | Provenance that differs from the `[provenance]` table |

These are the meanings of `selected`, which Tim set on 2026-12-10 and
[grounded-capture §2.2](../../docs/plans/grounded-capture.md#22-selection) gives with examples:

- `core` covers the main thing the device does, such as Crystallizer's grain and pitch controls.
- `integration` covers where the device meets other devices, such as MIDI messages, ports, file
  formats, AU and VST3 identity, and Mackie Control.
- `shared` covers a concept many devices share, which gives a mapping its value, such as patch,
  preset, bus, send or monitor mix.

An `integration` entry carries the attributes an agent needs to act on it, as fields on the entry.
For example, a MIDI message entry says whether the device transmits or recognizes it, on which
channels and with which range. The field names for these settle in the first run that has
integration entries, the ES-8 run in S6, and are added to this README then.

### `[[edge]]`

An edge has `from`, `to` and `relation`, and both ends are entry ids. `relation` comes from the
list in the [data conventions](../README.md#relations). Edges between entries carry the device's
capabilities. For example, Program Change `selects` Patch. A capability isn't stored as its own
entry unless the ES-8 run shows it can't be inferred from the entries and their edges.

### `[[constraint]]`

A constraint has `on`, the id of the entry it concerns, and `text`, one sentence. It may add a
`prov` table for its source. For example, "the Stream Deck MIDI plugin 4.4 hangs on Mackie
feedback" has `on` set to the plugin's Mackie Control entry.

### `[[bundle]]`

A plug-in's bundles are read from the bundles themselves. Each row has these fields, with `"?"`
for one a bundle doesn't give:

| Field | Holds |
|---|---|
| `format` | `au`, `vst3`, `vst` or `aax` |
| `path` | The bundle's absolute path |
| `au_type`, `au_subtype`, `manufacturer` | The AU component's four-character codes |
| `vst3_subcategories` | The VST3 subcategories, as a list |
| `version` | The bundle's version string |

### `[[reference_rig]]`

A reference rig records a wiring pattern the developer's manual describes, such as the ES-8's
"Switching Between Two Amps". Its nodes are kinds of gear, not Tim's units.

| Field | Holds |
|---|---|
| `id` | `rig:<device>-<slug>`, such as `rig:boss-es-8-two-amps` |
| `name` | The pattern's name in the manual |
| `section`, `line` | Where the manual describes it |
| `nodes` | A list of `{ id, kind }`, where `kind` is a gear kind or a catalog entry id |
| `edges` | A list of edges between node ids, following the data conventions |

### `[[original]]` and `[[claim]]`

These two tables keep the shape they have in the Crystallizer catalog.

## Example

This sketch shows the parts together. Its values are illustrative.

```toml
device = "soundtoys-crystallizer"
developer = "Soundtoys"
manual = "data/manuals/plugins/Soundtoys-Crystallizer-Manual.md"
manual_url = "https://www.soundtoys.com/wp-content/uploads/Crystallizer-Manual.pdf"

[provenance]
wasDerivedFrom = "data/manuals/plugins/Soundtoys-Crystallizer-Manual.md"
generatedAtTime = 2026-12-12T10:00:00
wasAttributedTo = "agent:device-capture"
actedOnBehalfOf = "Tim"
wasGeneratedBy = "run:device-capture/2026-12-12-soundtoys-crystallizer"

[[bundle]]
format = "au"
path = "/Library/Audio/Plug-Ins/Components/Crystallizer.component"
au_type = "aufx"
au_subtype = "CR  "
manufacturer = "SToy"
vst3_subcategories = "?"
version = "5.5.3.18786"

[[concept]]
id = "soundtoys-crystallizer:pitch"
prefLabel = "PITCH"
kind = "control"
definition = "Sets the pitch shift applied to each grain, in semitones."
section = "PITCH"
line = 210
selected = "core"
prov = { hadPrimarySource = "data/manuals/plugins/Soundtoys-Crystallizer-Manual.md#L210" }

[[concept]]
id = "soundtoys-crystallizer:reverse"
prefLabel = "Reverse"
kind = "control"
definition = "Plays each grain backwards."
section = "?"
line = "?"
selected = "core"
```

The [[term]] rows in [docs/ontology/vocab/](../../docs/ontology/vocab/) join the catalogs during
phase 1. Their reviewed state carries over, and their `maps_to` mappings move to SSSOM in phase 2.
