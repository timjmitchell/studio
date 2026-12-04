# console: read live UAD Console state

**What it does:** reads the live state of UAD Console (both Apollos) from the UA Mixer Engine
and saves it as a snapshot, so agents and Tim can see what the mixer is actually doing:
monitor mixes, mirrors, inputs, sends, preamps.

**Status:** first pass (2026-10-11). Read-only: both scripts send only `get`. Writes (`set`)
are untested; see [control.md §6](../control.md#6-next-tests-each-one-write-with-tim-watching).

| File | What |
|---|---|
| [ua_snapshot.py](ua_snapshot.py) | Snapshot of the live state → `data/snapshots/ua-console/<date>.toml` + `.md`, and `latest.*` |
| [ua_schema.py](ua_schema.py) | The engine's self-described schema (properties, ranges, commands) → `data/snapshots/ua-console/engine-schema.json` |

The snapshots stay in [data/snapshots/ua-console/](../../data/snapshots/ua-console/), with the
other data. The engine protocol and what's settable are in [control.md §2](../control.md#2-uad-console).

⚠️ **One connection, throttled.** A burst of new connections crashed the engine (and Console)
once ([inventory.md R15](../../docs/studio/inventory.md)). Both scripts reuse one connection.
Run them with Tim's go-ahead.

```bash
uv run agents/console/ua_snapshot.py [--label "before tracking vocals"]
uv run agents/console/ua_schema.py
```
