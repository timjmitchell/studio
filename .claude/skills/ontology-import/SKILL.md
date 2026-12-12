---
name: ontology-import
description: Brings one published ontology or vocabulary into the repo as local data. Fetches it into the scratchpad, counts and classifies its terms against the studio's concepts, walks Tim through the analysis, and imports only the source, licence and scope he approves into data/ontologies/<id>/. Ends with the run review and an observability record.
when_to_use: Tim types /ontology-import with a source, or asks to analyse, import or mirror a published ontology, taxonomy or value list (SKOS, SSSOM, MusicBrainz, the Music Ontology).
disable-model-invocation: true
argument-hint: "<source id> [url …]"
allowed-tools: Bash(uv run scripts/ontologies.py:*), Bash(uv run scripts/runs.py:*), Read
---

# Importing a published ontology

> - Import nothing until Tim has approved the source, its licence and its scope. The analysis
>   writes nothing to the repo.
> - Write only repo files, on a branch in a worktree. The pull request's diff is the dry run.
> - Download into a new, empty folder in the scratchpad, and parse downloads only through
>   `uv run scripts/ontologies.py`, which runs Python with `-I`.
> - Never edit `data/ontologies/<id>/terms.toml` by hand. Change the scope in the registry and
>   extract again.
> - Talk Tim through the analysis in chat, one question at a time. Do not use a question dialog.

The goal is a local copy of the part of a published vocabulary that the studio's data anchors to:
the original file, a registry entry, and a `terms.toml` that holds only the scope Tim chose, with
its provenance. Done is that data on a branch, an observability record for the run, and a pull
request. The plan behind this skill is
[grounded-capture §1](../../../docs/plans/grounded-capture.md#1-ontology-import).

```text
/ontology-import skos http://www.w3.org/2004/02/skos/core.rdf   # a new source, with its file
/ontology-import skos                                           # a registered source, again
```

| Reads | Path | Required |
|---|---|---|
| The registry | [data/ontologies/sources.toml](../../../data/ontologies/sources.toml) | Yes |
| Earlier runs of this skill | `data/runs/ontology-import/` | Yes, if any |
| Tim's concepts, by group and side | [docs/ontology/concepts.toml](../../../docs/ontology/concepts.toml) | Yes, through `analyse` |
| The four strands | [studio-vocabulary §1](../../../docs/research/studio-vocabulary.md#1-the-funnel) | Yes |
| The domains | [studio-vocabulary §4.1](../../../docs/research/studio-vocabulary.md#41-what-it-covers) | Yes |
| The relations the data uses | [data/README.md §Relations](../../../data/README.md#relations) | Yes |
| The provenance terms | [data/provenance/README.md](../../../data/provenance/README.md) | At step 9 |
| The pilot devices' catalogs | `data/catalogs/` | Once device-capture has written them |

## Steps

1. Run `uv run scripts/ontologies.py list`, and read the earlier records in
   `data/runs/ontology-import/`. A registered source is a re-import: go to step 9 once Tim says
   which scope.
2. Find the source's file URLs and the page where its publisher states the licence. A source with
   two namespaces, such as SKOS and SKOS-XL, gets one id per namespace. When the publisher has
   more than one version, such as a release, a pre-release and a moving main branch, pick the
   one the studio's tools will check against, such as the version a validator pins, and use a
   tag's URL, not a branch's, so the file can't change under the registry.
   When the publisher's site no longer serves the file, look for copies: the namespace's PURL and
   where it redirects, the publisher's code repositories, LOV
   (`lov.linkeddata.es/dataset/lov/vocabs/<prefix>`) and the Wayback Machine's CDX API. Send
   archives a generic User-Agent, keep to their rate limit, and stop when they refuse. Take the
   copy from a repository, pinned by commit, and check it against a copy of what the namespace
   served (a Wayback capture or LOV's harvest) with `uv run scripts/ontologies.py compare A B`. List every place looked and what it gave, and
   record a source that isn't found as not found, without rebuilding it from papers.
3. Run `uv run scripts/ontologies.py fetch --url URL --dest <scratchpad>/ontologies/<id>/` for each
   file. Give each file its own new folder.
4. Run `uv run scripts/ontologies.py analyse FILE [FILE …]`. It gives the counts, the branches of
   the hierarchy, and each term's exact and shared-word matches against Tim's labels. Save its
   output in the scratchpad. To look at one term, run `uv run scripts/ontologies.py show FILE
   TERM`, with its local name or label, rather than reading the download.
5. Classify each term against the four targets: a concept in concepts.toml, by group and side; a
   domain in studio-vocabulary §4.1; a strand in studio-vocabulary §1; and a catalog entry, where
   catalogs exist. Treat the script's matches as candidates, and judge each one.
6. Give each term one judgement. Pick the first case that fits:
   **It anchors a concept or relation the studio already has?** → `matches`.
   **It fills a gap the docs list as missing, such as section kinds, studio actions or feel?** →
   `fills-gap`.
   **It is about labels, notes, mappings, schemes or provenance?** → `mechanics`.
   **None of these?** → `out-of-scope`.
   A term that would be `mechanics` and also anchors a field the studio's data already uses is
   `matches`. For each `mechanics` term, write one line on what the studio would use it for, such
   as "hiddenLabel: misspellings search should still find", so Tim can pick terms, not a bucket.
   A source that is machinery the studio adopts, such as SSSOM for mappings, is all `mechanics`.
   Fields the studio's data uses for the same job are interim, and the source replaces them, so
   they are what converts, not `matches`. Sort such a source's terms into groups by what the
   studio would do with them, and report the groups.
   For a source of domain terms, such as instruments, whose terms are values of one of Tim's
   concepts, judge `matches` against what the studio actually names: the notes, the song docs and
   the device data, as well as concepts.toml. Those are notes, not curated vocabulary, until the
   controlled vocabulary is built from the published terms and the device entities. So the
   judgements inform the scope, and don't cut it: say which terms curation would look at first,
   and recommend the scope on its own merits.
7. Read the licence statement, and note the licence's name, its URL and what it allows. The repo
   is public, so note what the licence asks of a copy that is redistributed, such as a link, a
   copyright notice or the document's status. When the original file also holds parts under
   another licence, such as MusicBrainz's tags and annotations in its CC0 dump, say so in the
   report, ask Tim whether to keep the file unmodified, and cover each licence in the NOTICE.
   When neither the file nor its specification states a licence, look for the licence its
   repository or project declares, such as a SourceForge project's, and say how coarse it is.
   Offer Tim three choices: import the file under that licence, keep only `terms.toml`, or skip
   the source.
8. Report to Tim in chat, one question at a time, and wait for his answer to each:
   1. what kind of source it is, machinery for vocabularies (labels, mappings, provenance) or
      terms of a domain (music, instruments, the studio), and what importing it lets the studio's
      data or checks do;
   2. the counts by kind and by judgement. For a source of domain terms, report the judgements as
      where curation would start, not as a share of the source in scope;
   3. examples of each judgement. For a source with a hierarchy, also trace one or two of the
      items the studio names through it with `uv run scripts/ontologies.py show FILE TERM`,
      which prints every chain of parents to the top, so Tim can judge the source's own
      structure;
   4. the collisions: each term whose label is also one of Tim's labels, or shares a word with
      one, but means something else, and would appear without its namespace prefix (the `skos:`
      in `skos:note`). In data the namespace prefix settles it, and in prose say "SKOS note" or
      "SKOS notation". A field name written as a bare key, such as SSSOM's `confidence`, is
      settled by the file it's in. Propose no renames for these. Put each collision to Tim as a
      question, because a term that looks like a collision may be his concept with a shorter value
      list, as `keys:mode` is;
   5. the source and its licence;
   6. your recommended scope: the whole source, a named subset (some branches, or the named
      terms), matches only, or skip. Write it in the scope grammar of
      `uv run scripts/ontologies.py extract`, such as `terms:Concept,prefLabel`, and check it
      with `uv run scripts/ontologies.py extract FILE --scope …`, a dry run that lists the terms
      it selects and writes nothing. Name each concepts.toml `match` under the source's prefix
      that the scope leaves out, so Tim can add it or leave it unresolved.

   Stop here until Tim approves the source, the licence and a scope. When he skips the source,
   go to step 11.
9. Import the approved scope:
   1. Add the source's `[[ontology]]` entry to the registry, with every field the registry's
      header lists, and Tim's scope.
   2. Run `uv run scripts/ontologies.py fetch ID`. It keeps the original file in
      `data/ontologies/<id>/`.
   3. Write `data/ontologies/<id>/NOTICE` with what the licence asks of a redistributed copy,
      before you extract, so `terms.toml` points to it.
   4. Run `uv run scripts/ontologies.py extract ID --run run:ontology-import/<date>-<target>`, with
      the run id of this run's record.
   5. Read `terms.toml`, and confirm it holds the terms of the scope and nothing else.
   6. Commit the import on its own.
10. Ask Tim whether to keep the analysis. When he says yes, save it to
    `docs/research/ontologies/<id>-analysis.md`, with your judgements added to the script's table.
    For a source with hundreds of terms, keep the judged rows that aren't `out-of-scope`,
    summarise the rest, and give the `analyse ID` command that regenerates the full table. Give
    the analysis a section for the decisions Tim made about his own vocabulary during the
    walk-through, such as a definition or an open question, and one for the corrections it found
    for concepts.toml. Change neither concepts.toml nor the ontology model in this step.
    Sources found and judged together, such as one publisher's family, share one file.
11. Follow the run review in [run-review.md](../_includes/run-review.md). Its target is the first
    source's id. Add these lines to the record's `rec` list:
    - your recommended scope for each source. It is `acted`, with the import's commit, when Tim
      chose it. It is `declined`, with his choice in `why`, when he chose differently;
    - the scope Tim chose instead, as its own `acted` line with the import's commit.
12. Run `uv run scripts/check.py`, push the branch, and open a pull request for Tim.
