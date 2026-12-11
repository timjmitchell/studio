---
type: song
title: "(I'm Not Your) Steppin' Stone"
artist: "The Monkees"              # original artist (the Work's credit)
project: one-man-band
version: cover
status: idea                       # idea | demo | arranging | tracking | mixing | done
key:                               # to settle by ear; chart says E (see Key and harmony)
tuning: [E, A, D, G, B, E]         # low → high; standard, per the chart and the GP file
capo:
tempo: { chart: 133, gp: 132, midi: 132 }
time_signature: 4/4                # GP and MIDI open with a 3/8 pickup bar
logic:
  project: /Volumes/Samsung_X5/Oneman Band/steppin-stone-monkees/steppin-stone-monkees.logicx
  backup:                         # ❓ no copy found on RAID
---

# (I'm Not Your) Steppin' Stone

This is a cover of **(I'm Not Your) Steppin' Stone** by The Monkees, for one-man-band. Tim is
learning it from scratch (2026-12-04).

## Structure

Bars are the GP and MIDI bars, where bar 1 is a 3/8 pickup. ❓ Settle with Tim before filling in.

## Key and harmony

❓ Settle with Tim. The notation view comes first; advice follows the
[player profile](../../../docs/theory/player-profile.md).

## Files

| File | What | Notes |
|---|---|---|
| [im-not-your-steppin-stone-chords.md](im-not-your-steppin-stone-chords.md) | The official chart, transcribed 2026-12-04 | Source 1 for the key |
| [im not your steppin stone official.pdf](<im not your steppin stone official.pdf>) | Ultimate Guitar "Official" chords and lyrics (image-only PDF), Key E, 133 bpm | |
| [The Monkees - Im Not Your Steppin Stone.gp5](<The Monkees - Im Not Your Steppin Stone.gp5>) | Guitar Pro 5: Voix (melody with lyrics), Rythmique, Lead, Synthé, Basse, Percussions; markers; chord names for the intro | Read with `gp_read.py` (PyGuitarPro) |
| [im_not_your_steppin_stone.mid](im_not_your_steppin_stone.mid) | Full-band MIDI, 132 bpm, markers | An export of the GP5 (same tracks, markers and pickup), not a separate transcription. Original on `/Volumes/Samsung_X5/Oneman Band/MIDI/` |

## Notes

<!-- Dated log, newest first. -->

- 2026-12-04: Logic project made by opening the MIDI file and saving it as
  `steppin-stone-monkees` in `Oneman Band/`. It has the MIDI's tempo (132), the 3/8 pickup, the
  ten markers and six tracks on stand-in General MIDI patches. The bass region is probably
  transposed +12 ❓; the key is still C major.
