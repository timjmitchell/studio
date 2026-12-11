# Configuration

> This is phase 3 of the [docs-to-infrastructure plans](docs-to-infrastructure.md) (approved
> 2026-12-10). It covers the pilot devices only, and it depends on
> [grounded-capture.md](grounded-capture.md), which takes the integration facts out of the setup
> TOMLs.

The [device architecture](../research/studio-device-architecture.md#3-configuration) calls
configuration Tim's data: the choices he has made, and the outcomes they serve. Today it is spread
across six places in two shapes. This phase gives each pilot device one place for everything
configured for it.

## 1. Setup TOMLs

Once phase 1 has moved the integration facts, `data/setup/<unit>.toml` holds only Tim's choices:

- `controls` and `pairs_with`;
- counts and Tim's values. For example, the cue count and SD3's `master = true` are his values.
- `[[mapping]]` entries, each with a path;
- `[[agent]]` entries;
- `[[check]]` entries that expect Tim's state. For example, a check that a named Console session
  exists expects his state.

UAD Console and Superior Drummer 3 already have a setup TOML. Logic Pro and Guitar Pro 8 get one
only if they turn out to have choices to hold. The Neve 1073 and Crystallizer get one only if a
preset or a default of Tim's needs recording.

`uv run scripts/inventory.py check` validates the setup TOMLs in three ways:

- each `[[mapping]]` path exists;
- each `depends_on` resolves to an integration capability;
- each `[[check]]` has `run` and `expect`.

## 2. SD3's mappings

SD3's mappings move out of the code folder to `data/setup/superior-drummer-3/`:

- `agents/sd3/roles.toml`;
- `agents/sd3/midi-maps/`.

The setup TOML's `[[mapping]]` entries point to them. `sd3.py` reads the new paths and keeps
`--map` as an override.

Whether device mappings move at all is a question the device architecture leaves open in §7,
without a number. If Tim says no, they stay where they are, and the `[[mapping]]` entries point
there.

To check the move, run `uv run agents/sd3/sd3.py remap-mid` on the Car drum MIDI in the
scratchpad before and after. The two outputs must be identical byte for byte.

## 3. Outcomes

Where outcomes are recorded is [A3], and the doc proposes no default.

- If Tim answers "as data", one pilot `[[outcome]]` is written, with this shape:

  ```toml
  [[outcome]]
  id = "record-vocal-through-1073"
  goal = "Record a vocal through the Neve 1073 with Unison, into Logic"
  configuration = ["uad-console:session-?", "logic-pro:template-?"]
  depends_on = ["uad-neve-1073:unison-preamp", "uad-console:engine-get", "logic-pro:record-?"]
  ```

  This outcome spans three pilot devices: Logic, Console and the Neve 1073. The `?` ids stay
  unknown until phase 1 has captured the capabilities.
- If Tim answers "in preferences.md", the outcome stays as prose there, citing the capability ids.
- If Tim answers "in the skills that achieve them", each skill gets a section naming its outcome
  and the capability ids it depends on.

## 4. Version checks

`uv run scripts/inventory.py check --versions` becomes part of inventory maintenance. When an app
or a plug-in updates, it flags every capability proven only on the old version. The inventory
skill runs it after it reads the installed versions from the machine.

## 5. Out of scope until later pilots

Two things wait for later pilots:

- Virtual MIDI connections wait until the Stream Deck joins a pilot. At that point `inventory.py`
  gets a read-only CoreMIDI port listing through `mido`, so the inventory skill can compare the
  inventory's ports with the machine's.
- Settings that other apps store wait as well. Only their locations are recorded, as `[[location]]`
  entries. For example, the Stream Deck's profiles are stored in the app's own folder.

## 6. Blocking questions

| Question | Default | If Tim picks differently |
|---|---|---|
| **[A3]** Where are outcomes recorded? | The doc has none. Nothing is built until he answers | See §3 |
| Do device mappings move out of the code folders? This is device architecture §7, unnumbered | They move to `data/setup/<unit>/` | They stay, and `[[mapping]]` points to them |

## 7. Dependencies

This phase depends on phases 0 and 1. It shares `inventory.py` with phases 1 and 2, so the edits to
that file go in sequence.

## 8. Progress

Agents check items off and add notes as
[the index §7](docs-to-infrastructure.md#7-working-through-the-plans) sets out.

### 8.1 Checklist

- [ ] Tim has answered [A3], and whether device mappings move
- [ ] The UAD Console setup TOML holds only configuration
- [ ] The SD3 setup TOML holds only configuration
- [ ] Whether Logic, Guitar Pro 8, the Neve 1073 and Crystallizer need a setup TOML is decided and noted here
- [ ] `inventory.py check` validates the setup TOMLs
- [ ] SD3's mappings are moved, and `sd3.py` reads the new paths
- [ ] Check passed: `sd3.py remap-mid` output is byte for byte the same
- [ ] The pilot outcome is recorded where Tim chose
- [ ] The inventory skill runs `check --versions` after reading versions

### 8.2 Changes to the plan

None yet.
