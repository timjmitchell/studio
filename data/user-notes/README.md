# User notes

Each doc in this folder describes how Tim has one device or app set up in the studio. An agent
that works with a device starts at its user note. The doc says how the device is read and
controlled, lists its sessions and presets, and names the agents that act on it and the devices
it pairs with. The developer's own documentation stays in [data/manuals/](../manuals/), and the
user note links to it.

| Setup | Device |
|---|---|
| [logic-pro.md](logic-pro.md) | Logic Pro |
| [superior-drummer-3.md](superior-drummer-3.md) | Toontrack Superior Drummer 3 |
| [launchkey-mini-mk4.md](launchkey-mini-mk4.md) | Novation Launchkey Mini MK4 25 |
| [boss-ve-500.md](boss-ve-500.md) | Boss VE-500 Vocal Performer |
| [boss-es-8.md](boss-es-8.md) | Boss ES-8 Effects Switching System |
| [ik-tonex-pedal.md](ik-tonex-pedal.md) | IK Multimedia TONEX Pedal |
| [midi-guitar-3.md](midi-guitar-3.md) | Jam Origin MIDI Guitar 3 |
| [uad-console.md](uad-console.md) | Universal Audio UAD Console |
| [ezkeys-2.md](ezkeys-2.md) | Toontrack EZkeys 2 |
| [scaler-2.md](scaler-2.md) | Plugin Boutique Scaler 2 |
| [scaler-3.md](scaler-3.md) | Scaler Music Scaler 3 |
| [guitar-pro-8.md](guitar-pro-8.md) | Arobas Music Guitar Pro 8 |

## Conventions

- A user note covers exactly one device. Its file name is the device's id in the inventory
  (`data/inventory/*.toml`), and that inventory unit points back to it with a `user_notes` field.
- A group of devices used together, such as a drum setup, is a rig
  ([docs/studio/rigs/](../../docs/studio/rigs/)) or a setup in the
  [studio preferences](../../docs/studio/preferences.md#setups). Its doc links to the user notes of the
  devices in it.
- The frontmatter has three fields. `unit` is the inventory id. `apps` lists the names the
  device's apps have in macOS, so an agent can find the user note from the app in front. `tags`
  lists short names that kb matches on, such as `sd3`.
- The doc opens with a sentence that names the device and says what it does in the studio. A
  short list follows with the inventory unit, the product and its manuals, the control paths,
  the agents, and what hosts the device or pairs with it. kb gives these first lines the most
  weight.
- Anything Tim has observed, tested or decided goes in the user note, even when it would hold
  for every copy of the product. Claims carry the usual confidence marks: ✅ documented ·
  👁 observed in Tim's files · 🏷 read from the machine · 🔶 inferred · 🧪 tested (with date) ·
  ❓ to test. Docs use this legend and don't define their own.
- A device gets a user note when a workflow needs one.

## Shape being tried

On 2026-12-06 two user notes moved to a new shape as a trial:
[Superior Drummer 3](superior-drummer-3.md) and [UAD Console](uad-console.md). The other docs
keep the old shape until Tim decides.

- A `<unit id>.toml` lists facts about Tim's unit. It says where the unit's files live and
  what format they're in, how to read and control it, and what music it reads and writes, as
  concept ids. It also names the mapping files and agents the unit uses, and the checks an
  agent can run. Each fact records `proof`, `seen` and `on_version`, and each agent lists the
  facts its code depends on, so a version change shows what to re-test. The unit's identity,
  versions and wiring stay in the inventory.
- The `<unit id>.md` has the same headings for every device: How I use it, Decisions,
  Presets, How it works, Things to watch and Open questions. How I use it describes workflows,
  often with other devices.
- Each product's own terms, and the concepts they map to, are in a file in
  [docs/ontology/vocab/](../../docs/ontology/vocab/).
- An agent looks things up in the manual when it needs to, through the kb skill, and searches
  the web when the manual doesn't cover it. The TOML's `[manual]` block points at the sections
  that matter.
