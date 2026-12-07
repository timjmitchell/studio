# Theory

These docs explain the music theory agents use to work out keys, written keys, modes, scale
positions and chord shapes for Tim's songs. The data is in [data/theory/](../../data/theory/README.md)
and the script that uses it is in [agents/theory/](../../agents/theory/README.md).

| Doc | What |
|---|---|
| [player-profile.md](player-profile.md) | How Tim thinks on the guitar: the rules for turning a correct analysis into advice |
| [key-analysis.md](key-analysis.md) | How to decide a key: borrowed chords, tonicization and key changes, with the Killing Moon as an example |

## Concert key and written key

A song's `key` in its song doc is the concert key, the key you hear on the record. The written
key is the key the hand plays, as if the capo were the nut and the guitar were in standard
tuning. For Car in G minor with a capo at the 3rd fret, the written key is E minor. For Mama,
I'm Coming Home, in E♭ major on a guitar tuned a half step down, it's E major. The terms come
from transposing instruments, where the concert key is what sounds and the written key is
what the player reads (Tim's choice, 2026-12-05; earlier notes said sounding key and shape key).

The written key belongs to an adaptation, because each instrument can adapt differently: a guitar
part may use a capo while the bass plays in the concert key. The song doc's draft
`adaptations` list gives each one its instrument, capo, tuning and written key (see
[the-killing-moon.md](../../music/one-man-band/the-killing-moon/the-killing-moon.md)).

## Notation view and advice view

Every theory answer has two views, and both are labeled. The notation view is what is
theoretically correct, and the script computes it. The advice view is the same thing in Tim's
terms (parent major or relative minor, the position he'd reach for, the CAGED shape), and
[player-profile.md](player-profile.md) holds its rules.

## Inputs

The script can estimate a key from a chords-over-lyrics chart (`.md`), a Guitar Pro file
(`.gp`, `.gpx`, read with [scripts/gp_read.py](../../scripts/gp_read.py)) or a MIDI file
(`.mid`). It reports the evidence (pitch-class weights, profile fit, best-fitting scale, notes
outside it, tonic votes) rather than just a verdict. When the evidence is split, apply
[key-analysis.md](key-analysis.md) and say what is uncertain.
