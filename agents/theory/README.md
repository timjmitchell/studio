# Theory agent

The theory script works out the notation view of a song or a part: concert and written keys,
modes, scale positions, voicing names, chart conversions and key estimates. It reads the data in
[data/theory/](../../data/theory/README.md). To turn its output into advice for Tim, follow
[docs/theory/player-profile.md](../../docs/theory/player-profile.md).

Status: first pass, tested 2026-12-04 on the songs below. Read-only, except `chart-transpose
--out`, which writes a new file and refuses to overwrite.

## Commands

Run from the repo root with `uv run agents/theory/theory.py <command>`. Full usage is in the
script's docstring.

| Command | What it does | Example |
|---|---|---|
| `written-key` | Concert key to written key for a capo or tuning, or back with `--from-written` | `written-key Gm --capo 3` → E minor shapes |
| `mode` | A mode's notes, degrees, note to lean on, parent major / relative minor | `mode "D mixolydian"` |
| `positions` | Scale positions as text fretboards (3NPS, 4NPS, pentatonic boxes), with every name each goes by | `positions "D mixolydian" --position 2` |
| `voicing` | Names a voicing, spells its notes, finds its CAGED shape, draws its chord box | `voicing x-10-12-12-12-10` → G, A shape at fret 10 |
| `voicings` | Lists voicings for a chord: the listed ones plus CAGED shapes up the neck | `voicings Cm --all` |
| `chart-transpose` | Rewrites a chart for another capo or tuning, keeping chords over their words | `chart-transpose car-chords.md --to-capo 3` |
| `chart-compare` | Checks that charts for different capos and tunings sound the same | the four Car charts |
| `part` | A track's notes, landing notes and mode per section, read against the section's centre (where the bass lands) and the song key | `part some-might-say.gp --section solo` |
| `sources` | Lines up a song's chart, GP and MIDI files section by section and marks where they agree or disagree (song key, chords, notes outside the key) | `sources music/one-man-band/some-might-say` |
| `key` | Estimates the song key from its chords: a chart, or chords inferred from a Guitar Pro or MIDI file | `key "some might say.mid"` |

## Tests so far

These runs were checked by hand on 2026-12-04 🧪:

- The four Car charts (no capo, capo 1, capo 3, half step down) all sound the same chords, and
  converting the no-capo chart to capo 3 reproduces Tim's capo-3 chart apart from spacing.
- The song key comes from the chords, with sources in the order set in
  [key analysis](../../docs/theory/key-analysis.md#sources). From a GP or MIDI file, the script
  infers the chords half a bar at a time and prints them as a chart.
- The Killing Moon (chart and GP), Car (all four charts) and Bringin' On the Heartbreak (chart
  and GP) read correctly: G major, G minor and A minor. The Killing Moon GP's inferred chords
  match the chart bar for bar.
- Dreams (GP) reads F Lydian over the C major scale, the usual reading of its F–G vamp.
- I'm Not Your Steppin' Stone (chart, GP5 and MIDI) reads G major from all three, but the chart
  says E and every section starts and ends on an E major chord. It's E with ♭III, ♭VI and ♭VII
  (G, C, D) borrowed, the usual rock mixture, and the script counts those as a G major scale. Its
  GP5 and MIDI are the same transcription (see the
  [Guitar Pro setup](../../data/user-notes/guitar-pro-8.md#1-files)).
- A MIDI file whose first bar is a pickup (3/8 at tick 0) was read as 4/4, which put every bar
  1.5 beats late and the inferred chords off. Fixed 2026-12-04: the file's own time signature at
  tick 0 now replaces the 4/4 default. Some Might Say's output is unchanged.
- Mama, I'm Coming Home (chart, GP5 and MIDI, half step down) reads E♭ major from the chart and
  A♭ major from the GP5 and the MIDI, which are separate transcriptions that agree on the chords.
  The verse rocks E♭–A♭ (I–IV), and the script counts each E♭→A♭ as V–I, the same trap as Some
  Might Say. The D in the bass under E♭maj7 and the E♭ that starts and ends the song say E♭.
- A chart for a tuned guitar names shapes: the script shifts its chord names by the `Tuning:`
  line. Ultimate Guitar's half-step-down charts name the sounding chords instead (Mama's PDF:
  Eb, Ab, Bb). Transcribe such a chart as written with `Tuning: E A D G B E`, then convert it
  with `chart-transpose CHART --to-capo 0 --to-tuning guitar-half-step-down` and check with
  `chart-compare` (2026-12-04). `--semitones` ignores `--to-tuning`, so use `--to-capo 0`.
- Some Might Say reads G major from its GP and MIDI files, but it is in D major (the chart
  and Tim). The bass leans on IV (G) through a long chorus and outro, and the script counts D→G
  as V–I. Trust the chart; see key analysis.

## Limits

- Open and other non-uniform tunings are refused for written keys (drop D is treated as standard).
- CAGED scale positions aren't generated yet; `positions` covers 3NPS, 4NPS and pentatonic boxes.
- The key estimate reads major or relative minor unless a modal tonic clearly wins the bass and
  first/last-chord votes. Borrowed chords and key changes are flagged, not decided: apply
  [key analysis](../../docs/theory/key-analysis.md).
- Inferred chords are a first pass: they mislabel some sus, power and slash chords.
- Rock mixture (a major I with ♭III, ♭VI and ♭VII) reads as the key a minor third up (E reads
  G major). Trust the chart's Key line and the chord that starts and ends each section.
- Guitar Pro 3–5 files are read through PyGuitarPro (`gp_read.collect_file`, `events_file`).
- `positions` can print an open position with "index finger at fret -1" (E major pentatonic
  box 1). Read it as the open position, or use the same shape at the 11th fret.
- `part` reads each section against the song key (from the song doc's `key:`, else `--key`,
  else `key`). A section that fits the key stays in it, or centres on the relative minor when most
  of its phrases start there. A section with notes outside the key gets its centre from the chord
  its phrases start on (phrases are taken as four bars). When the centre stays home, it says
  "borrowed".
- At song level, a GP or MIDI file whose bass barely plays one degree can still pick the wrong
  scale (Some Might Say's files read G for this reason). The chart's Key line and the song doc
  outrank them.
