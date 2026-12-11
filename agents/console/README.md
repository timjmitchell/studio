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
| [streamdeck/sd_console.py](streamdeck/sd_console.py) | Stream Deck + → Console over Mackie Control (mute, solo, fader per channel, names and lights back on the Stream Deck), replacing UA Midi Control. Channel map in [streamdeck/map.toml](streamdeck/map.toml). Dry run by default; `--live` writes to the engine (🧪 2026-12-09: live, 10 channels on two Mackie units, names and lights back on the Stream Deck). Start the script before the Stream Deck app: the plugin only finds the `Console MCU` ports if they exist when it starts. The plugin also hangs if it gets feedback while starting: the script waits for the plugin's Mackie connection query, doesn't answer it, and starts feedback 2 s later. `--silent` sends nothing back, for debugging |
| [streamdeck/sdctl.py](streamdeck/sdctl.py) | Runs and checks the bridge: `status` (ends with a `Next:` line), `start` / `restart` / `stop` in the order that works, `log`, and `map [--write]` to keep map.toml in step with Console. The [stream-deck-uad-console skill](../../.claude/skills/stream-deck-uad-console/SKILL.md) drives it |

What Console is, where its files live and what's in them are in the
[UAD Console setup](../../data/user-notes/uad-console.md).

The snapshots stay in [data/snapshots/ua-console/](../../data/snapshots/ua-console/), with the
other data. The engine protocol and what's settable are in [UAD Console setup, Control](../../data/user-notes/uad-console.md#control).

⚠️ Use one connection, and throttle it. A burst of new connections crashed the engine (and Console)
once ([inventory.md R15](../../docs/studio/inventory.md)). Both scripts reuse one connection.
Run them with Tim's go-ahead. `ua_files.py` doesn't touch the engine and is safe to run any time.

```bash
uv run agents/console/ua_snapshot.py [--label "before tracking vocals"]
uv run agents/console/ua_schema.py
uv run agents/console/ua_files.py sessions        # or: session NAME, io-presets, plugin-presets
```
