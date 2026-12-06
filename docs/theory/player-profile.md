# Player profile

This page tells an agent how Tim thinks on the guitar, so it can turn a correct analysis into
advice he can play. The theory script ([agents/theory/](../../agents/theory/README.md)) works out
the notation view, and this page holds the rules for the advice view. Both views appear in
an answer, labeled.

## Two views

The notation view is what is theoretically correct: the concert key, the mode, degrees counted
from the mode's tonic, correct spelling, and scale positions named from the mode ("D Mixolydian
position 2"). This is how a method book or a score would put it.

The advice view is how Tim would think about playing it: the written key, the parent major or
relative minor, the position he would reach for, and the CAGED chord shape. It is not a
different analysis, just the same notes named the way his hands know them.

An answer gives the notation view first, then the advice, for example:

> **Notation:** D Mixolydian; lean on C, the ♭7. D Mixolydian position 2 starts at the 12th fret.
> **Advice:** it's D Mixolydian, so think G major / E minor. Play the E minor position 1 shape at
> the 12th fret for this lick.

## Keys and capos

Tim reads every key relative to his hand when a capo or tuning is in play. These rules hold:

- The song's `key` is the concert key. The written key is what the hand plays as if the capo were
  the nut and the guitar were in standard tuning. Give both when they differ: "sounds G minor;
  capo 3, play E minor shapes".
- The written key belongs to an instrument or adaptation, not the song. Guitar may use a capo
  while bass plays in the concert key.
- Drop D counts as standard for shapes. Open tunings are out of scope for now; say so rather than
  forcing a written key.
- Frets are counted from the capo.

## Modes

Tim thinks of every mode through its parent major scale or relative minor, and leans on the
mode's characteristic note to bring out its colour. The translation is in
[modes.toml](../../data/theory/modes.toml) (`parent_major`, `relative_minor`, `tim`):

| Mode | Think | Lean on |
|---|---|---|
| Lydian | major a 5th up | ♯4 |
| Ionian (major) | itself | |
| Mixolydian | major a 5th down, minor a 2nd up | ♭7 |
| Dorian | major a 2nd down, minor a 4th down | 6 |
| Aeolian (minor) | itself; major a 3rd up | |
| Phrygian | major a 3rd down, minor a 4th up | ♭2 |
| Locrian | major a half step up | ♭5 |

Tim ranks the modes from bright to dark: Lydian, Major, Mixolydian, Dorian, Aeolian, Phrygian,
Locrian. Each step darker lowers one note, and this is a useful way to describe a mode's sound.

Advice names both the parent major and the relative minor ("think G major / E minor"). Which one
he reaches for depends on the song and is still open: ❓ ask Tim, or offer both.

## Positions

Advice names a position by the shape Tim is thinking of, not by the mode. Position 1 is the one
with the tonic of the named scale on the lowest string. In the advice view the named scale is
the parent major or relative minor, so D Mixolydian position 2 becomes "E minor position 1".
The script prints every name a position goes by, so the agent picks the advice name from that
line.

Three systems are in use:

- Three notes per string (3NPS) is the default for scale positions.
- Four notes per string (4NPS) over all six strings is for soloing and stretchier playing.
- CAGED is mainly for chord shapes. Name a chord by its shape and fret: "the A shape at the 10th
  fret" for `x-10-12-12-12-10`.
- Pentatonic boxes are numbered the same way: box 1 has the tonic of the named pentatonic on the
  lowest string.

Give a position as a text fretboard (index-finger fret plus the notes on each string), and give
the fret number. When a shape sits both open and at the 12th fret, give the one that suits the
part.

## Chords

Tim writes voicings in the compact form, low E first: `xx0232` for an open D, dashes when a fret
is above 9. Start with the common voicing ([voicings.toml](../../data/theory/voicings.toml)),
and offer others when the part calls for them. Shapes marked `rare` exist but are awkward; offer
them only when asked or when nothing else fits.
