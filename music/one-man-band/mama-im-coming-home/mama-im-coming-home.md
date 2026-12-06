---
type: song
title: "Mama, I'm Coming Home"
artist: "Ozzy Osbourne"            # original artist (the Work's credit)
project: one-man-band
version: cover
status: idea                       # idea | demo | arranging | tracking | mixing | done
key: Eb major                      # concert key (Tim, 2026-12-05); the GP5 and MIDI read Ab, the I–IV trap
tuning: [Eb, Ab, Db, Gb, Bb, Eb]   # low → high; half step down, per the chart, the GP file and the MIDI's lowest notes
capo:
tempo: { chart: 144, gp: 72, midi: 72 }   # the chart counts double time
time_signature: 4/4                # one 2/4 bar (MIDI bar 62)
adaptations:                       # draft field: one entry per way of playing it
  - id: guitar-half-step-down
    instrument: guitar
    tuning: [Eb, Ab, Db, Gb, Bb, Eb]
    capo:
    written_key: E major
    chart: mama-im-coming-home-chords.md
  - id: bass-half-step-down
    instrument: bass
    tuning: [Eb, Ab, Db, Gb]
    written_key: E major
logic:
  project:
---

# Mama, I'm Coming Home

This is a cover of **Mama, I'm Coming Home** by Ozzy Osbourne, for one-man-band. Tim is learning
it from scratch (2026-12-04).

## Structure

The song has 73 bars in the MIDI file, which is the timeline the Logic session uses (72 bpm,
with one 2/4 bar at 62). The MIDI and the GP5 run bar for bar up to bar 44. The MIDI's solo
then goes round twice, as the chart does, and the GP5's only once, so from the solo on the GP5
is 2 bars behind. Section names are Tim's (2026-12-05); chords are concert pitch.

| Section | Bars (Logic / MIDI) | GP5 bars | Chords | Lyric |
|---|---|---|---|---|
| Intro | 1–5 | 1–5 | E♭ · then the walk twice (see below) | |
| Verse 1 | 6–13 | 6–13 | the walk · A♭sus2 · the mini walk, twice | "Times have changed" |
| Pre-Chorus 1 | 14–17 | 14–17 | Cm A♭ · E♭ · Cm A♭ · B♭ | "You took me in" |
| Verse 2 | 18–25 | 18–25 | as Verse 1 | "You made me cry" |
| Pre-Chorus 2 | 26–29 | 26–29 | as Pre-Chorus 1 | "Selfish love" |
| Bridge | 30–35 | 30–35 | A♭ · E♭ · A♭ · E♭ · A♭ B♭ · E♭ | "I've seen your face" |
| Chorus | 36–40 | 36–40 | A♭ B♭ · C♭ D♭ · E♭ · C♭ D♭ · B♭ | "Mama, Mama, I'm coming home" |
| Interlude | 41–44 | 41–44 | G♭ · A♭ · E♭ · B♭ (❓ G♭ or E♭m7/G♭) | |
| Solo | 45–51 | 45–49 | A♭ · E♭, twice · A♭ B♭ · … · B♭ | |
| Pre-Chorus 3 | 52–55 | 50–53 | as Pre-Chorus 1 | "You took me in" |
| Bridge | 56–62 | 54–60 | as the first Bridge, plus A♭ in the 2/4 bar 62 | "I've seen your face" |
| Chorus | 63–70 | 61–68 | A♭ B♭ · then C♭ D♭ · E♭ three times | "Mama, Mama, I'm coming home" |
| Outro | 71–73 | 69–71 | the walk once, ending on E♭ | |

The GP5 names its sections Intro, Verse, Pre-Chorus, Verse, Chorus (from 26), Solo, Chorus and
Outro (from 61), which don't match the song's form after bar 26. The MIDI's four markers are
unnamed (bars 6, 14, 18, 26).

## Key and harmony

This section is the notation view. The song is in **E♭ major** ✅ (the chart, confirmed by Tim
2026-12-05). The GP5 and the MIDI read A♭ major because the verse rocks E♭–A♭ (I–IV) and the
script counts each E♭→A♭ as V–I; the song starts and ends on E♭.

The intro, verse and outro hang on a bass walk down the E♭ major scale, one note a beat, with
slash chords on top (Tim, 2026-12-05; the MIDI bass matches). The walk is
E♭ · E♭/D · Cm · E♭/B♭ · A♭ · E♭/G · Fm · E♭, then a bar of A♭sus2, then the mini walk
E♭ · E♭/D · Cm · E♭/B♭. In the written key that's E · E/D♯ · C♯m · E/B · A · E/G♯ · F♯m · E,
Asus, E · E/D♯ · C♯m · E/B. The outro plays the walk once and lands on E♭ (bar 72).

| Section | Chords | In E♭ major | What's going on |
|---|---|---|---|
| Intro, Verse, Outro | E♭ · E♭/D · Cm · E♭/B♭ · A♭ · E♭/G · Fm · A♭sus2 | I · I/7 · vi · I/5 · IV · I/3 · ii · IVsus2 | The bass walks down the scale an octave; the I chord over D, B♭ and G keeps E♭ ringing above it |
| Pre-Chorus | Cm · A♭ · E♭ · B♭ | vi · IV · I · V | It ends on B♭, the V, setting up the next part |
| Bridge | A♭ · E♭ · B♭ | IV · I · V | Plain I–IV–V |
| Chorus | A♭ · B♭ · C♭ · D♭ · E♭ | IV · V · ♭VI · ♭VII · I | C♭ and D♭ are borrowed from E♭ minor: the rock ♭VI–♭VII–I climb into "I'm coming home". The chart writes C♭ as B |
| Interlude | G♭ · A♭ · E♭ · B♭ | ♭III · IV · I · V | G♭ is borrowed from E♭ minor too (❓ whether it's G♭ major or E♭m7/G♭) |
| Solo | A♭ · E♭ · B♭ | IV · I · V | |

So the song is E♭ major with mixture from the parallel minor in the chorus and interlude:
G♭, C♭ and D♭ (♭3, ♭6, ♭7).

## Playing it

This section is the advice view. The guitar and bass are tuned a half step down, so the written
key is **E major**: the hand plays E shapes and it sounds E♭.

- The chart's shapes are E, A, B and C♯m (I, IV, V, vi of E), with voicings E `022100`,
  A `x02220`, B `x24442`, C `x32010` and D `xx0232` from the chart's diagrams.
- The verse walk is E `022100` · E/D♯ `xx1100` · C♯m `x46654` · E/B `x22100` · A `x02220` ·
  E/G♯ `4x2100` · F♯m `244222` · E, then Asus2 `x02200`. These are standard shapes, not from
  the chart; check them against the record.
- In the chorus, "Mama, I'm coming home" is the C–D–E climb (♭VI–♭VII–I of E). Think E major,
  and use E minor pentatonic notes (G, C, D) over the C and D.
- The interlude's G shape is the ♭III of E, the same borrowed colour.
- For the solo (A–E–B shapes), think E major; E major pentatonic position 1 sits at the open
  position (or at the 12th fret).

❓ These are still to hear on the record:

1. Is the interlude G♭ major or E♭m7/G♭?

The verse walk is settled (Tim, 2026-12-05): see the walk above. The intro ends on the walk's
E♭ (the MIDI bass walks A♭–G–F–E♭ in bar 5).

## Files

| File | What | Notes |
|---|---|---|
| [progression.toml](progression.toml) | Chords and timings for Scaler 3, bar for bar on the Logic timeline (concert names, half-step-down shapes) | Written to `Mama Im Coming Home.s3p` / `.aupreset` with `agents/scaler/scaler3.py` |
| [mama-im-coming-home-chords.md](mama-im-coming-home-chords.md) | The official chart, transcribed 2026-12-04, with chords as half-step-down shapes | Source 1 for the key. The PDF names the sounding chords; `chart-compare` confirms that both sound the same |
| [mama im coming home official.pdf](<mama im coming home official.pdf>) | Ultimate Guitar "Official" chords and lyrics (image-only PDF): tuning Eb Ab Db Gb Bb Eb, Key Eb, 144 bpm | |
| [Ozzy Osbourne - Mama Im Coming Home (ver 4 by drpanky).gp5](<Ozzy Osbourne - Mama Im Coming Home (ver 4 by drpanky).gp5>) | Guitar Pro 5: Zack Wylde, Zack Wylde lead, Robert Trujillo (bass), Randy Castillo (drums), 12 strings, Choirs; eight section markers; 72 bpm | Read with `gp_read.py` (PyGuitarPro) |
| [mama im coming home.mid](<mama im coming home.mid>) | Full-band MIDI (SUPMIDI ©2014), 72 bpm, four unnamed markers | A separate transcription from the GP5 (different tracks and length), so it counts as a second opinion. Original on `/Volumes/Samsung_X5/Oneman Band/MIDI/` |

## Notes

<!-- Dated log, newest first. -->

- 2026-12-05: Sections MIDI file tested (one track per section, plus named markers): Logic
  opens it as one named region per section. In the scratch project the 13 regions sit muted on a
  Scaler 3 track with the `Mama Im Coming Home` preset, markers were made from them (names and
  lengths), and the key is E♭ major.
- 2026-12-05: Verse walk set by Tim (one slash chord a beat, Asus, mini walk ending on E/B) and
  checked against the MIDI bass. progression.toml updated; Scaler preset written as "Mama Im
  Coming Home walk" (the first preset is kept, since `scaler3.py` never overwrites).
- 2026-12-05: Key settled as E♭ major (written key E). Structure mapped across the MIDI, GP5
  and chart; section names chosen by Tim (Pre-Chorus for the 4-bar Cm–A♭–E♭–B♭ part, Bridge +
  Chorus as the chart splits them). The MIDI and the chart repeat the solo; the GP5 doesn't.
- 2026-12-04: Folder made; chart transcribed; `theory.py sources`, `key` and `part` run. The GP5
  and the MIDI agree on the chords but read A♭ major, the I–IV trap (each E♭→A♭ counts as V–I).
