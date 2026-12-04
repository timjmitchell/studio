# ontology/: the studio model and vocabulary

> 🚧 **Under construction.** This is working material. The concepts, terms and file formats
> here will change. The entry-point READMEs don't link here on purpose.

This folder holds the **ontology** work: a shared way to name and relate everything in the
studio (gear, signals, mixes, songs, sessions) so an agent can go from what Tim says
("give the wedge its own mix") to what a device actually does (UA *Cue 3*, *Cue Mirror to*
Line 3-4).

## What's here

| File | What it is |
|---|---|
| [model.md](model.md) | The conceptual model: principles, concepts, entities and the cascade from intent to execution. Draft v0.4 |
| [glossary.md](glossary.md) | Vendor terms (UA, Logic, Ableton, Boss), exact and cited to their manuals, each mapped to a reference concept |

Related research stays in [docs/research/](../research/):

- [Studio Ontology Framework](../research/papers/Fazekas-Sandler-2011-Studio-Ontology-Framework.md) (Fazekas & Sandler, 2011): prior art behind model v0.3
- [Substrate-space mapping](../research/substrate-space-mapping.md): an exercise fitting the model to SemOps' reference / solution / data layers
- [Named techniques](../research/named-techniques.md): seed log for the model's Technique entity

## Where it's heading

- **"Glossary" becomes "vocabulary".** There will be one vocabulary with two layers. The
  **reference** layer holds generic concepts (*monitor mix*, *main mix*, *submix*). The
  **solution** layer holds each product's exact terms (UA *Cue*, Boss *Patch*).
- **SKOS and SSSOM terms.** Reference concepts will be described with
  [SKOS](https://www.w3.org/TR/skos-reference/) (`prefLabel`, `altLabel`, `broader`, …). The
  links from vendor terms to concepts will become [SSSOM](https://mapping-commons.github.io/sssom/)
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
- **Files, not just prose.** The concepts listed in model §4 and the glossary table will move
  into data files. The format isn't decided yet: TOML, to match the rest of the repo, or an
  SSSOM TSV.
