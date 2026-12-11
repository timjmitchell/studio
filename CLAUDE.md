# studio

This repo runs on Tim's studio Mac Studio. It's the working home for his music (projects,
songs, lyrics, charts, sessions) and the **agentic context** for the studio. Agents use it to
understand the gear, how it's wired, and how to act on it (Logic, UAD Console, MIDI gear),
and to help with workflows, automation and research. Tim works directly in these folders,
so keep the layout human-friendly.

## Where things live

| Path | What | Notes |
|---|---|---|
| `music/<project>/<song>/` | **Songs**: one folder per song, per project (`hot-fog`, `one-man-band`, `club-business`) | `<song>.md` is the song doc (frontmatter) and the **source of truth** for that song. See `music/README.md` |
| `docs/studio/` | **Studio docs**: [overview](docs/studio/overview.md) (one page: devices and routing), [inventory](docs/studio/inventory.md) (rules for deriving the inventory, and the open questions), [plugins](docs/studio/plugins.md) (families and what they emulate), `rigs/` (planned rigs, e.g. the one-man-band live rig) | Start with the overview |
| `docs/ontology/` | **Ontology (under construction)**: [model](docs/ontology/model.md) (concepts, vocabulary, entities, the cascade) and the developer-term [glossary](docs/ontology/glossary.md). See its [README](docs/ontology/README.md) | Working material; keep it out of entry-point READMEs |
| `data/inventory/` | **Structured inventory** (TOML): units, ports, connections. The one door to each device | Find a device, then `uv run scripts/inventory.py show <unit>` lists every level for it (user note, catalog, manual, preferences). Also `check / ports / trace / find` |
| `docs/studio/preferences.md` | **Studio preferences** (draft): how Tim works across devices, the goal each choice serves, and the listening and recording setups | Device mechanics stay in `data/user-notes/` |
| `data/user-notes/` | **User notes**: Tim's view of each device (`<unit id>.md`): how it's set up, read and controlled, its presets, agents and pairings | The entry point for working with a device. See its [README](data/user-notes/README.md) |
| `data/manuals/` | **Manuals** for owned gear and software, from the developer, converted to Markdown | Registry: `data/manuals/sources.toml`. Mirrors: UAD Console, MIDI Guitar 3, music21 |
| `docs/research/` | Research notes, music-format investigation, named techniques, papers | |
| `kb/` | Retrieval index over `data/manuals`, `docs` and `music` | Rebuild: `uv run kb/index.py` |
| `agents/` | **Agents that act on the studio** (first pass): [control.md](agents/control.md) (what an agent can drive, how far each path is proven), `launchkey-pads/` (Launchkey Custom pad modes), `sd3/` (`sd3.py`: SD3 kits, grooves, MIDI → project/AU preset), `console/` (`ua_snapshot.py`, `ua_schema.py`: live Console state). See [agents/README.md](agents/README.md) | Agent-specific notes live here; product field notes stay in `data/manuals` |
| `scripts/` | Converters, fetchers, `sync_bounces.py`, `inventory.py`, `midi_dump.py` | Each has usage in its docstring |

Outside the repo, Logic projects live on `/Volumes/Samsung_X5/Hot Fog/` (check it's
mounted). Club Business and other soul/originals sessions (Logic, LUNA and Ableton) are in
`/Volumes/Samsung_X5/Soul Originals/`. One-man-band sessions are in
`/Volumes/Samsung_X5/Oneman Band/`, mostly one folder per song (`Car-built-to-spill/`), with some
`.logicx` projects at the top level and Guitar Pro files alongside. Rehearsal recordings are on `/Volumes/RAID/`. Bounces are in Google Drive (`My
Drive/Hot Fog/New- 3rd Album/Bounces`).

## How to answer and act

- Look things up; don't guess. Use the `kb` skill for gear, manuals and songs, and
  `logichelp` for Logic Pro. Cite files as links. If the docs don't cover something, say so.
- For a question about one device or app (Logic, SD3, the VE-500…), start at its user note in
  `data/user-notes/`.
- For studio questions (what's connected, why there's no sound, what can do X), read
  `docs/studio/overview.md`, then query `data/inventory/`, then read **live state** (below).
  Live state beats saved state, and saved state beats notes.
- Store vocabulary precisely and talk about it naturally. Use the reference terms in
  `docs/ontology/model.md` §4 (e.g. *monitor mix*, *main mix*, *submix*) and keep developer terms
  exact (UA *Cue*, Boss *Patch*). Tim says "monitor mix" for what UA calls a cue. Bare
  "monitor" means the main mix.
- Unknowns stay unknown. Mark them `?` and ask. Never fill in wiring, locations or models
  by guessing.

## Live studio surfaces

- **UA Mixer Engine** (UAD Console state): TCP `127.0.0.1:4710`, send `get <path>\0` and get
  JSON back. **Use one connection and throttle it.** A burst of new connections crashed the
  engine (and Console) once; see `docs/studio/inventory.md` R15. Paths: `/devices/N`, `/devices/N/inputs/M`, `/devices/N/outputs/M`. Device 0 is
  the Apollo x8, device 1 the Twin X.
- **Console files:** `~/Documents/Universal Audio/Sessions/*.uadmix` and `IOPresets/*.uadio`
  (XML). Global settings that sessions don't save (cue mirrors, cue count, sample rate,
  clock) are in `~/Library/Preferences/Universal Audio/UA Mixer Engine.ini` (XML).
- **Logic Pro:** AppleScript via System Events (the `applescript` MCP server); snippets are in
  the [Logic Pro setup §6](data/user-notes/logic-pro.md#6-control-from-an-agent) and the Arbitrary Overlord session notes.
- **Machine probes:** `system_profiler`, `ioreg` (developer device names), CoreMIDI, plugin
  folders.

Everything is read-only by default. Before any write (UA engine `set`, AppleScript that changes
Logic, MIDI to gear, moving files on the external drives): confirm with Tim, show a dry run,
read back the result, and keep the prior state so it can be undone.

## Conventions

- Agents may create worktrees, branches, commits and pull requests for work in this repo without
  asking each time (Tim, 2026-12-10). Agents never merge: merging is Tim's acceptance. This
  covers the repo only; writes to live surfaces and files outside the repo still follow the
  confirmation rules above.
- **Slugs** for folders and ids: lowercase-with-hyphens (`the-killing-moon`, `apollo-x8`).
- **Bounces:** `<song-folder>_<YYYY-MM-DD>_<tag>.mp3` in the Drive Bounces folder, then
  `uv run scripts/sync_bounces.py`.
- **Claim confidence** in notes: ✅ documented · 🔶 inferred · 🧪 tested (with date) · ❓ to
  test.
- To add a manual, add the PDF and a `sources.toml` entry, then
  `uv run scripts/convert_manuals.py` and `uv run kb/index.py`. Online-only manuals get a
  fetch script (see `scripts/fetch_*`).
- To add gear, follow the capture workflow in `docs/studio/inventory.md` §7, then run
  `uv run scripts/inventory.py check`.
- Follow [docs/writing.md](docs/writing.md) when you write or edit docs. Headings name the
  topic only, and every paragraph and list item starts with a real sentence.
- Follow [docs/skill-authoring.md](docs/skill-authoring.md) when you write or edit a skill in
  `.claude/skills/`.

## Toolchain preferences

- **Node.js**: managed via `nvm`. Don't install Node from Homebrew, the macOS installer, or `n`. If `node`/`npx` isn't on PATH, ensure nvm is sourced (`source ~/.nvm/nvm.sh`) before running.
- **Python**: managed via `uv`. Use `uv run`, `uv add`, `uv sync` — not `pip`, `pyenv`, or `poetry`.
- **Config files**: prefer TOML over JSON/YAML when authoring new config (e.g. `pyproject.toml` for Python projects).
