# Agent observability records

An agent observability record says how one run of a skill went against what the skill says
should happen, what it cost in tokens, and what can be improved. Together, a skill's records are
the history of how it evolves, and they drive improvements to the skill itself, the code and the
data. Each run writes one small file, like telemetry. The design and its reasons are in [foundations §1](../../docs/plans/foundations.md#1-agent-observability-records).

A **run** is one execution of a skill, script or other agentic process, as in OpenLineage, where a
job has runs. In PROV-O terms a run is an Activity.

## What the record measures against

A skill's prose says what the skill is intended to solve, and its numbered steps declare the path
the session should take to deliver the solution. A run is measured against both. A good run is one
where the goal is met, and the agent met it by following the instructions. A **finding** is a gap
between what the skill says should happen and what did happen. Either the agent notices it during
the run, or the operator spots it.

A finding is one of three kinds of gap:

| `gap` | Means | Example |
|---|---|---|
| `off-path` | The agent left the path the skill sets out | It queried the datasets the skill names, didn't find the answer, and ended up searching across the repo for the relevant data |
| `path-failed` | The agent followed the path, and it didn't work | It took each entry's section from the catalog, as the step says, and the catalog was stale. Or a script failed to transform some data properly |
| `no-path` | The skill doesn't cover the case | The agent meets an obstacle or a structure that no skill, include, script or dataset mentions |

A clean run has no findings, and may still have recommendations. For example, the run followed
every step, but the agent noted that step 4 reads a 5,000-line manual where an index lookup would
do.

## Where records live

A record lives at `data/runs/<process>/<date>-<target>.toml`. For example, the record of a
`device-capture` run on Crystallizer is
`data/runs/device-capture/2026-12-12-soundtoys-crystallizer.toml`.

- `<process>` is the skill, script or other agentic process that ran, as a slug.
- `<date>` is the day the run started, from `run.at`.
- `<target>` is what the run worked on, as a slug. It's usually a unit id, a song folder or a
  session's branch name.
- A second run on the same day and target adds `-2`, `-3` and so on after the target.

Other data refers to a record as `run:<process>/<file name without .toml>`, such as
`run:device-capture/2026-12-12-soundtoys-crystallizer`. PROV-O's `wasGeneratedBy` uses this form
(see [data/provenance/](../provenance/README.md)).

## Shape

A record has one `run` table, a `finding` list and a `rec` list.

```toml
run = { at = 2026-12-12T10:00:00, process = "device-capture", version = "abc1234", model = "claude-opus-5-5", operator = "Tim", target = "soundtoys-crystallizer", result = "partly", session = "332e08d2-d4cf-4926-9482-a87880232f91", turns = [1, 48], tokens = { input = 96, cache_write = 182340, cache_read = 3120554, output = 31877, requests = 48 } }

finding = [
  { id = "f1", step = "3", expected = "Read AU and VST3 identity from the bundles", happened = "Searched three manuals for the AU subtype first", gap = "off-path", noticed_by = "agent", turns = [12, 17], tokens = { input = 12, cache_write = 41020, cache_read = 402113, output = 2210, requests = 6 } },
  { id = "f2", step = "purpose", expected = "Catalog the terms that matter for working with the device", happened = "Terms the manual names only in a table were missed", gap = "no-path", noticed_by = "operator" },
]

rec = [
  { what = "Make step 3 say to read the bundle before any manual", area = "skill", outcome = "acted", commit = "def5678", from = ["f1"] },
  { what = "Add a step for terms found only in tables", area = "skill", outcome = "open", from = ["f2"] },
]
```

These are the fields of `run`, and all of them are required:

| Field | Holds |
|---|---|
| `at` | When the run started, as a TOML local date-time. `uv run scripts/runs.py turns` shows it |
| `process` | The process that ran. It matches the folder name |
| `version` | The git commit of the process when the run started, at least 7 characters |
| `model` | The model id the run used, such as `claude-opus-5-5` |
| `operator` | The person who reviewed the run |
| `target` | What the run worked on. It matches the file name |
| `result` | How the run went against the skill's purpose: `met`, `partly` or `not-met` |
| `session` | The Claude Code session id. `uv run scripts/runs.py session` prints it |
| `turns` | The run's first and last request in the session, counting from 1. `runs.py tokens` fills it when it's left out |
| `tokens` | The run's token use. `runs.py tokens` fills it |

These are the fields of each `finding` line:

| Field | Required | Holds |
|---|---|---|
| `id` | Yes | `f1`, `f2` and so on, in order |
| `step` | Yes | The skill step the finding concerns, as the skill numbers it, or `purpose` |
| `expected` | Yes | What the skill says should happen, in one sentence |
| `happened` | Yes | What did happen, in one sentence |
| `gap` | Yes | `off-path`, `path-failed` or `no-path` |
| `noticed_by` | Yes | `agent` or `operator` |
| `turns` | No | The first and last request where it happened, from `runs.py turns` |
| `tokens` | With `turns` | The token use over those turns. `runs.py tokens` fills it |

These are the fields of each `rec` line:

| Field | Required | Holds |
|---|---|---|
| `what` | Yes | The change, in one sentence |
| `area` | Yes | Where the change goes: `skill` (the skill with its includes, hooks and settings), `code` (scripts) or `data` (datasets, databases) |
| `outcome` | Yes | `acted`, `declined` or `open` |
| `why` | No | The reason for the outcome, in one sentence |
| `commit` | Only when `acted` | The commit that made the change |
| `from` | No | The ids of the findings the recommendation answers |

## Tokens

`tokens` has five whole numbers, read from the session's transcript in
`~/.claude/projects/`. They include the requests of any subagents the run started.

| Key | Counts | What it shows |
|---|---|---|
| `input` | Uncached input tokens | Usually tiny |
| `cache_write` | Tokens written to the prompt cache | New material entering the context: the skill, files read, tool output |
| `cache_read` | Tokens read from the prompt cache | The context re-read on every request. It grows with context size × requests |
| `output` | Tokens the model wrote, thinking included | What the agent wrote |
| `requests` | API requests | The steps the agent took |

The measures stay separate, because they mean different things. Every request re-sends the whole
context, so `cache_read` grows fast as a run goes on, even in a fresh session. For a finding, `requests`
and `cache_write` show best what a detour cost. A pause longer than the cache's lifetime, an hour
here, makes the next request write the whole context again.

## Rules

- A record lists every finding and every recommendation the run made, whether or not a
  recommendation was acted on.
- A decision exists only when Tim acts on a recommendation and the change is made, so every
  `acted` line names its commit. A choice that changes nothing is a `declined` line, with Tim's
  reason in `why`.
- A choice that settles a state is written into the data as well. For example, a song file that
  isn't needed gets `status = "not-needed"` in its descriptor.
- A line stays `open` until Tim acts on it or declines it. A later session may update an `open`
  line, and adds the commit when it does.
- The curation baseline is derived from the `rec` lines, and nothing in a record stores a count
  other than its tokens.
- Records carry no evidence fields. The evidence for a change is the change itself and the checks
  that passed in its pull request.
- Pull requests are merged with a merge commit, not squashed, so the commits that records name
  stay in the history.

## Commands

```bash
uv run scripts/runs.py session               # the id of this repo's most recent session
uv run scripts/runs.py turns [SESSION]       # the session's requests, numbered, with tool calls and tokens
uv run scripts/runs.py tokens FILE           # fill in run.turns, run.tokens and each finding's tokens
uv run scripts/runs.py check [FILE…]         # check every record, or the named ones
uv run scripts/runs.py summary PROCESS       # results, findings, recommendations and tokens
```

`turns` also shows each message the operator sent, so a finding the operator spotted can be placed.
`check` confirms the fields and their values, that the file's folder and name match `process`,
`at` and `target`, that each `version` and `acted` commit exists in git, and that each `from`
names a finding. Where the session's transcript is on the machine, it also confirms that the token
figures match it. In CI the transcripts aren't there, so it says it skipped that part.
`summary` gives one process's results, its findings by gap and by who noticed them, its
recommendations by area and outcome, and its average tokens per run.

The steps a skill follows to write a record are in the run-review include,
[.claude/skills/_includes/run-review.md](../../.claude/skills/_includes/run-review.md).
