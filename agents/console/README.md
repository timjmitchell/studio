# UAD Console state

This agent reads UAD Console (both Apollos). It reads the live state from the UA Mixer Engine
and saves it as a snapshot, so agents and Tim can see what the mixer is actually doing:
monitor mixes, mirrors, inputs, sends, preamps. It also reads Console's saved sessions, I/O
presets and UAD plugin presets from their files.

This is a first pass (2026-10-11). It's read-only: the two engine scripts send only `get`, and `ua_files.py` only reads files. Writes (`set`)
are untested; see [control.md §6](../control.md#6-next-tests).

| File | What |
|---|---|
| [ua_snapshot.py](ua_snapshot.py) | Snapshot of the live state → `data/snapshots/ua-console/<date>.toml` + `.md`, and `latest.*` |
| [ua_schema.py](ua_schema.py) | The engine's self-described schema (properties, ranges, commands) → `data/snapshots/ua-console/engine-schema.json` |
| [ua_files.py](ua_files.py) | Console's saved files: sessions, I/O presets, UAD plugin presets. Reads files only, never the engine |

What Console is, where its files live and what's in them are in the
[UAD Console setup](../../data/setup/uad-console.md).

The snapshots stay in [data/snapshots/ua-console/](../../data/snapshots/ua-console/), with the
other data. The engine protocol and what's settable are in [UAD Console setup §5](../../data/setup/uad-console.md#5-control).

⚠️ Use one connection, and throttle it. A burst of new connections crashed the engine (and Console)
once ([inventory.md R15](../../docs/studio/inventory.md)). Both scripts reuse one connection.
Run them with Tim's go-ahead. `ua_files.py` doesn't touch the engine and is safe to run any time.

```bash
uv run agents/console/ua_snapshot.py [--label "before tracking vocals"]
uv run agents/console/ua_schema.py
uv run agents/console/ua_files.py sessions        # or: session NAME, io-presets, plugin-presets
```
