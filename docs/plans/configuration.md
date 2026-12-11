# Configuration

> This is phase 3 of the [docs-to-infrastructure plans](docs-to-infrastructure.md). It was
> rewritten on 2026-12-10 after Tim answered phase 0's questions. It covers the pilot devices
> only, and it depends on [grounded-capture.md](grounded-capture.md), which takes the integration
> facts out of the setup TOMLs.

The [device architecture](../research/studio-device-architecture.md#3-configuration) calls
configuration Tim's data: the choices he has made, and the outcomes they serve. Today it is spread
across six places in two shapes. This phase gathers it into studio rigs.

## 1. Studio rigs

A studio rig is a named configuration of Tim's studio, shaped as a graph. Its nodes are his units,
their ports and software endpoints, such as a virtual MIDI port or a Console channel. Its edges are
connections and control relations. Each node can carry Tim's settings for that device in that rig.

The inventory already has the idea. `inventory.py` loads every `connections.<rig>.toml` together,
and [connections.studio.toml](../../data/inventory/connections.studio.toml) declares
`rig = "studio"`. This phase widens it:

- Rigs move to `data/rigs/<rig>.toml`, and `inventory.py` reads them from there.
  `connections.studio.toml` becomes the start of `data/rigs/studio.toml`.
- A rig holds edges of every kind, not just cables. For example, `controls`, `pairs_with` and the
  Stream Deck column → Console channel map are edges.
- A rig holds each device's settings as properties of its node, under the data conventions in
  [foundations §3](foundations.md#3-data-conventions).
- Part of a rig can say which reference rig it instantiates. For example, if Tim wires the ES-8
  with the four-cable method, that part of the studio rig points to the ES-8 catalog's reference
  rig.

```toml
rig = "studio"

[[edge]]
from = "apollo-x8:monitor-L"
to = "hr824-pair:in-L"
relation = "connects"
medium = "physical"

[[edge]]
from = "uad-console"
to = "apollo-x8"
relation = "controls"

[node."superior-drummer-3"]
kit_preset = "Yamaha for midi"
master = true
mapping = "data/mappings/superior-drummer-3/yamaha-for-midi.toml"

[node."boss-es-8"]
patches = "data/mappings/boss-es-8/patches.toml"
instance_of = ["rig:boss-es-8/four-cable-method"]   # only if Tim wires it that way
```

The pilot fills `data/rigs/studio.toml` for the pilot devices and the edges between them. Other
devices' connections come across unchanged from `connections.studio.toml`, and gain settings later.

### 1.1 What moves in

These move into the studio rig:

- the configuration half of the two trial setup TOMLs: `controls`, `pairs_with`, counts and Tim's
  values, `[[mapping]]` and `[[agent]]` entries. For example, the cue count and SD3's
  `master = true` are Tim's values.
- the state that today sits in setup docs. For example, the ES-8's banks, SD3's presets in use and
  Logic's templates are state.
- the `[studio]` table of the Crystallizer catalog, which records where Tim's copy keeps its
  settings and presets.

After the move, the trial setup TOMLs are empty and are removed. What is left of each device's
setup doc is its user note.

### 1.2 Checks

`uv run scripts/inventory.py check`, run by `scripts/check.py`, validates the rigs:

- each node and each edge's ends resolve to a unit, a port or a catalog entry;
- each `relation` is in the list;
- each mapping path exists;
- each `instance_of` resolves to a reference rig.

`uv run scripts/inventory.py trace` and `ports` give the same output before and after the move,
for the connections that existed before.

## 2. Device mappings

A device mapping is a file that translates between the studio and one device. For example,
`agents/sd3/roles.toml` and `agents/sd3/midi-maps/` translate studio drum roles to SD3's notes.
They are Tim's choices, so they are configuration, and the rig points to them.

Whether they move out of the code folders is a question the device architecture leaves open in §7,
without a number. The default is `data/mappings/<unit>/`. `sd3.py` reads the new paths and keeps
`--map` as an override. If Tim says no, they stay where they are, and the rig points there.

To check the move, run `uv run agents/sd3/sd3.py remap-mid` on the Car drum MIDI in the
scratchpad before and after. The two outputs must be identical byte for byte.

## 3. Outcomes

Where outcomes are recorded is [A3]. A rig is a natural home, because an outcome is what a rig, or
part of one, is for. Nothing is built until Tim answers.

- If Tim answers "in the rig", one pilot `[[outcome]]` is written, with this shape:

  ```toml
  [[outcome]]
  id = "record-vocal-through-1073"
  goal = "Record a vocal through the Neve 1073 with Unison, into Logic"
  uses = ["uad-neve-1073:unison", "uad-console:engine-get", "logic-pro:record"]
  ```

  This outcome spans three pilot devices: Logic, Console and the Neve 1073. Its `uses` ids are
  catalog entries from phase 1.
- If Tim answers "in preferences.md", the outcome stays as prose there, citing the catalog ids.
- If Tim answers "in the skills that achieve them", each skill gets a section naming its outcome
  and the catalog ids it uses.

## 4. After an update

When an app or a plug-in updates, the inventory skill reads the new version from the machine and
lists the device's checks and live tests. Checks run in `scripts/check.py`, and live tests are
scripts that Tim or an agent runs in the studio. A test that fails is a recommendation in the
observability record, to fix the catalog, the rig or the user note.

## 5. Out of scope until later pilots

Three things wait for later pilots:

- Virtual MIDI connections wait until the Stream Deck joins a pilot. At that point `inventory.py`
  gets a read-only CoreMIDI port listing through `mido`, so the inventory skill can compare the
  rig's ports with the machine's.
- Settings that other apps store wait as well. Only their locations are recorded, as node
  properties. For example, the Stream Deck's profiles are stored in the app's own folder.
- The one-man-band live rig in [docs/studio/rigs/](../studio/rigs/) is planned, not built. It
  becomes `data/rigs/one-man-band-live.toml` when Tim builds it.

## 6. Blocking questions

| Question | Default | If Tim picks differently |
|---|---|---|
| **[A3]** Where are outcomes recorded? | The plan suggests the rig. Nothing is built until he answers | See §3 |
| Do device mappings move out of the code folders? This is device architecture §7, unnumbered | They move to `data/mappings/<unit>/` | They stay, and the rig points to them |

## 7. Dependencies

This phase depends on phases 0 and 1. It shares `inventory.py` with phases 1 and 2, so the edits to
that file go in sequence.

## 8. Progress

Agents check items off and add notes as
[the index §7](docs-to-infrastructure.md#7-working-through-the-plans) sets out.

### 8.1 Checklist

- [ ] Tim has answered [A3], and whether device mappings move
- [ ] `data/rigs/studio.toml` exists, started from `connections.studio.toml`, and `inventory.py` reads it
- [ ] Check passed: `inventory.py trace` and `ports` output unchanged for the old connections
- [ ] The pilot devices' settings and control edges are in the studio rig
- [ ] The trial setup TOMLs for UAD Console and SD3 are emptied into the catalog and the rig, and removed
- [ ] The Crystallizer catalog's `[studio]` table is moved into the rig
- [ ] `inventory.py check` validates rigs
- [ ] SD3's mappings are moved, and `sd3.py` reads the new paths
- [ ] Check passed: `sd3.py remap-mid` output is byte for byte the same
- [ ] The pilot outcome is recorded where Tim chose
- [ ] The inventory skill lists a device's checks and live tests after an update

### 8.2 Changes to the plan

- 2026-12-10 · S1 · Setup TOMLs were replaced by studio rigs, which hold Tim's edges, device
  settings and mappings as one graph-shaped dataset. Version checks against `on_version` were
  replaced by re-running checks and live tests after an update. Tim decided the underlying changes
  on 2026-12-10.
