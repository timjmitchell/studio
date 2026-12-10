# Device vocabularies

Each file here lists one device's own terms for concepts that several devices share (see
[device-catalogs.md](../device-catalogs.md)). Together the files make up the solution layer
described in [model §4.1a](../model.md#41a-reference-and-solution-architecture-layers). Each
term has exactly one meaning, and it cites where the developer defines it. Each term maps to one
or more reference concepts in [concepts.toml](../concepts.toml). A file is named with the
device's id, which is also its inventory id.

These mappings will be exported as SSSOM, one mapping set per device. The readable
[glossary](../glossary.md) is generated from these files with `uv run scripts/vocab.py
glossary`, and `uv run scripts/vocab.py check` finds mappings to unknown concepts.

```toml
device = "superior-drummer-3"
developer = "Toontrack"
manual = "data/manuals/plugins/Superior-Drummer-3-Manual.md"

[[term]]
term = "Song Track"                 # exactly as the developer writes it
alt_forms = []                      # other spellings the developer uses (CUE 1–4), optional
applies_to = ""                     # models or versions it applies to, optional
meaning = "…"                       # one line; the source has the rest
source = "data/manuals/…#L1601"     # a manual location, or "observed: <file>" for undocumented formats
section = "§9.3.8"                  # the manual's own section number, optional
proof = "👁"                        # only for observed terms
maps_to = [{ concept = "track", relation = "same", note = "" }]
```

The relations follow the SKOS mapping predicates:

| relation | SKOS | Meaning |
|---|---|---|
| `same` | `skos:exactMatch` | The term means the concept |
| `close` | `skos:closeMatch` | Near enough to use for the concept, with a difference worth a note |
| `narrower` | `skos:narrowMatch` | The term is a kind of the concept |
| `broader` | `skos:broadMatch` | The term covers more than the concept |
| `related` | `skos:relatedMatch` | Connected, but neither is a kind of the other |

An agent that needs more than the one-line meaning looks the term up at its source: the
manual through the kb skill, or the web when the manual doesn't cover it.
