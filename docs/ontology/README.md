# The studio model and vocabulary

> 🚧 This folder is under construction. It's working material. The concepts, terms and file formats
> here will change. The entry-point READMEs don't link here on purpose.

This folder holds the **ontology** work: a shared way to name and relate everything in the
studio (gear, signals, mixes, songs, sessions) so an agent can go from what Tim says
("give the wedge its own mix") to what a device actually does (UA *Cue 3*, *Cue Mirror to*
Line 3-4).

## What's here

| File | What it is |
|---|---|
| [model.md](model.md) | The conceptual model (draft v0.4). It sets out the principles, concepts and entities, and how intent cascades down to execution. |
| [glossary.md](glossary.md) | Developer terms (UA, Logic, Ableton, Boss), exact and cited to their manuals, each mapped to a reference concept |
| [concepts.toml](concepts.toml) | A first-pass list (2026-12-06) of the canonical concepts, music side and studio side, that developer terms will map to. Gray areas, duplicates and gaps are marked, not resolved |
| [song-model.md](song-model.md) | A proposal (2026-12-06) for a song's master records (song doc, lead sheet, transcriptions), the line between notation and the studio's devices, and how Scaler, EZkeys, SD3, Logic, Guitar Pro and the charts get their data from them |

Related research stays in [docs/research/](../research/):

- [Studio Ontology Framework](../research/papers/Fazekas-Sandler-2011-Studio-Ontology-Framework.md) (Fazekas & Sandler, 2011) is the prior art behind model v0.3.
- [Substrate-space mapping](../research/substrate-space-mapping.md) is an exercise that fits the model to SemOps' reference / solution / data layers.
- [Named techniques](../research/named-techniques.md) is the seed log for the model's Technique entity.

## Where it's heading

- The "glossary" will become a "vocabulary". There will be one vocabulary with two layers. The
  **reference** layer holds generic concepts (*monitor mix*, *main mix*, *submix*). The
  **solution** layer holds each product's exact terms (UA *Cue*, Boss *Patch*).
- Reference concepts will be described with
  [SKOS](https://www.w3.org/TR/skos-reference/) (`prefLabel`, `altLabel`, `broader`, …). The
  links from developer terms to concepts will become [SSSOM](https://mapping-commons.github.io/sssom/)
  mappings with standard predicates. Today's relations would map roughly like this:

  | Today (`maps_to` relation) | SKOS mapping predicate |
  |---|---|
  | `same` | `skos:exactMatch` |
  | `close` | `skos:closeMatch` |
  | `narrower` | `skos:narrowMatch` |
  | `broader` | `skos:broadMatch` |
  | `related` | `skos:relatedMatch` |
  | `implements` | none yet: to decide |

  Each mapping keeps its justification, which here is the manual citation.
- Labels will follow [SKOS-XL](https://www.w3.org/TR/skos-reference/skos-xl.html), which makes each
  label a resource of its own (`skosxl:Label`) with its own notes. That keeps a concept separate from
  the words used for it, and each label can record who uses it and where it came from. Labels are
  plain words people actually say (Tim, 2026-12-06).
- The concepts listed in model §4 and the glossary table will move out of prose and into data
  files. The format isn't decided yet: TOML, to match the rest of the repo, or an
  SSSOM TSV.
