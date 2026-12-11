# Agents that act on the studio

This folder is a first pass at **agents that do things** in the studio: they read live state,
change settings, and turn one kind of file into another. Each folder is one capability, with everything it needs:
a README (what it does, its status, how to run it), its scripts and its config.

| Folder / file | What |
|---|---|
| [control.md](control.md) | What an agent can drive (UAD Console, Logic, LUNA, MIDI gear, files), and how far each path is proven |
| [launchkey-pads/](launchkey-pads/README.md) | Design and document Launchkey Custom pad modes |
| [sd3/](sd3/README.md) | Superior Drummer 3 kits and grooves: GM drum MIDI on any SD3 kit |
| [scaler/](scaler/README.md) | Scaler 3 presets: write a song's chords and timings from a progression TOML |
| [ezkeys/](ezkeys/README.md) | EZkeys 2: a song's chords as MIDI for the Song Track, or as a project |
| [theory/](theory/README.md) | Keys, written keys, modes, scale positions, voicings; convert charts between capos and tunings; estimate keys from charts, GP and MIDI |
| [es-8/](es-8/README.md) | Boss ES-8: list patches, chains, loops and outputs from an Editor export |
| [console/](console/README.md) | Read UAD Console: live state into snapshots, and its saved sessions and presets |

## Conventions

- Agents are read-only by default. Before any write (Console `set`, AppleScript that changes Logic,
  MIDI to gear, files on the external drives): confirm with Tim, show a dry run, read back the
  result, and keep the prior state so it can be undone.
- Product knowledge from the developer stays with the manuals in `data/manuals/`. What Tim
  has observed, tested or decided about a device stays in its user note in `data/user-notes/`. Notes on a specific manipulation that only makes sense as
  part of an agent's process (e.g. the SD3 adapt method, Logic UI-scripting recipes) live
  here.
- Outputs go to `data/` (e.g. `data/snapshots/`). Config that belongs to the agent (e.g.
  `sd3/roles.toml`) lives in its folder.
- Agents stay separate even when their outputs are used together. Each agent's docs say
  which outputs of the other agent theirs work with (e.g. the Launchkey pad mode "SD3
  Default" and the SD3 kits it plays), so kb finds the link from either side.
- Run scripts from the repo root with `uv run agents/<name>/<script>.py`. Usage is in each
  script's docstring.
- Later, a capability that's used often can get a Claude Code skill
  (`.claude/skills/<name>`) that points here.
