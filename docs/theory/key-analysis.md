# Key analysis

This doc tells an agent how to decide what key a song or section is in, and how to tell a
borrowed chord from a brief tonicization and from a real key change. It belongs to the
notation view: what a score would say, before any advice about shapes or positions.

## Terms

- The **key** of a passage is its tonal home: the chord and note that phrases resolve to, plus
  the scale most of the notes come from. Write it as tonic plus mode: "G major", "E minor".
- A **borrowed chord** (modal mixture) is a chord taken from the parallel key, the key with
  the same tonic and the other mode. In G major, Cm (iv), E♭ (♭VI), F (♭VII) and B♭ (♭III)
  are borrowed from G minor. The home stays where it was, and usually one note changes.
- A **tonicization** is a brief stop on another chord, set up by its own dominant (A7 → D in
  C major). It lasts a bar or two and the home doesn't move.
- A **modulation** (key change) moves the home. After it, phrases resolve to the new tonic and
  the notes come from the new key's scale.
- The **relative** key shares a key signature (G major and E minor). The **parallel** key
  shares a tonic (G major and G minor). A section that sits on the relative minor, as a verse
  on Em–C in a G major song does, is often still described as the same key; say which chord it
  centres on.

## Tests

Apply these tests in order, and report which ones point which way. No single test decides it.

1. **Where is home?** Look at the chord each phrase ends on and the chord each section starts
   and ends on. Fades and turnarounds into the next section count less than phrase endings.
2. **What scale do the other parts use?** Count the pitch classes in the melody, lead and keys
   over the passage (`uv run scripts/gp_read.py <file> --track <name>`). A borrowed chord
   changes one or two notes and keeps the rest of the old scale. A modulation brings in the new
   key's whole scale.
3. **How much changes, and for how long?** One chord from the parallel key inside an otherwise
   unchanged progression is a borrowed chord. Several new chords with a cadence, held for a
   section, is a modulation. A two-bar stop prepared by its own dominant is a tonicization.
4. **Is there a dominant for the new key?** V–i or V7–I into the new tonic supports a key
   change. Watch for progressions that read both ways: I–iv in one key is V–i in another
   (G–Cm is I–iv in G major and V–i in C minor).
5. **What do the chart and the file say?** A key signature change in a score is good
   evidence. A Guitar Pro key signature is weak evidence, because tabbers often leave it at the
   default (no sharps or flats). A chart's "Key:" line names one key for the whole song.

## How to report

Give the reading the tests favour, the confidence mark (🔶 when the tests disagree), and the
alternative reading if any test points to it. Then say what changes in practice: which notes
the two readings disagree on. If they agree on everything that matters for playing, say so.
The ear decides close cases; give Tim a concrete listening question.

## Worked example

The chorus of [The Killing Moon](../../music/one-man-band/the-killing-moon/the-killing-moon.md)
alternates G and Cm in a G major song.

| Test | Evidence | Points to |
|---|---|---|
| Home | The chorus starts on G ("Fate") and each line resolves to G | G major, Cm borrowed |
| Scale of other parts | The GP lead plays A, E, F♯ and B with E♭; no A♭ and almost no F | G major, Cm borrowed |
| How much changes | Only C becomes Cm | Cm borrowed |
| Dominant | G–Cm also reads as V–i in C minor, and each chorus ends on Cm | C minor |

The reading is G major with a borrowed iv 🔶. The C minor reading would change F♯ to F and A to
A♭; the GP lead uses F♯ and A, so it follows the G major reading. For playing, both readings
agree on the chord tones and on E♭ over Cm; they only disagree on F♯ vs F and A vs A♭. The listening question
is whether "Fate" on G sounds like arriving home or like a question waiting for Cm.
