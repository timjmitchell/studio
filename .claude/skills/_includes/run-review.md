# Run review

> Skills that include this file end with these steps. The record's spec is
> [data/runs/README.md](../../../data/runs/README.md). Read it before you write your first
> record.

Follow these steps after the run's main work is done, and before you open the pull request.

1. Run `uv run scripts/runs.py turns` to list the session's requests, with the tool calls and the
   messages Tim sent. Use it to recall the run, not your memory of it.
2. Judge how the run went against the goal of the skill and its instructions. A good run is one
   where the goal is met, and the agent met it by following the instructions. Set `result` to
   `met`, `partly` or `not-met`.
3. List the findings. A finding is a gap between what the skill says should happen and what did
   happen, whether you noticed it or Tim did. For each one, name the step or `purpose`, say what
   was expected and what happened, and pick the gap:
   **You left the skill's path?** → `off-path`.
   **You followed the path and it didn't work?** → `path-failed`.
   **The skill doesn't cover the case?** → `no-path`.
   **None of these fits?** → ask Tim before you invent a fourth.
   Give each finding the `turns` where it happened, when the list shows them.
4. List every recommendation the run made, with its outcome so far and the findings it answers. A
   recommendation is anything that would improve the skill by changing the skill (with its
   includes, hooks and settings), the code (scripts) or the data (datasets, databases). List it
   whether Tim took it up or not, including the ones Tim turned down in conversation and the ones
   nobody has answered yet.
5. Judge where each recommendation would go: the `skill`, the `code` or the `data`. Choose the
   place where a change stops the same problem coming back, and look for underlying causes as
   well as quick fixes. For a recommendation that fits two places, pick the one that is upstream.
6. Propose the recommendations to Tim, as a short list with the area of each. Apply only the ones
   he approves.
   - Make each approved change its own commit, and set its line to `acted` with that commit's id.
   - Set a line Tim turns down to `declined`, and put his reason in `why`.
   - Leave a line nobody has answered as `open`.
   - Write a choice that settles a state into the data as well, such as `status = "not-needed"`.
7. Write the record to `data/runs/<process>/<date>-<target>.toml`, in the shape the spec gives.
   Set `version` to the commit of the process when the run started, before any change the run
   made to it. Set `session` with `uv run scripts/runs.py session`.
8. Run `uv run scripts/runs.py tokens <record>` to fill in the token figures. Then run
   `uv run scripts/runs.py check <record>`, fix what it reports, and commit the record.

Write each `expected` and `happened` as one plain sentence. Write each `what` as one sentence that
says the change, not the problem: "Parse tables, not just headings", not "Tables were missed". Put
no counts in the record except the tokens. `uv run scripts/runs.py summary <process>` derives the
rest.
