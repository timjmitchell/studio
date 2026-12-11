# Run review

> Every build-and-maintain skill ends with these steps, and so does every plan session. The
> record's spec is [data/runs/README.md](../../../data/runs/README.md). Read it before you
> write your first record.

Follow these steps after the run's main work is done, and before you open the pull request.

1. List every recommendation the run made, with its outcome so far. A recommendation is anything
   you proposed that would change the skill, the code or the data, whether Tim took it up or not.
   Include the ones Tim turned down in conversation, and the ones nobody has answered yet.
2. Judge where each lesson goes: the `skill`, the `code` or the `data`. Choose the place where a
   change stops the same problem coming back. For a lesson that fits two places, pick the one
   that is upstream.
3. Propose the improvements to Tim, as a short list with the area of each. Apply only the ones he
   approves.
   - Make each approved change its own commit, and set its line to `acted` with that commit's id.
   - Set a line Tim turns down to `declined`, and put his reason in `why`.
   - Leave a line nobody has answered as `open`.
   - Write a choice that settles a state into the data as well, such as `status = "not-needed"`.
4. Write the record to `data/runs/<process>/<date>-<target>.toml`, in the shape the spec gives.
   Set `version` to the commit of the process when the run started, before any change the run
   made to it.
5. Run `uv run scripts/runs.py check` on the record. Fix what it reports, then commit the record.

Write each `what` as one sentence that says the change, not the problem: "Parse tables, not just
headings", not "Tables were missed". Put no counts in the record. `uv run scripts/runs.py summary
<process>` derives them.
