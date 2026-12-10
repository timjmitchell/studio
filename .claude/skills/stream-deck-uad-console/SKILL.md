---
name: stream-deck-uad-console
description: Runs, checks and fixes the bridge from the Elgato Stream Deck (Stream Deck +) to UAD Console, which gives each UAD Console channel a Stream Deck column (Solo, Mute, fader knob, press to bring UAD Console forward) over Mackie Control. Starts and restarts it in the order that works, keeps the channel map in step with UAD Console, tells Tim how to set up the Stream Deck buttons, and troubleshoots missing names, dead keys and a stuck plugin.
when_to_use: >-
  Tim says "the Stream Deck isn't working", "no channel names on the Stream Deck", "start the
  Stream Deck", "I added a channel in UAD Console", "set up the Stream Deck buttons" or "restart the
  bridge", or types /stream-deck-uad-console.
argument-hint: "[status | start | restart | stop | map | buttons]"
allowed-tools: Bash(uv run agents/console/streamdeck/sdctl.py:*)
---

# Elgato Stream Deck → UAD Console

> **Scope.** This skill runs the bridge `agents/console/streamdeck/sd_console.py` through
> `uv run agents/console/streamdeck/sdctl.py`, edits `agents/console/streamdeck/map.toml`, and
> quits and opens the Stream Deck app. Tim allows restarting the bridge and the Stream Deck app
> without asking; say what you are restarting before you do it.
>
> **Writes to UAD Console.** The live bridge changes only Mute, Solo and FaderLevel, and only when Tim
> presses or turns something. Any other write to the UA engine follows CLAUDE.md: ask Tim, show a
> dry run, read back, keep the prior state.
>
> **Never** start `sd_console.py` by hand or in a background task; use `sdctl.py start` so it logs
> to `~/Library/Logs/studio/sd_console.log`. Never stop it with `kill -9`. Ask Tim before quitting
> UA Midi Control.

```text
/stream-deck-uad-console          # status, then do what its Next: line says
/stream-deck-uad-console start    # start the bridge, then the Stream Deck app, and confirm they connect
/stream-deck-uad-console restart  # the same, after stopping the bridge
/stream-deck-uad-console stop     # stop the bridge (Ctrl-C)
/stream-deck-uad-console map      # compare the channel map with UAD Console; rewrite it if Tim agrees
/stream-deck-uad-console buttons  # tell Tim how to set up the Stream Deck buttons for the current map
```

## Current state

!`uv run agents/console/streamdeck/sdctl.py status`

## 1. Read the state

Run `uv run agents/console/streamdeck/sdctl.py status`. Its last line, `Next:`, says what to do.
Do that, then run `status` again. Done is `Next: nothing: all running and connected`, and Tim
confirms the names show and a Mute key works.

Then pick the job:

| Tim wants | Go to |
|---|---|
| It running, or it isn't working | Follow `Next:`; if it still fails, "Troubleshooting" |
| Channels changed in UAD Console (added, hidden, linked, reordered) | "Changing channels" |
| The Stream Deck buttons set up or fixed | "Setting up the buttons" |
| Anything else, or unclear | Ask Tim |

## Changing channels

1. Run `uv run agents/console/streamdeck/sdctl.py map`. It lists the channels visible in UAD Console,
   in mixer order, with each one's page, slot and Mackie address, and marks what changed.
2. Show Tim the list. Ask before writing; the map decides what every column controls.
3. Run `uv run agents/console/streamdeck/sdctl.py map --write`, then `sdctl.py restart`.
4. Tell Tim which columns moved, and their new Mackie channel (see "Setting up the buttons").

A rename needs none of this: the bridge follows UAD Console's names live. A linked stereo pair shows
UAD Console's `StereoName`.

## Setting up the buttons

Tim sets these in the Stream Deck app (profile "Console"), with the MIDI plugin's **Mackie Control**
action. Each column uses its slot's Mackie address from `sdctl.py map`: `MCU 1 ch 3` means port
`Console MCU 1`, channel 3.

| Control | Mackie Control setting |
|---|---|
| Top key | Solo, channel *n* |
| Bottom key | Mute, channel *n* |
| Knob | Rotate: Fader, channel *n*, Fader Display on; Press: Select, channel *n*; Title `#LCDU#` |
| Ports (Layout and Midi ports) | Midi Out and Midi In = `Console MCU 1` for device 1; `Console MCU 2` for device 2 |

Tell Tim that the port setting is shared by every button on a plugin device. Slots 9–16 need the
plugin's second device, set to `Console MCU 2`, or the change moves every page to MCU 2.

The bridge must be running while Tim picks the ports, or they show "[Not present!]".

## Troubleshooting

| Symptom | Cause | Do |
|---|---|---|
| Button settings stuck on "Please wait, the plugin is loading…" | The plugin hung at startup | `sdctl.py restart`. If it recurs, run `restart --monitor` and read `log` for feedback sent before "Stream Deck connected" |
| Ports show "[Not present!]" | The bridge isn't running, or started after the plugin | `sdctl.py restart` |
| Keys do nothing, `log` shows no `midi in` | The plugin isn't linked to the ports | `status`; if linked says no, have Tim re-pick the ports, then `restart` |
| `log` shows `midi in` but UAD Console doesn't change | Dry run, or the slot is hidden/inactive | `status` shows LIVE or DRY RUN; `log` says `ignored` for a hidden slot |
| A name on the Stream Deck is wrong | Map out of date, or the wrong page's device | `sdctl.py map`; check the buttons' Mackie channel and device |
| Names cut short | Mackie allows 7 characters per strip | Suggest a shorter name in UAD Console |
| The Stream Deck app comes back on another profile | It restarted | Tim picks "Console" again |

The plugin hangs if the bridge answers its Mackie connection query, or sends names, lights or
fader positions while it is starting. `sd_console.py` therefore waits for the query, never answers
it, and sends feedback 2 s later. Keep that behaviour in any edit to it.

## Recording

Record a new finding in [agents/console/README.md](../../../agents/console/README.md), with a
confidence mark and date (🧪 2026-12-09). Record a change to how Tim uses the Stream Deck in its
inventory note, `elgato-stream-deck` in `data/inventory/controllers.toml`, then run
`uv run scripts/inventory.py check`.

## What this skill loads

| What | Path | Required |
|---|---|---|
| State | `uv run agents/console/streamdeck/sdctl.py status` (output only) | yes |
| Bridge log | `uv run agents/console/streamdeck/sdctl.py log` (output only) | when troubleshooting |
| Channel map | `uv run agents/console/streamdeck/sdctl.py map` (output only) | when channels change |
| Bridge design | `agents/console/streamdeck/sd_console.py` docstring | only to change the bridge |
