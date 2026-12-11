# Mappings and coverage

> This is phase 2 of the [docs-to-infrastructure plans](docs-to-infrastructure.md). It was
> rewritten on 2026-12-10 after Tim answered phase 0's questions. It depends on
> [grounded-capture.md](grounded-capture.md) for the pilot catalogs and the imported ontologies.

Once the pilot devices' terms and the chosen published terms are local data, the links between
them can be datasets too. This phase stores those links as SSSOM, and adds a thin coverage check
that answers Tim's question "what's the coverage for this term?" over the pilot data.

## 1. Mappings in SSSOM

Mappings are authored in TOML, with SSSOM's own field names, at
`docs/ontology/mappings/<set>.toml`. SSSOM carries its own provenance in its author, reviewer and
justification fields, so mapping sets need no PROV-O record.

```toml
mapping_set_id = "studio:mappings/uad-console-to-concepts"
license = "?"
mapping_date = 2026-12-12

[[mapping]]
subject_id = "uad-console:cue"
predicate_id = "skos:closeMatch"
object_id = "studio:monitor-mix"
mapping_justification = "semapv:ManualMappingCuration"
author_id = "agent:device-capture"
reviewer_id = "Tim"
confidence = 0.9
comment = "Check the MIX switch"
```

The scripts and checks work like this:

- `uv run scripts/vocab.py sssom` exports each set as the standard TSV with its YAML header.
- `uv run --with sssom sssom validate` checks the export.
- `uv run scripts/vocab.py check` validates the predicates and the justification values against
  the semapv terms imported in phase 1. `scripts/check.py` runs both checks.
- The existing `maps_to` entries convert using the relation table in
  [vocab/README.md](../ontology/vocab/README.md): same → `skos:exactMatch`, close →
  `skos:closeMatch`, and so on.
- `implements` has no SKOS predicate, and Tim hasn't chosen one. Until he does, it is written as
  `studio:implements`.

There are two pilot sets:

- the pilot catalog entries mapped to concepts.toml, which starts from the converted `maps_to`
  entries;
- device to device, starting with Logic, Console and SD3.

The `shared` entries in the catalogs are the first candidates for both sets, because they were
selected for their mapping value.

To check the sets, confirm that the 29 reviewed mappings round-trip from `maps_to` to SSSOM and
back. Every object id must resolve to a concept, a catalog entry or an imported ontology term.

Each mapping the agent recommends goes in the observability record of the run, with its outcome.

## 2. Coverage check

`uv run scripts/vocab.py coverage "TERM"` runs steps 2 to 5 of
[studio-vocabulary §5.3](../research/studio-vocabulary.md#53-a-coverage-check) by machine, over the
pilot data only. It looks the term up in five places:

- the labels and definitions in concepts.toml;
- the catalogs, and any vocab/ files that remain;
- the inventory's `kinds`;
- the `match` fields and the imported ontology terms;
- a text search of the song docs, user notes and preferences.

It prints where the term appears, under which words, the relations already recorded, and any
false friends.

A thin skill wraps the script ([V1]):

1. Run `vocab.py coverage`.
2. Add the manuals through the `kb` skill.
3. Recommend the outcomes from
   [§5.2](../research/studio-vocabulary.md#52-what-a-coverage-check-can-decide) that fit, with
   their cost and risk.
4. Make the change Tim chooses. A choice to define nothing is a declined recommendation, with his
   reason.
5. Run the run review, and write the observability record.

The check uses real terms:

- "monitor mix" must find Console's *Cue*;
- "cue" must flag Ableton's *Cue* as a false friend, from the DAW survey;
- "darker" must find nothing;
- "MidiLoop" must find SD3, since EZkeys isn't in the pilot.

## 3. Vocabulary corrections

The corrections listed in
[studio-vocabulary §8](../research/studio-vocabulary.md#8-what-needs-refinement) are housekeeping.
They can go in at any time, each as its own commit:

- [model.md](../ontology/model.md) [Q2] at lines 734 and 1646 still says Version isn't a concept.
- model §4.1 at lines 299–323 still names `model/vocabulary.toml` and the field names `pref` and
  `scope_note`.
- model §4.2 at line 421 calls MusicBrainz the main source for music entity names.
- The Studio Ontology prefix note at concepts.toml line 42 should say the specification was never
  published.
- The "Monitoring" kind collides with bare "monitor".
- The music section of [preferences.md](../studio/preferences.md) repeats a decision that
  concepts.toml also holds.

The checks of 2026-12-10 found more to correct:

- the Q47 references in concepts.toml, which point to a question defined nowhere;
- the line "Nothing uses it yet" in gear-vocabulary.md;
- the counts in studio-vocabulary: 84 units carry kinds, not 86;
- the VST3 figure in studio-vocabulary §3, re-checked against the probe's output.

## 4. Gear-vocabulary split

The split proposed in
[studio-vocabulary §2.1](../research/studio-vocabulary.md#21-sorting-the-gear-vocabulary) waits
until after this phase. By then the kinds can be derived from grounded data, as
[§5.4](../research/studio-vocabulary.md#54-facts-first-then-kinds) asks. The reference rigs from
phase 1 use kinds as their nodes, so they show which kinds the manuals actually need.

`inventory.py` parses gear-vocabulary.md for `kinds`. So the split keeps the output of
`uv run scripts/inventory.py kinds` and `units --kind` identical before and after.

## 5. Blocking questions

| Question | Default | If Tim picks differently |
|---|---|---|
| **[V1]** Is the coverage check a skill of its own, or a mode of the inventory skill? | The doc has none. The plan proposes its own thin skill | It becomes a section of the inventory skill, using the same script |
| **[V3]** How many devices must share an idea before a common concept is worth it? | None. The report shows the counts, and Tim decides | A threshold becomes a rule in the report |
| **[V7]** Does SKOS-XL earn its keep? | A source note on each label | Labels become tables in concepts.toml |
| **[V5]**, **[V8]** Where do sound words and shared device terms live? | Not decided here. The coverage check reports them | |
| **[V9]** Do plug-in categories seed the effect-type tree? | No. They map to it as developer claims | The probe proposes concepts |
| Which predicate does `implements` use? | `studio:implements` | A published predicate, applied to every set |

## 6. Dependencies

This phase depends on phases 0 and 1. It can run alongside phase 1's later devices.

## 7. Progress

Agents check items off and add notes as
[the index §7](docs-to-infrastructure.md#7-working-through-the-plans) sets out.

### 7.1 Checklist

- [ ] `docs/ontology/mappings/` holds the pilot catalog-to-concepts set
- [ ] The device-to-device set for Logic, Console and SD3 is written
- [ ] `vocab.py sssom` exports TSV, and `sssom validate` passes
- [ ] `vocab.py check` validates predicates and justifications, and `scripts/check.py` runs both
- [ ] Check passed: the 29 reviewed mappings round-trip
- [ ] Tim has answered [V1]
- [ ] `vocab.py coverage` works over the pilot data
- [ ] The coverage-check skill is written to skill-authoring.md
- [ ] Check passed: "monitor mix", "cue", "darker" and "MidiLoop" give the expected results
- [ ] The coverage-check observability record is written
- [ ] model.md corrections made (Q2, §4.1, §4.2)
- [ ] concepts.toml corrections made (Studio Ontology note, Q47)
- [ ] gear-vocabulary.md and studio-vocabulary corrections made (the "Nothing uses it yet" line, counts, VST3 figure)
- [ ] The "Monitoring" collision and the preferences.md duplication are settled with Tim
- [ ] Gear-vocabulary split done, with `kinds` and `units --kind` output unchanged

### 7.2 Changes to the plan

- 2026-12-10 · S1 · Lineage events and trailered commits were replaced by observability records
  and plain commits. A decision to define nothing became a declined recommendation. The catalogs'
  `shared` entries became the first mapping candidates. Tim decided the underlying changes on
  2026-12-10.
