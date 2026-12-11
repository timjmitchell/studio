---
type: song
title: "The Killing Moon"
artist: "Echo & the Bunnymen"                # original artist (the Work's credit)
project: one-man-band
version: cover
status:                           # idea | demo | arranging | tracking | mixing | done
key: G major                      # concert key; verses sit on the relative E minor, the chorus borrows Cm from G minor
tuning: [E, A, D, G, B, E]        # low → high
capo:
tempo: { chart: 124, gp: 123 }
time_signature: 4/4
adaptations:                      # draft field: one entry per way of playing it; written_key = the key the hand plays
  - id: guitar-standard
    instrument: guitar
    tuning: [E, A, D, G, B, E]
    capo:
    written_key: G major
    chart: the-killing-moon-chords.md
  - id: bass-standard
    instrument: bass
    tuning: [E, A, D, G]
    written_key: G major
logic:
  project: /Volumes/Samsung_X5/Oneman Band/Killing Moon.logicx   # 🔶 matched by name
  alternative:
  backup:                         # ❓ no copy found on RAID
---

# The Killing Moon

This is a cover of **The Killing Moon** by Echo & the Bunnymen (*Ocean Rain*, 1984), for
one-man-band.

## Files

- [the-killing-moon-chords.md](<the-killing-moon-chords.md>) is a text copy of the official
  chart, with the chart's voicings in the header.
- [the killing moon official.pdf](<the killing moon official.pdf>) is the Ultimate Guitar
  "Official" chart. It's scanned images with no text layer.
- [Echo & the Bunnymen - The Killing Moon (1).gpx](<Echo & the Bunnymen - The Killing Moon (1).gpx>)
  is a Guitar Pro 6 transcription with guitar, lead guitar, keyboard, bass and drum tracks.
  Read it with `uv run scripts/gp_read.py <file>`.
- [scaler2/](<scaler2/>) holds the Scaler 2 presets: one tab per section, with chord timings.
  `killing-moon2.aupreset` is the one to use, saved by Tim with the scale set to G major. See the
  [Scaler 2 setup](../../../data/user-notes/scaler-2.md).
- [progression.toml](<progression.toml>) holds the chords, voicings and timings per section, and
  [scaler3/](<scaler3/>) the Scaler 3 preset written from it (`.s3p` for the standalone app,
  `.aupreset` for Logic). See [agents/scaler/](../../../agents/scaler/README.md).
- [lyrics.md](<lyrics.md>) holds the lyrics. [killing-moon-lyrics.md](<killing-moon-lyrics.md>)
  is the same text with "Fate" lines.

## Key and harmony

This section is the notation view: what is theoretically correct, as a score would write it.

The song is in **G major** (one sharp) ✅, per the official chart. The GP file agrees 🔶: G is
the most-played note in the rhythm guitar (42% of note time) and the bass (40%), followed by
C and E in the bass. The GP key signature says no sharps or flats, but that is the program's
default and should be ignored.

| Section | Chords | In G major | What's going on |
|---|---|---|---|
| Intro, Solo 1 | Bm · Bm/A · G · (Em) | iii · iii⁴₂ · I · (vi) | The bass walks down B–A–G(–E). Bm/A is Bm with A in the bass, which makes it Bm7 in third inversion |
| Verse, Interlude | Em · C | vi · IV | The verse sits on the relative minor: it is i · ♭VI in E minor, so the verse sounds E Aeolian |
| Chorus, Solo 2, Outro | G · Cm | I · iv | Cm is borrowed from G minor. Its E♭ is the borrowed note, the ♭6 of G. The GP keyboard part leans on E♭ (24% of its notes) |

So the verse is E minor (Aeolian, dark) and the chorus is G major with one darker note from
the parallel minor.

The chorus reads as a borrowed iv, not a key change 🔶. Phrases resolve to G, and the GP lead
keeps G major's A, E and F♯ alongside E♭. The other reading is C minor with G as its V, since
G–Cm is also V–i and each chorus ends on Cm. For playing, the readings only disagree on F♯ vs F and A vs A♭, and the GP lead follows G major.
See [key analysis](../../../docs/theory/key-analysis.md) for the tests. A scale that covers the chorus is G major with E lowered to E♭ (G A B C D
E♭ F♯, G harmonic major) 🔶.

The pitch of the original record hasn't been measured ❓. The charts and the GP file are at
concert G, but the record might sit slightly off, as Some Might Say does. Check it against
the album audio before playing along with the record.

## Playing it

This section is the advice view: what to think about playing. Standard tuning with no capo
means the written key is the concert key, so the hand thinks in G major / E minor throughout.

- For the intro and Solo 1, the chart plays Bm as an A-shape barre at fret 2 (`x24432`),
  Bm/A as the same shape with the open A string in the bass (`x04432`), and G as an E-shape
  barre at fret 3 (`355433`). The GP rhythm guitar mostly plays just the top three or four
  strings of those shapes (`x-x-x-4-3-2`, `x-x-5-4-3-3`).
- In the verse, think E minor. The chart uses open Em (`022000`) and open C (`x32010`). The
  GP rhythm guitar plays small triads on the top three strings instead: Em as `x-x-x-4-5-3`
  (the top of the D-shape Em at fret 2) and C as `x-x-x-0-1-0` (the top of the open C shape).
- In the chorus, the hand stays at fret 3 and switches shapes: G as the E-shape barre
  (`355433`), then Cm as the A-shape minor barre (`x35543`). For lead lines, think G major and
  play E♭ instead of E over the Cm.
- The GP lead in Solo 1 (bars 61–76) uses only E minor / G major notes 🔶. Its D- and
  G-string notes (frets 7–9) sit inside E minor position 5 (3NPS, index finger at fret 7, B on
  the low E string). The melody itself runs along the B string, from open to fret 10, rather
  than staying in one position.

## Sections in the GP file

The GP file marks sections at these bars (4/4, 123 bpm): Intro 1, Verse 9, Chorus 25, Verse 35,
Chorus 51, Solo 61, Verse 77, Chorus 93. Bars 93–178 have no further section markers.
