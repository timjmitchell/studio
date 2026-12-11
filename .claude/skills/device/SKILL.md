---
name: device
description: Work with one studio device or app (Logic, UAD Console, SD3, EZkeys, Scaler, Guitar Pro, MIDI Guitar 3, the VE-500, ES-8, TONEX, Launchkey…) - read its state, control it, get music into it, or troubleshoot it. Use before acting on any device. Gives the order to read things in - the user notes, the manual, the control path, the mapping files, then live state - and how to record what was learned.
---

# Working with a device

An agent that works with a device reads in a fixed order: what Tim has written about his unit,
then the developer's manual, then the control path, then the mapping files, then the device's
live state. Live state beats saved state, and saved state beats notes. Every write follows the
rules in [CLAUDE.md](../../../CLAUDE.md): confirm with Tim, show a dry run, read back the
result, and keep the prior state so it can be undone.

## 1. Find the unit

Turn what Tim said into one unit id, the id used in `data/inventory/*.toml` and
`data/user-notes/`.

- A product or app name ("SD3", "Console", the app in front) matches the inventory unit's
  `name` or `product`, or a user note's `apps` and `tags` frontmatter.
- A developer's term ("the Cue", "a Summing Stack") is in a device catalog in
  `docs/ontology/vocab/<unit>.toml`, which names the device.
- A modelled brand or a description ("the Farfisa", "the compressor on track 4") resolves
  through the data: what a unit `emulates` in the inventory (where it's recorded), the
  plug-in families in [docs/studio/plugins.md](../../../docs/studio/plugins.md), or the
  Session itself. "Track 4" needs live state, so read the session in step 5 before naming the
  unit.
- If two units fit, or none does, ask Tim. Never guess a unit, a port or a wiring. Leave a line
  in [data/inventory/suggestions.md](../../../data/inventory/suggestions.md) too, so the
  inventory skill can sort it out with Tim later.

Then run `uv run scripts/inventory.py show <unit>`. The inventory is the one door to every
device: `show` gives the unit's facts and wiring, and lists every level there is for it (user
notes, catalog, manual, the studio preferences and setups that involve it). The steps below
go down those levels.

For a question that spans devices (what's connected, why there's no sound), start with
[docs/studio/overview.md](../../../docs/studio/overview.md) and
`uv run scripts/inventory.py trace|find`, then come back here for each device involved.

## 2. Read the user notes

Read the unit's user notes in `data/user-notes/`:

1. `<unit>.toml`, if it exists, for the facts: where its files live, formats, the read and
   control paths with how proven each is, what music it reads and writes, the mapping files
   and agents it uses, and the checks.
2. `<unit>.md` for how Tim uses the device, his decisions, things to watch and open questions.
   Decisions are Tim's choices: follow them, and don't "fix" them without asking. Choices that
   tie several devices together, and the goal each serves, are in
   [docs/studio/preferences.md](../../../docs/studio/preferences.md).
3. The inventory unit for its version, ports and wiring.

Compare each fact's `on_version` in the TOML with the inventory's version. If they differ, run
the unit's `[[check]]` entries (read-only ones only) and tell Tim what no longer matches before
relying on it.

Only two devices have a TOML yet (SD3 and UAD Console). For the others, the `.md` holds
everything; read its header list and its control section.

## 3. Look things up in the manual

Look up only what the task needs. Start from the TOML's `[manual]` sections, or the links in
the doc.

- Use the `kb` skill for any manual, and `logichelp` for Logic Pro.
- If the manual doesn't cover it, search the web. Prefer the developer's own pages; treat
  forum posts and reverse-engineered protocols as 🔶 until they're tested here.
- A developer term that isn't in the product's vocabulary file is a candidate for it: note
  the term, its meaning and its source.

## 4. Choose the control path

Pick a read or control path from the TOML's `[[read]]` and `[[control]]` entries (or the doc's
control section), preferring 🧪 tested paths over ✅ documented ones, and those over 🔶 or ❓.
[agents/control.md](../../../agents/control.md) summarizes every path across devices.

- Follow each path's `rules` and `confirm`. For example, the UA Mixer Engine takes one
  connection, throttled, and only with Tim's go-ahead.
- Use the agent scripts the TOML names (`[[agent]]`) rather than writing new code. A script's
  docstring has its usage.
- If no path reaches what's needed, say so and suggest the nearest one. Don't improvise a
  write path.

## 5. Apply the mapping files

When music goes into a device, translate it with the mapping files the TOML lists
(`[[mapping]]`), such as the studio drum roles in `agents/sd3/roles.toml`. The translations
between song data and a device (song bars to the device's timeline, concert pitch to the
device's transpose, chords to its chord form) are in
[song-model §5.3](../../../docs/ontology/song-model.md#53-translations). Where the device stores
a setting the translation needs, read it from the device's files instead of a song record.

## 6. Read live state

Read the device's live state last, just before acting, through the path chosen in step 4:
the UA engine, Logic through Accessibility, a fresh export or screenshot. It beats anything
saved. Where it differs from the saved files or the notes, report the difference as drift;
don't overwrite either side to make them agree.

Some devices have no live read path (SD3 is read from saved files; the TONEX sends nothing
back). Say so, and ask Tim what's loaded when it matters.

## 7. Act, then record

For a write, confirm with Tim first, show a dry run, keep the prior state, act, and read the
result back.

Afterwards, record what was learned where the next agent will find it:

- A fact confirmed or found goes in the unit's TOML (or its doc, for old-shape devices) with
  `proof`, `seen` and `on_version`; a manual or web source goes with it.
- A check that ran gets its `last_passed` date.
- Something Tim decided goes under Decisions in the doc, dated.
- Something still unknown goes under Open questions, marked ❓.

Tell Tim what you changed in the repo.
