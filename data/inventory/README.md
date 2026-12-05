# Structured studio data

This is the **query surface** for studio agents. It records what's here, its ports, and how
it's wired. The rules
for deriving this data are in [docs/studio/inventory.md](../../docs/studio/inventory.md); findings
and open questions are in [docs/studio/inventory-first-pass.md](../../docs/studio/inventory-first-pass.md).

| File | Holds |
|---|---|
| `ua-system.toml`, `monitoring.toml`, `sources.toml`, `amps.toml`, `pedals.toml`, `instruments.toml`, `controllers.toml`, `computer.toml`, `software.toml` | **Units** with their **ports**, grouped by area of the studio |
| `planned.toml` | Gear named in the live rig plan, not owned yet (`status = "planned"`) |
| `places.toml` | **Places** (room → furniture), referenced by a unit's `place` |
| `connections.<rig>.toml` | **Connections** for one rig (`studio` for now): fixed cables, RF links, standing virtual routes |
| `scenarios.toml` | **Intents** (who listens, on what, hearing what) and Tim's **preferred realization** |

## Conventions

- **Ids:** lowercase slugs. A port is referenced as `unit:port` (`apollo-x8:line-out-3`).
- **Port labels** are the developer's exact names, as read from the UA
  engine, I/O presets or the manual.
- Ranges such as `{ id = "in-{n}", range = [1, 4] }` and `{ id = "monitor-{ch}", channels = ["L", "R"] }`
  expand to individual ports.
- **Unknowns:** `"?"`, or a value ending in `?`. `check` lists them.
- **`confidence`** on connections: `declared` (Tim) · `console-label` (from a Console input
  name) · `observed` (read from the machine) · `inferred`.
- Per-session patches (which mic is in which snake channel) and mixer-internal routing
  (Console sends and mirrors) don't go here. Those are live state or scenario
  state.

## Query

```bash
uv run scripts/inventory.py check              # validate; list open values
uv run scripts/inventory.py units [--kind K]
uv run scripts/inventory.py ports apollo-x8
uv run scripts/inventory.py trace psm300-pack  # follow signal; stops at mixers
uv run scripts/inventory.py find "OX"
uv run scripts/inventory.py scenarios
```
