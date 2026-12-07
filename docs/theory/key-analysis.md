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

## Levels

A key can describe three levels of a song, and each level needs its own answer.

- The song key is the song's home, the `key` in its song doc. The chords decide it (Tim,
  2026-12-04).
- A section can sit somewhere other than home without changing the song key: a verse on the
  relative minor, a chorus that leans on IV, a tonicization. Name what a section centres on
  only when it differs from the song key ("verse centres on Em").
- A part (a bass line, a riff, a solo) has its own centre and mode, read against the song key
  and the chords under it. In a G major song the rhythm parts are in G major, but a solo that
  circles D over the D chord is D Mixolydian. Same notes, different centre. A part's mode
  is advice-relevant: Tim plays it through the parent major or relative minor
  ([player profile](player-profile.md)).

Keep the levels apart when reporting: "song in G major; chorus leans on IV; solo in D
Mixolydian".

## Sources

Use the best source available for the song key, and say which one you used.

1. **A document that names the chords.** This means a chord chart, a lead sheet or an official
   PDF with chords over lyrics, or chord names in a Guitar Pro file. The song PDFs here are
   scanned images without text, so transcribe one to `<song>-chords.md` next to it first (see
   [The Killing Moon](../../music/one-man-band/the-killing-moon/the-killing-moon-chords.md)).
   The script reads the `.md`.
2. **A Guitar Pro or MIDI file without chord names.** The bass gives the easiest read of the
   scale, or a piano or keys part if there is one. The script reads the scale from those parts
   and infers the chords, half a bar at a time, from all the tracks to find home. When those
   parts use fewer than five notes (the Dreams bass plays only F and G), it reads the scale from
   the inferred chords instead. Check an inferred chord by ear before relying on it.
3. **Note weights over all tracks** (`key FILE --notes`) are a last resort. Solos and fills
   skew them, as in the Def Leppard example below.

To see where the sources agree, run `theory.py sources <song folder>`. It lines up the sections
of the chart, GP and MIDI files, by name and then by chords, and marks each agreement (✓) or
disagreement (✗). Report the disagreements; they are what Tim needs to check by ear.

The song doc's `key` is the answer once Tim has confirmed it, not a source. A score's key
signature is evidence (test 5), and a Guitar Pro key signature is weak evidence.

The script's verdict leans to major or relative minor. It names a mode only when a modal tonic
clearly wins the votes, and chords from outside the scale (borrowed ones) don't vote for home.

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

## Example: sources that disagree

[Bringin' On the Heartbreak](../../music/hot-fog/def-lepard-heartbreak/bringin-on-the-heartbreak-chords.md)
shows why chords come first. The note weights over all tracks read G Mixolydian, because the
bass holds G for whole bars in the chorus. The official chart (source 1) and the chords inferred
from the GP file (source 2) both read A minor. Each verse line ends B° → E7 → Am, the minor
ii–V–i, and that is the only real cadence in the song. The chorus vamps Am–F–G (i–♭VI–♭VII) and
ends on G without returning home. The chart and the GP file disagree on the pre-chorus: the
chart has Dm and B, and the GP plays D and Bm ❓.

Some Might Say shows how a long section on IV pulls a file reading off course. Its chart
says D, and Tim hears the whole song in D major except the pre-chorus (Em G D · Em C G), which is
in E minor ✅. The GP and MIDI files read G major for two reasons. The chorus and the 42-bar
outro (D–G–Em–G) have the bass leaning on G, walking G D F♯ E. And every D→G move counted as
a V–I onto G, when it is I–IV in D. Three lessons, now built into the script (2026-12-04):

- Read a section against the song key first. Against G, the bass's F♯ looked like a 7th and
  raised a false "G major or G Lydian" question. Against D, F♯ is the 3rd: every note is in
  D major and there is nothing to decide.
- The chord that starts each phrase matters more than the bass note held longest. Each
  pre-chorus line starts on Em, and the ear follows it.
- The chart (source 1) was right, as the order of sources predicts. Where a file reading
  disagrees with a chart's Key line, report both and ask.

See [the song doc](../../music/one-man-band/some-might-say/some-might-say.md#key-and-harmony).
