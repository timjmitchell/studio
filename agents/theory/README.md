# Theory agent

The theory script works out the notation view of a song or a part: sounding and shape keys,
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
| `shape-key` | Sounding key to shape key for a capo or tuning, or back with `--from-shape` | `shape-key Gm --capo 3` → E minor shapes |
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
- Some Might Say reads G major from its GP and MIDI files, but it is in D major (the chart
  and Tim). The bass leans on IV (G) through a long chorus and outro, and the script counts D→G
  as V–I. Trust the chart; see key analysis.

## Limits

- Open and other non-uniform tunings are refused for shape keys (drop D is treated as standard).
- CAGED scale positions aren't generated yet; `positions` covers 3NPS, 4NPS and pentatonic boxes.
- The key estimate reads major or relative minor unless a modal tonic clearly wins the bass and
  first/last-chord votes. Borrowed chords and key changes are flagged, not decided: apply
  [key analysis](../../docs/theory/key-analysis.md).
- Inferred chords are a first pass: they mislabel some sus, power and slash chords.
- `part` reads each section against the song key (from the song doc's `key:`, else `--key`,
  else `key`). A section that fits the key stays in it, or centres on the relative minor when most
  of its phrases start there. A section with notes outside the key gets its centre from the chord
  its phrases start on (phrases are taken as four bars). When the centre stays home, it says
  "borrowed".
- At song level, a GP or MIDI file whose bass barely plays one degree can still pick the wrong
  scale (Some Might Say's files read G for this reason). The chart's Key line and the song doc
  outrank them.
