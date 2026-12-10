# Writing docs

These rules apply to every hand-written doc in this repo: READMEs, studio docs, research notes,
setup docs, agent notes and song docs. They don't apply to converted manuals, generated
snapshots, lyrics, chord charts or tabs.

The goal is plain, clear sentences. Each rule below names a habit to avoid and shows the fix.

## Headings name the topic only

A heading says what the section covers and nothing more. Don't add a subtitle after a colon or
dash, and don't add commentary in parentheses.

| Avoid | Write |
|---|---|
| `# Control surfaces: what an agent can drive` | `# What an agent can control` |
| `# Boss VE-500 — Setup Notes` | `# Boss VE-500 setup` |
| `### 2.1 UA Mixer Engine (TCP 127.0.0.1:4710) — the main path` | `### 2.1 UA Mixer Engine (TCP 127.0.0.1:4710)` |
| `### Option A. Add a second control surface (cleanest)` | `### Option A. A second control surface` |
| `## Guitar playing is highly constrained` (a claim) | `## Guitar playing constraints` |

Parentheses that identify the section can stay: a date, a source, a page reference or a
confidence marker, as in `## 1. Where things live (👁 2026-11-30)`. Keep section numbers.

If the dropped commentary matters, state it plainly in the section's first sentence:

```markdown
## 8. ENHANCE

This section records what the manual says about the ENHANCE block and what it leaves out.
```

## Open with a sentence, not a tagline

Don't write the first sentence of a paragraph, list item or table cell as a label followed by a
colon and a catchy fragment.

- Avoid: `The conceptual model: principles, concepts, entities and the cascade from intent to execution. Draft v0.4`
- Write: `This is the conceptual model (draft v0.4). It sets out the principles, concepts and entities, and how intent cascades down to execution.`

A short colon that introduces a list or an example is fine ("They come in three kinds:").

## Don't lead with a bold title

Don't start a paragraph or list item with a bold fragment that acts as its title. Say the thing
in a sentence instead.

- Avoid: `- **SKOS and SSSOM terms.** Reference concepts will be described with SKOS …`
- Write: `- Reference concepts will be described with SKOS …`

The same goes for a bold full sentence used as a headline: drop the bold and keep the sentence.
When you define a term, bold it inside the sentence: "A **Parameter** is a named, settable
control …". Open questions keep their id in bold and ask a real question: "**[Q1]** Is a
Project the same as an Artist?"

Bold is fine in three places:

- a defined term or genuine emphasis inside a sentence;
- a key–value label whose value is data, such as `- **Logic:** [link]` or
  `- **Sessions:** /Volumes/…`;
- a short caption before a list or table, such as `**Rules:**`.

If a label is followed by a full sentence of explanation, it's a title. Rewrite it as a sentence.

## Every sentence has a subject and a verb

Don't use a noun phrase or a "What X does…" clause in place of a sentence. These usually turn
up at the top of a doc or section.

| Avoid | Write |
|---|---|
| What the agent can *act on* in the studio, per target, and how far each path has been proven. | This page lists what an agent can *act on* in the studio and how far each path has been proven. |
| Cover of **The Killing Moon** by Echo & the Bunnymen. | This is a cover of **The Killing Moon** by Echo & the Bunnymen. |
| Purpose ❓ | What it's for is unknown ❓ |

Table cells and short list items that are clearly labels or captions can stay as phrases.

## Start an example with "For example"

When a sentence gives an example, start it with "For example,". Don't tuck an example into the
middle of a sentence with "such as", "e.g." or a parenthesis, and don't leave the reader to work
out that a sentence is an example.

| Avoid | Write |
|---|---|
| Device mappings such as the Stream Deck channel map are configuration. | Device mappings are configuration. For example, the Stream Deck channel map says which Console channel each column controls. |
| Part of a configuration lives in another app. The Stream Deck stores each button's port in its profile files. | Part of a configuration lives in another app. For example, the Stream Deck stores each button's port in its profile files. |
| Integrations follow a standard (e.g. MIDI, OSC). | Integrations follow a standard. For example, the Launchkey speaks MIDI and Logic Remote speaks OSC. |

A table can still list examples in a column headed Examples, because the heading already says
what they are.
