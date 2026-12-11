---
type: song
title: "Car"
artist: "Built to Spill"                # original artist (the Work's credit)
project: one-man-band
version: cover
status:                           # idea | demo | arranging | tracking | mixing | done
key: G minor                      # concert key; all charts say Gm, but car-tab.md's plain triads read as Bb major (see below)
tuning: [E, A, D, G, B, E]        # low → high
capo:
tempo:
time_signature:
adaptations:                      # draft field: one entry per way of playing it; written_key = the key the hand plays
  - id: guitar-standard
    instrument: guitar
    tuning: [E, A, D, G, B, E]
    capo:
    written_key: G minor
    chart: car-chords.md
  - id: guitar-capo1
    instrument: guitar
    tuning: [E, A, D, G, B, E]
    capo: 1
    written_key: F# minor
    chart: car-capo1.md
  - id: guitar-capo3
    instrument: guitar
    tuning: [E, A, D, G, B, E]
    capo: 3
    written_key: E minor
    chart: car-capo3.md
  - id: guitar-half-step-down
    instrument: guitar
    tuning: [Eb, Ab, Db, Gb, Bb, Eb]
    capo:
    written_key: G# minor
    chart: car-halfstepdown.md
  - id: scaler                    # Scaler 3 in Logic, for piano and other instruments (Tim, 2026-12-06)
    instrument: keys
    written_key: G minor          # concert key; Semi at 0, instruments not transposed
    chart: progression.toml       # preset "Car"; "Car capo 1" (F# minor, 2026-12-05) is retired
  - id: ezkeys-rhodes-capo1       # EZkeys 2, Rhodes 1, Transpose +1 (Tim, 2026-12-05)
    instrument: keys
    capo: 1
    written_key: F# minor
    chart: progression.toml       # preset "Car Rhodes chords"; car-capo1-chords.mid for drag-in
logic:
  project: /Volumes/Samsung_X5/Oneman Band/Car-built-to-spill/Car-built-to-spill.logicx
  alternative:
  backup:                         # ❓ no copy found on RAID
---

# Car

This is a cover of **Car** by Built to Spill, for one-man-band. There are several charts: standard, capo 1, capo 3, half-step down, and a second standard chart transcribed from an Ultimate Guitar tab.

## Files

- [car-chords.md](<car-chords.md>) is the standard chart (no capo), with the verse riff and a solo box.
- [car-capo1.md](<car-capo1.md>), [car-capo3.md](<car-capo3.md>) and [car-halfstepdown.md](<car-halfstepdown.md>) are the same chart for capo 1, capo 3 and a half-step-down guitar.
- [car-tab.md](<car-tab.md>) is a text copy of both PDFs below: chords, lyrics, the opening and breakdown riffs, the chorus solo and the 2:14 solo.
- [car tab.pdf](<car tab.pdf>) is an Ultimate Guitar tab by Jeff McCall, in standard tuning with no capo. It's scanned images with no text layer.
- [car solo tab.pdf](<car solo tab.pdf>) is an Ultimate Guitar tab of the solo that starts at 2:14, a single-note line on the low strings. It's also images only.
- [lyrics.md](<lyrics.md>) has the lyrics.
- [progression.toml](<progression.toml>) holds the chords, durations and voicings for Scaler and
  EZkeys. Its Scaler presets
  are `Car.aupreset` (Logic) and `Car.s3p` (standalone), in concert G minor, rewritten
  2026-12-06 with `agents/scaler/scaler3.py`. Tim keeps Scaler in the concert key and doesn't
  transpose the instruments, so `Car capo 1` (F# minor, 2026-12-05) is retired. The Main Track
  has the whole song with real durations (59 bars, see Structure), starting at bar 11 to match
  the Logic project (`start_bar` in the progression). At 1 beat per lane chord, the
  Chorus, Interlude, Pre-Chorus, Chorus 2 and Outro lanes play each section's 2-bar loop; the
  6-bar verse phrase doesn't fit 8 slots, so the Verse lanes list its chords once.
- [car-capo1-chords.mid](<car-capo1-chords.mid>) is the same song as block chords in F# minor,
  for EZkeys 2 with Rhodes 1 transposed up 1 semitone: drag it onto the Song Track. Written with
  `agents/ezkeys/ezkeys.py mid --capo 1` (2026-12-05).
- `Car Rhodes chords` is the EZkeys 2 version: Soul Roads One (Rhodes 1), Semitone +1, and the
  song as a chord shell for grooves, in F# minor so it sounds in G minor. It's an AU preset
  (Logic: plugin header → preset menu) and `~/Music/EZkeys 2/Car Rhodes chords.ezk2p` (File →
  Load Project), written 2026-12-05 from Tim's preset `Car-built-to-spill` with
  `agents/ezkeys/ezkeys.py write --capo 1`.
- The Logic project is `/Volumes/Samsung_X5/Oneman Band/Car-built-to-spill/Car-built-to-spill.logicx`,
  with Scaler 3 on the Song track. Tim's tempo map follows the record, and the song's bar 1 is at
  Logic bar 11. `car-sections.mid` (written with `scripts/sections_mid.py --capo 1`, so its
  chords are in the capo 1 written key) was imported there on 2026-12-06. Its 8 section regions
  are on the Song track, and the markers were made from them: Verse 1 at bar 11, Chorus 23,
  Interlude 31, Verse 2 39, Pre-Chorus 45, Chorus 2 53, Outro 61, End 69.
- The [Ultimate Guitar Official tab](https://tabs.ultimate-guitar.com/tab/built-to-spill/car-official-4838558)
  is the full arrangement (standard tuning, no capo, Gm, with lyrics). It plays only in UG's
  player and can't be downloaded, so it's the reference for checking by eye and ear.

## Structure

The structure and durations were read bar by bar from the Official tab's chord shapes on
2026-12-05 🔶 (it names no chords). It's 59 bars of 4/4, and chords change on the half bar.
[progression.toml](<progression.toml>) holds every chord and its length.

| Bars | Section | Tempo (tab) | Chords, beats each |
|---|---|---|---|
| 1–12 | Verse 1 | 67 | Bb5/F 2, F 2 · Gm 4 · Eb/G 2, Gm 2 · F 4 · Cm/G 2, F 2 · Gm 4, twice |
| 13–20 | Chorus | 78 | Bb5/F 2, F 2 · Gm 2, Eb/G 2, three times · Bb5/F 2, F 2 · Eb5 4 |
| 21–28 | Interlude | 86 | a single-note riff from G to Bb; the chart's Gm 2, Bb 2 in each bar |
| 29–34 | Verse 2 | 86 | the verse phrase once, as barre chords: Bb5, F, Gm, Eb5, Gm, F, Cm, F, Gm |
| 35–42 | Pre-Chorus | 86 | F 2, Gm 2 · Cm 2, Eb 2, four times |
| 43–50 | Chorus 2 | 87 | Bb5 2, F 2 · Gm 2, Eb5 2, twice · Bb5 2, F 2 · Eb5 4, twice |
| 51–58 | Outro | 87 | Bb5 2, F 2 · Eb5 4, four times |
| 59 | End | 87 | one low Bb |

From Verse 2 on, the tab plays barre chords: Bb5 `x133xx`, F `1332xx` (`13321x` in the
Pre-Chorus), Gm `3553xx` or `355333`, Eb5 `x688xx` (no 3rd), Cm `x3554x`, and in the Pre-Chorus a
full Eb `x6888x`. The first Chorus plays the verse shapes with the G string added (`1133xx`,
`1032xx`, `3100xx`, `3110xx`) and ends on Eb5. This settles the second verse: it's the same
phrase as the first, so car-chords.md's `Bb Bb/A` and car-tab.md's `Eb Bb F F` are both off.

## Voicings

The verse chords are played low on the neck as close voicings, and that's what gives the song its
sound (Tim, 2026-12-05). Every shape sits on the bottom three strings between F2 and Eb3, and
most of them put the 5th or the 3rd in the bass instead of the root. Each inversion is named by
the chord tone in the bass: root position (root), 1st inversion (3rd) or 2nd inversion (5th). The
notation view is from `theory.py voicing`.

| Chart | Frets (low E first) | Notes | Bass | Inversion | Source |
|---|---|---|---|---|---|
| Bb5/F | `113xxx` | F2 Bb2 F3 | 5th | Bb in 2nd inversion, no 3rd (Tim hears Bbmaj/F) | Tim ✅ |
| F | `103xxx` | F2 A2 F3 | root | F in root position, no 5th | Tim ✅ |
| Gm | `310xxx` | G2 Bb2 D3 | root | Gm in root position | Tim ✅ |
| Eb/G | `311xxx` | G2 Bb2 Eb3 | 3rd | Eb in 1st inversion | Tim ✅ |
| Cm/G | `331xxx` | G2 C3 Eb3 | 5th | Cm in 2nd inversion | Tim ✅ |

Tim hears the second chord as Bbmaj7. Its notes (F A F) are also Bbmaj7 without its root and
3rd, over the Bb still ringing from the first chord: Bbmaj7/F, a 2nd inversion.

The bass line these shapes make is F F G G G under Bb F Gm Eb Cm: the bass stays on F and G while
the chords change above it. That pedal is why the slash-chord charts read as G minor and the plain
triads in car-tab.md read as Bb major. The chorus shapes aren't captured yet ❓.

## Notes

Before the Official tab was read, the two chord sources disagreed in places (2026-12-05). The standard chart uses slash chords that
keep G or F in the bass (Bb5/F, Eb/G, Cm/G), and car-tab.md uses plain triads (Bb, Eb, Cm). The
theory script reads the slash-chord charts as G minor and car-tab.md as Bb major. Both are the
same scale. The voicings above settle it: the bass sits on F and G, so the song is in G minor. The second verse
also differs: car-tab.md has `Eb Bb F F` and car-chords.md has `Eb Gm F`.

Both solos use the whole G natural minor scale (Bb major shapes), not just the pentatonic 🔶.

Three lyrics were corrected from the tab on 2026-12-05 🔶: "turn to backs of heads", "what you
showed" and "break its owner". Check them against the record ❓.
