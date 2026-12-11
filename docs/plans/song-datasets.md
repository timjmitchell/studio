# Song datasets

> This is phase 4 of the [docs-to-infrastructure plans](docs-to-infrastructure.md). It was
> revised on 2026-12-10 after Tim answered phase 0's questions. It depends on
> [foundations.md](foundations.md), and it uses the Logic, SD3 and Guitar Pro 8 catalogs and user
> notes from [grounded-capture.md](grounded-capture.md).

[Song-model](../ontology/song-model.md) proposes a song dataset for each song folder:

- a descriptor, `dataset.toml`;
- a lead sheet.

Song-model also proposed a lineage log. Tim retired it on 2026-12-10: runs write observability
records, and writes outside the repo get PROV-O records, as
[foundations.md](foundations.md) sets out. It also proposes writers that take the lead sheet instead of `progression.toml`. This phase builds
those in three steps, on the song pilot only:

- **Car** has a progression file, charts, PDFs and a Logic Session.
- **Mama, I'm Coming Home** has a progression file, two GP files, a MIDI file, a 2/4 bar and a
  tempo disagreement.
- **`music/club-business/carry-on/`** has only a song doc, with `logic:` and `luna:` paths.

## 1. What the check found

These findings from 2026-12-10 shape the steps below:

- **Progression files.** Only Car, The Killing Moon and Mama have `progression.toml`. Killing
  Moon has no `timeline`, and its GP file runs 178 bars.
- **Folder count.** There are 67 song folders, not 69. Six have no song doc, and 34 have only a
  song doc.
- **`scaler3.py`.** `load_spec` returns `(spec, sections, timeline)` and doesn't read
  `start_bar` or `scale`; `cmd_write` does. No writer writes `chordDuration`.
- **`ezkeys.py`** ignores `start_bar`.
- **`sections_mid.py`** still writes chord notes into the section regions, and hard-codes 4/4.
- **`theory.py`** takes charts, GP and MIDI, but no structured input. `infer_chords` is a
  function, not a command.
- **Song docs.** Car's `tempo` and `time_signature` are empty, and Mama has no Voicings table.
- **The repo has no tests.** Every writer change is proven by comparing its output with a baseline
  captured beforehand.

## 2. Step A: dataset-check

Step A needs no lead-sheet decisions, so it can start as soon as phase 0 is done.

### 2.1 Descriptor

The descriptor follows [song-model §4.7](../ontology/song-model.md#47-the-descriptor), with
`purpose` in place of `role` under the default for [Q45]. The schema lives in
`agents/song/README.md` while it settles.

```toml
[[file]]
path = "car-chords.md"            # or url = "…"
purpose = "chart"
status = "present"                # present | wanted | missing | external | not-needed | retired
format = "chords-md"              # or schema = "leadsheet"
layers = ["harmony", "words"]
adaptation = "guitar-standard"
issues = ["Verse 2 disagrees with the Official tab"]

[[file]]
path = "/Volumes/Samsung_X5/Oneman Band/Car-built-to-spill/Car-built-to-spill.logicx"
purpose = "session"
status = "external"
device = "logic-pro"
song_bar_1 = 11

[[adaptation]]                    # moved from the song doc's frontmatter in step C
[[part]]
[coverage]                        # one line per layer
[[question]]                      # id, about, text, status, decided
```

### 2.2 Script

The script lives in `agents/song/`, the default for [Q24]. That folder holds `dataset.py`, a
module that loads and validates a descriptor, and `song.py`, the command line.

`uv run agents/song/song.py check FOLDER` compares the folder with its descriptor. It reports:

- files in the folder that aren't listed, and listed files that aren't there;
- external paths it can't reach, such as a path on an unmounted drive;
- generated files older than what they were derived from;
- `wanted` files, open questions and issues.

It stays quiet about anything the descriptor has settled. For example, a file whose status is
`not-needed` or `retired` raises nothing. It prints one line per finding and ends
with a `Next:` line. With no descriptor, it says so and suggests `draft`.

`uv run agents/song/song.py draft FOLDER` prints a draft descriptor to stdout and writes nothing.
To build the draft, it:

- lists the folder and the external paths named in the frontmatter (`logic:`, `luna:`, `drive:`);
- classifies each file with `gp_read.py`, `midi_dump.py` and the scanning in `theory.py sources`;
- finds image-only PDFs, which have no text layer, with `pypdf`;
- marks a MIDI file whose track names and markers match a GP file as `same_as`.

### 2.3 Skill

`dataset-check` is a thin skill, and Tim checks each step. Its name is [Q40]. It follows
[skill-authoring.md](../skill-authoring.md).

1. Run `uv run agents/song/song.py check FOLDER`.
2. If there is no descriptor, run `uv run agents/song/song.py draft FOLDER`.
3. Judge what the script can't: each file's purpose, the coverage per layer, and the issues.
4. Write `dataset.toml` on a worktree branch. Each judgement is a recommendation in the
   observability record.
5. Report to Tim, and open the pull request.
6. Run the run review, and write the observability record.

The skill reads external paths but never writes them. It overwrites a file only when it says so
in the diff.

### 2.4 Check on real data

- For Car, the descriptor lists all 12 files, the Logic project as `external`, the retired
  `Car capo 1.s3p`, and questions car-q1 to car-q3. `check` flags `car-sections.mid`, which was
  written at capo 1, and the Verse 2 chart conflict.
- For Mama, both GP files ("ver 4 by drpanky") are flagged as possible `same_as`. The descriptor
  records the tempo disagreement, 144 in the chart against 72 in GP and MIDI, as an issue.
- For carry-on, `check` reports the Sessions as `external`, reachable when the drive is mounted,
  and every layer as missing.

## 3. Step B: lead sheet and loader

Step B starts after Tim answers [Q18], [Q19], [Q23] and [Q24].

The lead sheet follows [song-model §4.6](../ontology/song-model.md#46-example):

- `meter`, and a `structure` of section occurrences;
- `[section.<id>]` tables with `kind`, `tempo` and `chords`, written as bar strings;
- voicings per part, written as `{notes, shape}`.

Its spec goes in `docs/theory/leadsheet.md`.

`agents/song/leadsheet.py` is the shared loader. It:

- parses the lead sheet and the song doc's `key`;
- expands repeats;
- counts song bars with the meter;
- spells shapes into pitches.

It exposes the sections, the song structure, the chords in song time, and each Session's beat
offset from `song_bar_1`. It reuses `data/theory/` and the chord and shape functions in `theory.py`,
loaded by path, instead of adding its own.

Car and Mama are converted from `progression.toml`:

- `start_bar` moves to the Session entry as `song_bar_1`, and `lane_beats` is dropped.
- Lane lists that differ from the derived rule ([Q28]) move to the Scaler preset's entry.

`uv run agents/song/song.py compare-progression FOLDER` expands both files and must show them equal
chord by chord. `song.py check` then gains the lead-sheet checks from
[song-model §4.5](../ontology/song-model.md#45-how-the-records-stay-consistent).

## 4. Step C: the writers

`scaler3.py`, `ezkeys.py` and `sections_mid.py` move onto the loader.

1. Before any edit, run each writer's `--dry-run` from `progression.toml` and save its `dump` to
   the scratchpad as the baseline.
2. After the edit, each `dump` must match its baseline, except for three intended fixes:
   - the Scaler writer writes `chordDuration`;
   - `sections_mid.py` writes empty section regions, with markers only;
   - `ezkeys.py` reads its transpose from the template and places the song at `song_bar_1`.
3. Every writer refuses a meter change it can't place, as Mama's 2/4 bar would require, and says
   so in its translation report.
4. External presets follow the five-step write rule in the
   [index](docs-to-infrastructure.md#3-rules-every-plan-follows). Each write gets a PROV-O record.

The Scaler writer waits on one test ([Q30]): which Chord Duration Scaler plays after loading a
preset. The agent writes a test copy of the `Car` preset with a distinctive `chordDuration`, and
Tim loads it in Scaler and reads the value back.

`progression.toml` and `scaler3.load_spec` are retired once the outputs match. The Killing Moon
and the other song folders follow only after Tim has read the run reviews.

## 5. Docs that shrink

- Song-model §4.7 and §4.8 become rationale and links. §6.1 retires.
- Song-model §3.1, §4.3 to §4.6 and §5.1 to §5.4 shrink to rationale after step C.
- The Progression TOML section of [agents/scaler/README.md](../../agents/scaler/README.md) is
  removed, and the EZkeys README and the `sections_mid.py` docstring are updated.
- The song docs for Car and Mama change four ways:
  - their frontmatter is cut to title, artist, project, status and key ([Q21]);
  - adaptations move to `dataset.toml`;
  - the Files sections are replaced by the descriptor;
  - the Structure and Voicings tables point to the lead sheet.
- [music/README.md](../../music/README.md) gets a sentence on `dataset.toml` once Tim accepts the
  schema, and its PDF rule is corrected to match the repo.

## 6. Blocking questions

| Question | Step | Default | If Tim picks differently |
|---|---|---|---|
| **[Q45]** What is the descriptor's `role` field called? | A | `purpose` | One field is renamed in the schema and the script |
| **[Q38]** Are files outside the folder listed? | A | Yes, as `external` | `check` stops looking outside the folder |
| **[Q40]** What is the skill called, and does it cover more than songs? | A | `dataset-check`, songs first | A rename, or `dataset.py` accepts any folder with a descriptor |
| **[Q36]** Where do the Work's record and each version's lead sheet live? | A, B | One dataset per Project folder | The descriptor gets a link to the dataset that holds the Work |
| **[Q18]** What is the lead sheet called? | B | `leadsheet.toml` | A file and spec name |
| **[Q19]** Are voicings stored as pitches or as shapes? | B | Pitches with the shape alongside | The loader spells pitches through the adaptation every time |
| **[Q23]** Are chords written as bar strings or `chord:beats`? | B | Bar strings | A simpler parser, but no bar-count checks |
| **[Q24]** Where do the spec and loader live? | B | `docs/theory/` and `agents/song/` | Paths only |
| **[Q27]** Does song time follow our structure or the record? | B | Our structure | Car's Logic bars 1–10 enter song time |
| **[Q32]**, **[Q33]** How much rhythm and tempo does the lead sheet hold? | B | Reference tempo per section; tempo maps as MIDI files | The duration check needs another tempo source |
| **[Q46]** How are trial arrangements stored? | B | `leadsheet-<name>.toml` | The loader takes a lead sheet path |
| **[Q48]**, **[Q35]** What are song bars called? | B | "song bar" | Field names such as `song_bar_1` change |
| **[Q21]** Do `tuning`, `capo`, `tempo` and `time_signature` leave the frontmatter? | C | Yes | They stay, and `check` compares them with the lead sheet |
| **[Q22]** Does EZkeys for Car stay transposed +1? | C | Either works, because the writer reads the transpose | None |
| **[Q28]**, **[Q30]** Is the lane rule per song, and Chord Duration per preset? | C | Yes to both | One global Chord Duration is read from `settings.pref` |
| **[Q25]**, **[Q29]** Are charts generated, and does Logic's Chord track become a target? | Later | Generated charts; test the Chord track first | Not in this plan |

Tim answered [Q39] and [Q41] on 2026-12-10. The answers are in the
[index §5](docs-to-infrastructure.md#5-open-questions-by-phase).

## 7. Dependencies

This phase depends on phase 0, and it uses the Logic, SD3 and Guitar Pro 8 catalogs from phase 1. Phase 1 moves song-model's device facts for those three devices. The Scaler and EZkeys
facts move in step C, when those writers change.

## 8. Progress

Agents check items off and add notes as
[the index §7](docs-to-infrastructure.md#7-working-through-the-plans) sets out.

### 8.1 Step A

- [ ] Tim has answered [Q45], [Q38], [Q40] and [Q36]
- [ ] `agents/song/dataset.py` and the schema in `agents/song/README.md` are written
- [ ] `song.py check` works
- [ ] `song.py draft` works
- [ ] The `dataset-check` skill is written to skill-authoring.md
- [ ] Car: descriptor written, `check` gives the expected findings, observability record written
- [ ] Mama: descriptor written, `check` gives the expected findings, observability record written
- [ ] carry-on: descriptor written, `check` gives the expected findings, observability record written

### 8.2 Step B

- [ ] Tim has answered [Q18], [Q19], [Q23] and [Q24]
- [ ] `docs/theory/leadsheet.md` holds the spec
- [ ] `agents/song/leadsheet.py` works
- [ ] Car's lead sheet written, and `compare-progression` shows no differences
- [ ] Mama's lead sheet written, and `compare-progression` shows no differences
- [ ] `song.py check` runs the lead-sheet checks

### 8.3 Step C

- [ ] Baselines captured for `scaler3.py`, `ezkeys.py` and `sections_mid.py`
- [ ] The Chord Duration test is done on a test copy, and Tim has read the result
- [ ] `scaler3.py` uses the loader and writes `chordDuration`
- [ ] `ezkeys.py` uses the loader, reads the transpose and places at `song_bar_1`
- [ ] `sections_mid.py` uses the loader and writes empty regions
- [ ] Each writer matches its baseline, apart from the intended fixes
- [ ] `progression.toml` and `load_spec` are retired for Car and Mama
- [ ] The Scaler and EZkeys device facts are moved from song-model into their user notes
- [ ] The docs in §5 are cut down or updated

### 8.4 Changes to the plan

- 2026-12-10 · S1 · The lineage log was dropped from the dataset. The descriptor holds no events
  and no `confidence` field, and settled states are written as file statuses. Runs write
  observability records, and external writes get PROV-O records. Tim decided the underlying
  changes on 2026-12-10.
