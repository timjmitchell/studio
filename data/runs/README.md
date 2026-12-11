# Agent observability records

An agent observability record says what one run of an agentic process recommended and what came
of each recommendation. Its job is to improve the skill, the code and the data from what the run
taught us. Each run writes one small file, like telemetry. The design and its reasons are in
[foundations §1](../../docs/plans/foundations.md#1-agent-observability-records).

## Where records live

A record lives at `data/runs/<process>/<date>-<target>.toml`. For example, the record of a
`device-capture` run on Crystallizer is
`data/runs/device-capture/2026-12-12-soundtoys-crystallizer.toml`.

- `<process>` is the skill, script or other agentic process that ran, as a slug. A plan session
  that no skill runs uses `plan-session`.
- `<date>` is the day the run started, from `run.at`.
- `<target>` is what the run worked on, as a slug. It's usually a unit id, a song folder or a
  session's branch name.
- A second run on the same day and target adds `-2`, `-3` and so on after the target.

Other data refers to a record as `run:<process>/<file name without .toml>`, such as
`run:device-capture/2026-12-12-soundtoys-crystallizer`. PROV-O's `wasGeneratedBy` uses this form
(see [data/provenance/](../provenance/README.md)).

## Shape

A record has one `run` table and a `rec` list.

```toml
run = { at = 2026-12-12T10:00:00, process = "device-capture", version = "abc1234", model = "claude-opus-5-5", operator = "Tim", target = "soundtoys-crystallizer" }

rec = [
  { what = "Add Splice as a control", area = "data", outcome = "acted", why = "It is a mode, not a control", commit = "def5678" },
  { what = "Split the reverb section into two entries", area = "skill", outcome = "declined", why = "The manual groups them on purpose" },
  { what = "Parse tables, not just headings", area = "code", outcome = "open" },
]
```

These are the fields of `run`, and all of them are required:

| Field | Holds |
|---|---|
| `at` | When the run started, as a TOML local date-time |
| `process` | The process that ran. It matches the folder name |
| `version` | The git commit of the process when the run started, at least 7 characters |
| `model` | The model id the run used, such as `claude-opus-5-5` |
| `operator` | The person who reviewed the run |
| `target` | What the run worked on. It matches the file name |

These are the fields of each `rec` line:

| Field | Required | Holds |
|---|---|---|
| `what` | Yes | The recommendation, in one sentence |
| `area` | Yes | Where the lesson goes: `skill`, `code` or `data` |
| `outcome` | Yes | `acted`, `declined` or `open` |
| `why` | No | The reason for the outcome, in one sentence |
| `commit` | Only when `acted` | The commit that made the change |

## Rules

- A record lists every recommendation the run made, whether or not it was acted on.
- A decision exists only when Tim acts on a recommendation and the change is made, so every
  `acted` line names its commit. A choice that changes nothing is a `declined` line, with Tim's
  reason in `why`.
- A choice that settles a state is written into the data as well. For example, a song file that
  isn't needed gets `status = "not-needed"` in its descriptor.
- A line stays `open` until Tim acts on it or declines it. A later session may update an `open`
  line, and adds the commit when it does.
- The curation baseline is derived from the `rec` lines, and nothing in a record stores a count.
- Records carry no evidence fields. The evidence for a change is the change itself and the checks
  that passed in its pull request.
- Pull requests are merged with a merge commit, not squashed, so the commits that records name
  stay in the history.

## Commands

```bash
uv run scripts/runs.py check                 # check every record
uv run scripts/runs.py check FILE…           # check the named records
uv run scripts/runs.py summary PROCESS       # count recommendations by outcome and area
```

`check` confirms the fields and their values, that the file's folder and name match `process`,
`at` and `target`, and that each `version` and each `acted` commit exists in git. `summary` gives
the curation baseline for one process: how many recommendations were acted on, declined or left
open, in each area.

The steps a skill follows to write a record are in the run-review include,
[.claude/skills/_includes/run-review.md](../../.claude/skills/_includes/run-review.md).
