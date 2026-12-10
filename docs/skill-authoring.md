# Skill authoring

> This guide tells you how to write or edit a Claude Code skill in this repo, or an include that
> skills link. In this guide, "the session" is the Claude Code session that loads a skill and
> follows it. It's adapted from Tim's guide in the spec-harness repo (`docs/SKILL_AUTHORING.md`,
> 2026-08-26), with the parts specific to that repo left out. Prose in a skill also follows
> [writing.md](writing.md).

## Anatomy of the skill document

Write a skill as one markdown file, `.claude/skills/<name>/SKILL.md`. When you edit it, also check
the documents it reads, the scripts it runs and the hooks that enforce its rules.

### The frontmatter

- Write `description` as the action and then the condition. For a PDF skill, write `Extracts text
  and tables from PDFs. Use when working with PDF files, or when the user mentions PDFs, forms, or
  document extraction.`
  - Write it in the third person, as in "Processes Excel files".
  - Put the most important case first, and keep the description under 1,536 characters.
  - Write one even for a skill Tim only starts by name.
- Put the requests Tim types in `when_to_use`, such as "which units are controllers?". Keep
  `description` a plain statement of what the skill does. Keep `description` and `when_to_use`
  together under 1,536 characters.
- Set `disable-model-invocation: true` when only Tim should start the skill. Leave it unset when
  another skill hands work to this one through the Skill tool.
- Set `user-invocable: false` when only Claude should start the skill, as for background knowledge
  nobody would type as a command. For a skill Claude can safely start at a moment it chooses, leave
  `disable-model-invocation` and `user-invocable` unset.
- List in `allowed-tools` the tools the session may use without a permission prompt during the turn
  that starts the skill.
- List the write tools in `disallowed-tools` to keep a read-only skill read-only.
- Set `model` and `effort` to choose the model that runs the skill and its effort level.
- Write in `argument-hint` what Tim may type after the command name.
- For a skill used outside Claude Code (a claude.ai upload, the Skills API), use only `name`,
  `description`, `license`, `compatibility`, `metadata` and `allowed-tools`.

Use only the fields above.

### Commands that run as the skill loads

Write a line as `` !`<command>` `` to run the command before the session sees the skill and put its
output in place of the line. Use one for a read the session would otherwise spend its first turn on.
Use only a command that exits zero and finishes within two minutes, and pre-approve its tool in
`allowed-tools`. Keep the same command in the body as an ordinary step as well.

### The body

Write the body as direct instructions to the session.

- Put each whole-skill constraint at the head of the file, and each step's constraint at its step.
- Use an output template for a shape the session produces word for word.
- Use a table where the session must pick one case from several.
- Use a worked example to show the form of an output, and show the correct form only.
- Number the steps of a stepped skill in the order the session follows them.

### Pointers

Put each pointer at the step where the session needs it. Say whether the session reads it or runs
it: write *run `uv run scripts/inventory.py kinds` to compare the units with the vocabulary* for a
script the session runs, and *see `scripts/inventory.py` for how kinds are matched* for a file it
reads.

## Size

Keep a skill under 500 lines. Move reference material the session reads only sometimes into linked
files. Put the operative rules in the skill's first 5,000 tokens, the part Claude Code re-attaches
after it summarises a long session. In a longer skill, tell the session to re-read the file when its
copy stops short.

Measure each of these separately:

| Measure | What to count |
| ------- | ------------- |
| Lines | Total length |
| Imperative count | Lines carrying a hard instruction |
| Imperative density | Imperatives per 100 lines |
| Preamble share | Share of the file before the first operative instruction |
| Distinct pointers | Separate paths the skill tells the session to read |
| Pulled bytes | Everything a session loads: the harness, memory and the skill itself |

- When most of a long skill is an output template, move the template to a file the skill points at.
- When a long skill is dense with instructions and gains a table of contents, collapsible sections
  or a reference annex, split it.

### Count what a session actually loads

Add up the skill body and every pointer the session follows, at the size of what each one loads:

| Pointer | Count |
| ------- | ----- |
| **Document link** | The whole file |
| **Command** | Its output only |
| **Include** | Its body |
| **Another skill** | Its body |
| **Subagent** | Its returned result only |

Count every pointer cited as an authority, whether or not you marked it required. Then cut the load:

- Link the narrowest thing that answers the question: one section of a manual, not the whole
  manual; one setup doc, not the folder.
- List what the skill loads in a table: what it reads, at what path, and whether it is required.
  Write the table while you write the skill.

## Prose

Use prose for what no table, template or script can say:

- State the goal: what the session is trying to achieve, and what finished looks like.
- Name what to watch for: what a session would not think to look at, and what finding it would mean.
- Define a term's local meaning where the session would otherwise act on the common reading.
- Show one worked example of a correct output, in the correct form only.

### How much detail to write

Decide how much detail to write from how fragile the step is and how much it varies.

| The step | What to write |
| -------- | ------------- |
| **Fragile:** one safe path, order matters, mistakes are expensive | The exact commands, and say plainly that the session follows them as written |
| **Semi-variable:** a preferred shape that tolerates adjustment | The shape, with the parts that may change marked as adjustable |
| **Variable:** many valid approaches, and context decides | The goal and a few broad instructions, and let the session choose how |

Writes to the studio's gear and apps (the UA engine, Logic, MIDI to gear, files on the external
drives) are always fragile.

### What belongs in a skill

Write each line as the rule in force, in the present tense, addressed to the session: "Read the
setup doc before the manual." For every line, judge what the session does differently because it
read it. Where the answer is nothing, cut the line or rewrite it as the instruction it implies.

Put the skill's history, its design decisions and its test reports in `git log` and the docs, not in
the skill. Leave out collapsed "old patterns" sections. Write an expected outcome as the instruction
for it: "A unit with no kind is a normal finding: list it, then carry on to step 3." Keep a wording
rule for what the session writes, such as *say "monitor mix", never "cue", when talking to Tim*.

### Annotation and formatting

Use a table when the content has rows and columns.

Put the standing constraints in a blockquote at the head of the file: write scope, what the skill may
touch, and any other rule that applies to the whole session.

Put a usage block near the top that lists every valid way to call the skill and what each form does.

```text
/skill                     # no argument: what it does bare
/skill apollo-x8           # the ordinary case
/skill check               # a different job under the same name
/skill check --apply       # a modifier, and what it changes
```

Write a comment plainly or leave it out.

### Where the text lives

Put a rule where the session will read it:

| The rule | Where to put it |
| -------- | --------------- |
| Every session needs it | CLAUDE.md or a memory file loaded at session start |
| One job needs it | That job's skill |
| Several skills need it | An include the skills link |

Move a rule that sits in an ordinary document into an include or a skill.

## Writing each line

Write every line so that someone who joined today could read it aloud and know what to do. Check
every line against the two rules below.

### The actor is the subject, and the action is the verb

Write each instruction as an action for the session, with the verb first. Put the condition before
the action or after it. When a sentence says what something else does, make that thing the subject
and give it a verb for what it does.

- "Read the unit's setup doc before its manual."
- "Run `uv run scripts/inventory.py check` after every edit to the inventory."
- "Ask Tim before any write to the UA engine, and show a dry run."
- "Use a blocking hook when nobody can undo the wrong act afterwards."

Use "ask" when the session puts a question to Tim. For the session's own judgement, write "judge",
"assess" or "decide": "After the edit, judge whether the unit's kinds still match how Tim talks
about it."

When a rule tells the session what to leave undone, put its condition in the same sentence: "Where a
fact can't be read from the machine, mark it `?` and ask Tim; do not fill it in."

### One idea in each sentence

Put one idea in each sentence, and make every clause add something new. When a sentence holds two
rules, split it. Cut a rule's reason, unless the session needs the reason to handle a case the rule
does not cover.

- "The device skill reads the setup doc first. The inventory skill reads it only when a fact
  differs."
- "For each unit, judge whether its first kind is the one Tim calls it by. The answer decides the
  order of its `kinds` list."
- "When you are unsure which unit Tim means, ask. A wrong unit costs a write to the wrong gear."

### Names

Use a special word only if a skill, the ontology or a developer's manual defines it. Otherwise, say
what you mean in plain words. Give each thing one name throughout the file. Call each script by its
command, `uv run scripts/<name>.py`. Use bold only for a defined term on first use and for the label
of a list or table entry.

## Writing a decision in prose

When a script or a hook cannot make a decision, write it so the session picks the right case.

- Make the conditions distinct, so two never look true at once.
- Give a default for when nothing matches. When in doubt, make the default *stop and ask Tim*.
- Write only the cases you know. When you do not know the cases, write one broader instruction that
  still says exactly what to do: *before changing a setting, read and keep its current value*.
- Keep the conditions together, and point each condition to its own section, as here:

```markdown
1. Work out which kind of change this is:
   **Adding gear?** → go to "Adding gear"
   **Changing a unit that exists?** → go to "Changing a unit"
   **Neither, or unclear?** → stop and ask Tim.

## Adding gear
[the steps]

## Changing a unit
[the steps]
```

- When the procedures grow too big, move each one to its own file and have the skill say which to
  read.

## Letting a script decide

When a machine can read enough to tell the cases apart, put the decision in a script and have the
skill make one call:

> Run `<command>`. It says in one line which case this is, and what to do about it.

Have the script print the next action as well as the state. Keep in prose the decisions that have
nothing a machine can read.

## Enforcing a rule with hooks, checks and permissions

Check a rule with a script the skill calls. Use one of these instead only in the case it names:

- When nobody can undo a wrong act afterwards, use a hook that blocks the act before it happens.
- When the session may not know the rule applies, use a hook that adds the rule to the session.
- When the finished work must pass a check before it moves on, use a check that runs before the
  commit.
- When the rule applies in every case, use a permission.
- When the check needs judgement, have Tim look.

### Hooks

Declare a hook in `.claude/settings.json`, on the event that matches the act:

| Event | Use it to |
| ----- | --------- |
| `PreToolUse` | Stop an act before it happens |
| `PostToolUse` | Check or record a tool call after it succeeds |
| `UserPromptSubmit` | Check what Tim asked before the session acts on it |
| `SessionStart` | Give the session the facts it needs from the start |
| `Stop` | Refuse to let the turn end |

To refuse an act, exit `2` or return a deny decision, with a reason that says what to do instead. To
add text to the session, return the text.

Add a hook only for a failure that recurs. Match the hook to the fewest tool calls that can cause
the failure, such as shell commands or edits under one path.

### When a script cannot check the rule

Try these in order, and use the first that works:

1. Change the work so a script can check it: a field instead of a sentence, a fixed path instead of
   a convention, a required file instead of an optional one.
2. Check something that always comes with the act you want to catch.
3. Check the finished work instead of how the session did it.
4. Move the rule to where the session reads it, as [where the text lives](#where-the-text-lives)
   sets out.
5. Have Tim check it.
6. Write the rule in the skill, and say that following it is up to the session.

## Skill, include, subagent, or native agent

- Write a **skill** for a job with a beginning and an end.
- Write an **include** for a rule several skills obey. In each skill, state the one rule the session
  needs at the point it acts, and link the include for the rest. Includes live in
  `.claude/skills/_includes/`.
- Use a **subagent** for bounded work that would fill the parent session's context, or where
  isolation is the point. Apply everything in this guide to its instructions. Where this guide says
  "the session", read "the subagent" for a skill that a subagent runs.
- Before defining an agent, check whether Claude Code already has a **native agent** that does the
  job, and use it if so.

### When one skill calls another

- Write the contract between the skills: what each one takes in and what it produces, in two short
  sections. Keep it small enough that neither skill depends on a large shared reference.
- Add one layer at a time: a single skill, then a skill that delegates, then a sequence where
  something outside the skills decides what runs next, then a state machine.

## Checks to run

Run these on every edit:

1. Every pointer resolves: each path the skill names exists, and each relative link resolves from
   the skill's own directory.
2. Every slash command the skill names exists.
3. Step numbers are unique and in order.

Report the measurements in [size](#size) as diagnostics for the author, and block nothing on them.

Keep the frontmatter fields, the pointers and the step index in a form a script can check.

## Good, and done

Read the skill and confirm each of these:

1. Someone who has never seen it can invoke it correctly from the usage block alone.
2. Every line is the rule in force, or what a session needs to apply it, written as
   [writing each line](#writing-each-line) sets out.
3. A session can begin acting within the first screen.
4. A reader can answer each of these in a sentence: what it returns, what must be supplied, which
   tools it may use, what stops it, what checks the result.
5. Every pointer resolves, each one is the narrowest thing that answers its question, and each says
   whether to read it or run it.
6. Every decision it asks the session to make has distinct conditions and a default.
7. The output has exactly one authority, and the skill names it.
8. Every term that means something particular here is defined where it is used.
9. Where it hands work to another skill, both skills can read the contract between them.

Call a skill done when the checks pass, the nine properties hold, and it has produced the intended
result on a real job, after which you edited it from what that job needed. Until then, treat it as a
draft.
