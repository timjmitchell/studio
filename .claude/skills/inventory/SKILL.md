---
name: inventory
description: Keep the studio inventory (data/inventory/) current and in step with Tim's gear vocabulary (docs/ontology/gear-vocabulary.md). Checks inventory facts against the machine, suggests kinds for units, reviews suggestions other skills have left, and runs a Q&A where Tim asks what terms exist, which units they cover, and has them edited on the spot. Use when Tim asks about gear kinds or terms, wants the inventory checked or tidied, or adds or removes gear.
---

# Keeping the inventory

The inventory holds facts about Tim's gear, and the gear vocabulary holds Tim's terms for kinds of
gear. This skill keeps the two in step. It changes only files in this repo. Gear, Console and Logic
are never touched from here.

## 1. Check the facts

Run `uv run scripts/inventory.py check` first, then compare the inventory with the machine using
read-only probes:

- Software versions: `defaults read '<app or bundle>/Contents/Info.plist' CFBundleShortVersionString`
  against each unit's `product.version`.
- Plug-ins: `/Library/Audio/Plug-Ins/Components`, `VST3` and `VST`, against the units that are
  plug-ins.
- Storage: `ls /Volumes` and `diskutil list`, against the storage units.
- USB and MIDI gear: `system_profiler SPUSBDataType` and the CoreMIDI names
  (`uv run scripts/midi_dump.py`), against the units and their port labels.

Report what differs. When Tim says go, edit the TOML, mark each changed fact 🏷 with the date, and
run `check` again. Gear that's new to the inventory follows the capture workflow in
[docs/studio/inventory.md](../../../docs/studio/inventory.md) §7. A fact the machine can't show stays
`"?"`, and nothing is guessed.

## 2. Line the units up with the vocabulary

Run `uv run scripts/inventory.py kinds`. It reads the kinds from
[gear-vocabulary.md](../../../docs/ontology/gear-vocabulary.md) and prints:

- the `kinds` list it proposes for each owned unit, where the first kind is the one Tim calls it
  by;
- names Tim listed in the vocabulary that aren't in the inventory;
- inventory kinds that no vocabulary kind replaces;
- owned units Tim hasn't listed under any kind.

Show Tim the units marked with an arrow and the other three lists. When he agrees,
`uv run scripts/inventory.py kinds --apply` writes the `kinds` lists, and `check` runs after it.
The vocabulary's own decisions are at the top of that page, and they apply here.

## 3. Review the suggestions

[data/inventory/suggestions.md](../../../data/inventory/suggestions.md) collects suggestions about
gear and gear terms. Any skill that gets confused leaves one there, such as a unit with no kind,
a term with no kind, or gear that isn't in the inventory. Go through them with Tim, make the change
he decides on, and delete the line.

## 4. Answer questions and edit

Tim asks things like "what kinds do we have for amps?", "which units are controllers?" or "what
does the ES-8 count as?". Answer from the vocabulary page and the inventory, using
`inventory.py kinds`, `units --kind <id>`, `find <text>` and `show <unit>`. When Tim decides on a
change, make it directly in gear-vocabulary.md or the inventory TOML, then run `kinds` and `check`
and show what changed.

## Leaving a suggestion from another skill

A skill that can't place a piece of gear or a gear term adds one line to the suggestions file, in
this form:

```markdown
- 2026-12-09 · device · "the Strymon" could be strymon-flint-v2 or a planned unit; which is it?
```
