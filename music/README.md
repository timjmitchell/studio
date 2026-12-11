# music/

This folder holds my projects and their songs. This is where I work.

```text
music/
  <project>/                 hot-fog, one-man-band, club-business, …
    README.md                the project: what it is, links, song list
    <song>/                  one folder per song, named with a slug (the-killing-moon)
      <song>.md              the song doc: frontmatter + links (source of truth)
      lyrics.md              lyrics, if any
      *-chords.md, *-tab.md  charts and tabs
      midi/                  MIDI and MusicXML, with readable text dumps
      session-notes.md       notes from working sessions (dated observations)
    _inbox/                  files not yet sorted into a song
  _pdfs/<project>/<song>/    song PDFs (chord sheets, tabs, scores). Not tracked by git
```

## The song doc

Every song folder has `<song>.md` with YAML frontmatter:

| Field | Meaning |
|---|---|
| `type` | `song` |
| `title` | The song's title |
| `artist` | Covers: the original artist. Originals: the project |
| `project` | `hot-fog`, `one-man-band`, `club-business`, … |
| `version` | `cover` or `original` (our take on the song) |
| `status` | `idea` · `demo` · `arranging` · `tracking` · `mixing` · `done` |
| `key`, `tuning`, `capo`, `tempo`, `time_signature` | The musical facts of *our* version |
| `logic` | The Logic Pro project: `project` (path on Samsung_X5), `alternative` (the current project alternative), `other` (any further Logic project for the song) and `backup` (its copy on RAID) |
| `luna` | The LUNA session: `session` (path on Samsung_X5) and `backup` (its copy on RAID) |
| `ableton` | The Ableton set: `set` (path on Samsung_X5) and `backup` (its copy on RAID) |
| `drive`, `lyrics` | Where the Drive folders and the canonical lyrics live |

The song doc wins over session notes or the Logic project if they disagree.

## DAW sessions and backups

Every song doc lists each DAW session it has on the Samsung_X5 drive, whether it's a Logic Pro
project, a LUNA session or an Ableton set. A song can have more than one, and each gets its own
block. Each session also records where its backup sits on the RAID:

```yaml
logic:
  project: /Volumes/Samsung_X5/Soul Originals/Desperation 48/Desperation 48.logicx
  alternative:
  backup: /Volumes/RAID/Soul/Desperation 48/Desperation 48.logicx
luna:
  session: /Volumes/Samsung_X5/Soul Originals/Desperation 48/Desperation_luna/Desperation_luna.luna
  backup:                         # ❓ no copy found on RAID
```

Use full paths. Leave `backup` blank and mark it `❓` when no copy is on the RAID, so the gap
shows. A backup can be older than the working session, so the Samsung_X5 path is the one to
open.

The working sessions and their backups sit in these folders:

| Project | Sessions on Samsung_X5 | Backups on RAID |
|---|---|---|
| `hot-fog` | `/Volumes/Samsung_X5/Hot Fog/` | ❓ none found (`/Volumes/RAID/Hot Fog/` holds rehearsals, demos and artwork) |
| `club-business` | `/Volumes/Samsung_X5/Soul Originals/` | `/Volumes/RAID/Soul/` |
| `one-man-band` | `/Volumes/Samsung_X5/Oneman Band/` | ❓ none found |

## Adding a song

1. Make a folder: `music/<project>/<song-slug>/`.
2. Copy an existing song doc into it as `<song-slug>.md` and fill in what you know. Leave
   blanks blank.
3. Add the path of every DAW session on Samsung_X5 and its backup on the RAID (see
   [DAW sessions and backups](#daw-sessions-and-backups)).
4. Drop lyrics, charts and MIDI next to it.
5. Add it to the project's `README.md`.
