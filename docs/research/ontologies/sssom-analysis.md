# SSSOM and semapv analysis

This is the analysis behind the 2026-12-11 import of the SSSOM schema and the Semantic Mapping
Vocabulary (semapv), from session SB of
[grounded-capture §1](../../plans/grounded-capture.md#1-ontology-import). Tim approved the
sources, their licences and the scopes on 2026-12-11. The imported data is in
[data/ontologies/sssom/](../../../data/ontologies/sssom/) and
[data/ontologies/semapv/](../../../data/ontologies/semapv/), and the run's record is
`data/runs/ontology-import/2026-12-11-sssom.toml`.

## 1. What the sources are

Both sources are machinery for vocabularies, not terms of a domain. SSSOM is the format for a
mapping: a subject, a predicate and an object, with a required justification and optional
author, reviewer, confidence and comment fields. semapv supplies the values the justification
takes, and the values of the preprocessing and similarity fields.

Importing them lets `vocab.py check` validate the studio's mapping sets in phase 2 of the
[plans](../../plans/mappings-and-coverage.md#1-mappings-in-sssom). It can check that each set has
SSSOM's required fields, uses only the fields the studio adopted, and gives a justification from
the allowed list.

SSSOM maps any two terms with a declared prefix, so it covers internal mappings as well as
published ones. For example, a set can map the catalog entry `uad-console:cue` to the concept
`studio:monitor-mix`, with `skos:closeMatch` as the predicate and
`semapv:ManualMappingCuration` as the justification.

## 2. Files and versions

SSSOM publishes its schema only as LinkML YAML, so `scripts/ontologies.py` gained a LinkML reader
in this session. The repository also has JSON-LD and SHACL files, but no OWL.

| Source | File | Version imported | Licence |
|---|---|---|---|
| SSSOM | `src/sssom_schema/schema/sssom_schema.yaml` in github.com/mapping-commons/sssom | Tag v1.1.0a6 (2026-11-22), the same bytes as master on 2026-12-11 | BSD 3-Clause, from the repository's LICENSE and its README |
| semapv | `semapv.owl` in github.com/mapping-commons/semantic-mapping-vocabulary | Tag v2026-06-02, with the same terms as main | CC0 1.0, from the ontology header |

The import uses SSSOM 1.1.0a6 rather than the 1.0.0 release, because the `sssom` validator
(0.4.23), which phase 2 runs, pins `sssom-schema==1.1.0a6`. Version 1.1 adds to 1.0 and removes
nothing.

| | v1.0.0 (2024-08-09) | v1.1.0a6 |
|---|---|---|
| Classes | 8 | 9, adding `Versionable` |
| Fields | 72 | 81 |
| Required fields | `mapping_set_id`, `mapping_justification`, `predicate_id`, `mapping_registry_id` | The same |
| Justification values | 9 | 20, adding `MappingInversion`, `StructuralMatching`, `InstanceBasedMatching`, `BackgroundKnowledgeBasedMatching`, the four machine-learning kinds, `LLMBasedMatching`, `AgentBasedMatching` and `BoundedPathMatching` |

The fields 1.1 adds are `cardinality_scope`, `derived_from`, `mapping_set_confidence`,
`mapping_tool_id`, `record_id`, `review_date`, `reviewer_agreement` and `sssom_version`.

## 3. Judgements

Every term of both sources is `mechanics`, because a mapping vocabulary is about mappings
throughout. The first pass judged eight SSSOM fields as matches, because the vocab files' `maps_to`
and concepts.toml's `match` already use them. Tim pointed out that those fields are interim,
written while data was being collected, and that adopting SSSOM replaces them. They are what
converts, not anchors. The use groups below are what separate the terms.

| Group | SSSOM terms | Imported | Studio use |
|---|---|---|---|
| core | 18 | 18 | The triple, the required fields, the prefixes, `NoTermFound`, `predicate_modifier`, `record_id`, and the eight fields the interim ones convert into |
| provenance | 22 | 20 | Who proposed and reviewed a mapping, when, how sure, under what licence, and the pull request that decided it |
| description | 14 | 13 | Labels, types, sources and their versions, and cardinality |
| matching | 12 | 12 | How a script or agent found a candidate, which feeds the curation measure |
| registry | 24 | 0 | A public commons of many sets, extension slots and metamodel internals. None is needed |

| Group | semapv terms | Imported | Studio use |
|---|---|---|---|
| justification | 21 | 21 | The values of `mapping_justification`, and their parent `Matching` |
| preprocessing | 14 | 14 | The values of `subject_preprocessing` and `object_preprocessing` |
| similarity | 11 | 11 | The values of `similarity_measure` |
| pipeline | 10 | 0 | Blocking, post-processing and the roots, which serve bulk matching pipelines |
| cross-species | 6 | 0 | Biology |

The script found no exact label matches with concepts.toml. Its shared-word matches are noise,
such as `mapping_set_*` against the alt label "where it was set".

## 4. Collisions

These SSSOM fields are written as bare keys in a mapping set, so their names can meet Tim's. Tim
judged all four settled by the file or the context on 2026-12-11, and none is renamed.

- The inventory's connections use `confidence` for how an edge is known (declared, observed or
  tested), and SSSOM uses it for a number from 0 to 1.
- SSSOM spells `license` the US way, and the ontology registry spells it `licence`. Mapping sets
  use SSSOM's spelling.
- "Mapping" in prose also means control and MIDI mappings.
- `subject_source_version` and `mapping_set_version` share the word "version" with song versions.

## 5. Scope

The recommended scope was a named subset of each source, and Tim chose it.

- SSSOM brings in 63 of 90 terms: the core, provenance, description and matching groups, and five
  of 1.1's new fields. It leaves out the registry and extension terms,
  `mapping_set_confidence`, `reviewer_agreement` and `cardinality_scope`. The import also acts
  as an allow-list for the fields the studio's mapping sets use.
- semapv brings in 46 of 62 terms: `branch:Matching`, `terms:MappingReview`,
  `branch:Normalization` and `branch:SimilarityMeasure`. Every one of SSSOM's 20 justification
  values resolves to an imported semapv term.

## 6. SSSOM terms

The definitions come from `uv run scripts/ontologies.py analyse` on v1.1.0a6, cut at 140
characters.

| Term | Kind | Definition | Group | Studio use | Imported |
|---|---|---|---|---|---|
| `sssom:ExtensionDefinition` | class | A definition of an extension (non-standard) slot. | registry | custom slots, e.g. studio:implements? (predicates are ids, so not needed) | no |
| `sssom:Mapping` | class | Represents an individual mapping between a pair of entities. | core | converts the interim `maps_to`/`match` field: a maps_to or match entry is one mapping | yes |
| `sssom:MappingRegistry` | class | A registry for managing mapping sets. It holds a set of mapping set references, and can import other registries. | registry | a commons of many sets; not needed | no |
| `sssom:MappingSet` | class | Represents a set of mappings. | core | converts the interim `maps_to`/`match` field: a vocab file (one per device) is one mapping set | yes |
| `sssom:MappingSetReference` | class | A reference to a mapping set. It allows to augment mapping set metadata from the perspective of the registry, for example, providing conf… | registry |  | no |
| `sssom:NoTermFound` | class | sssom:NoTermFound can be used in place of a subject_id or object_id when the corresponding entity could not be found. It SHOULD be used i… | core | a device term with no concept yet: what the coverage check counts | yes |
| `sssom:Prefix` | class |  | core | an entry of curie_map | yes |
| `sssom:Propagatable` | class | Metamodel extension class to describe slots whose value can be propagated down from the MappingSet class to the Mapping class. | registry | metamodel | no |
| `sssom:Versionable` | class | Metamodel extension class to manage slots that may not exist in all versions of the model. | registry | metamodel | no |
| `sssom:added_in` | property | The version of the specification in which the slot was added. If not specified, the slot must be assumed to have been added in version 1.0. | registry | metamodel | no |
| `sssom:author_id` | property | Identifies the persons or groups responsible for asserting the mappings. Recommended to be a list of ORCIDs or otherwise identifying URIs. | provenance | the agent or Tim who proposed it | yes |
| `sssom:author_label` | property | A string representing the author of this mapping. This should only be used in the absence of a proper semantic identifier (which would be… | provenance | name when no id | yes |
| `sssom:cardinality_scope` | property | A list of mapping slots that define the scope for the value found in the mapping_cardinality slot. Mappings are considered to belong to t… | description | which fields scope a cardinality | no |
| `sssom:comment` | property | Free text field containing either curator notes or text generated by tool providing additional informative information. | core | converts the interim `maps_to`/`match` field: note | yes |
| `sssom:confidence` | property | A value assigned by the creator of the mapping to denote the creator's confidence or estimated probability that the mapping record is cor… | provenance | the agent's confidence, for review order | yes |
| `sssom:creator_id` | property | Identifies the persons or groups responsible for the creation of the mapping. The creator is the agent that put the mapping in its publis… | provenance | who wrote the set file | yes |
| `sssom:creator_label` | property | A string representing the creator of this mapping. This should only be used in the absence of a proper semantic identifier (which would b… | provenance |  | yes |
| `sssom:curation_rule` | property | A curation rule is a (potentially) complex condition executed by an agent that led to the establishment of a mapping. Curation rules ofte… | matching | a rule an agent applied | yes |
| `sssom:curation_rule_text` | property | A curation rule is a (potentially) complex condition executed by an agent that led to the establishment of a mapping. Curation rules ofte… | matching |  | yes |
| `sssom:curie_map` | property | A dictionary that contains prefixes as keys and their URI expansions as values. | core | declares studio:, uad-console:, mo: … so every id resolves | yes |
| `sssom:derived_from` | property | A set of identifiers referring to mappings (i.e., subject-predicate-object-predicate modifier quadruple) that were used to derive this ma… | provenance | the mappings this one was derived from | yes |
| `sssom:documentation` | property | A URL to the documentation of this mapping commons. | registry |  | no |
| `sssom:extension_definitions` | property | A list that defines the extension slots used in the mapping set. | registry |  | no |
| `sssom:homepage` | property | A URL to a homepage of this mapping commons. | registry |  | no |
| `sssom:imports` | property | A list of registries that should be imported into this one. | registry |  | no |
| `sssom:issue_tracker` | property | A URL location of the issue tracker for this entity. | registry |  | no |
| `sssom:issue_tracker_item` | property | The issue tracker item discussing this mapping. | provenance | the PR that decided it | yes |
| `sssom:last_updated` | property | The date this reference was last updated. | registry |  | no |
| `sssom:license` | property | A url to the license of the mapping. In absence of a license we assume no license. | provenance | the set's licence (repo is public) | yes |
| `sssom:local_name` | property | The local name assigned to file that corresponds to the downloaded mapping set. | registry |  | no |
| `sssom:mapping_cardinality` | property | A value indicating whether the subject (respectively object) of this mapping record is present in other records involving a different obj… | description | 1:n checks: one cue term to many concepts | yes |
| `sssom:mapping_date` | property | The date the mapping was asserted. This is different from the date the mapping was published or compiled in a SSSOM file. | provenance | when asserted | yes |
| `sssom:mapping_justification` | property | A mapping justification is an action (or the written representation of that action) of showing a mapping to be right or reasonable. | core | required: how the mapping was made (semapv) | yes |
| `sssom:mapping_provider` | property | URL pointing to the source that provided the mapping, for example an ontology that already contains the mappings, or a database from whic… | description |  | yes |
| `sssom:mapping_registry_description` | property | The description of a mapping registry. | registry |  | no |
| `sssom:mapping_registry_id` | property | The unique identifier of a mapping registry. | registry |  | no |
| `sssom:mapping_registry_title` | property | The title of a mapping registry. | registry |  | no |
| `sssom:mapping_set_confidence` | property | Mapping-set level confidence is assigned by the creator of the mapping set to indicate their overall confidence in the correctness (i.e.,… | provenance | the creator's confidence in a whole set | no |
| `sssom:mapping_set_description` | property | A description of the mapping set. | provenance | what the set covers | yes |
| `sssom:mapping_set_group` | property | Set by the owners of the mapping registry. A way to group related mapping sets for example for UI purposes. | registry |  | no |
| `sssom:mapping_set_id` | property | A globally unique identifier for the mapping set (not each individual mapping). Should ideally be resolvable. | core | required: the set's id | yes |
| `sssom:mapping_set_references` | property | A list of mapping set references. | registry |  | no |
| `sssom:mapping_set_source` | property | A mapping set or set of mapping set that was used to derive the mapping set. | provenance | a set derived from another (vocab maps_to conversion) | yes |
| `sssom:mapping_set_title` | property | The display name of a mapping set. | provenance | display name | yes |
| `sssom:mapping_set_version` | property | A version string for the mapping. | provenance |  | yes |
| `sssom:mapping_source` | property | The mapping set this mapping was originally defined in. mapping_source is used for example when merging multiple mapping sets or deriving… | provenance | after merging sets | yes |
| `sssom:mapping_tool` | property | A reference to the tool or algorithm that was used to generate the mapping. Should be a URL pointing to more info about it, but can be fr… | matching | scripts/ontologies.py analyse, an agent | yes |
| `sssom:mapping_tool_id` | property | The ID (entity reference) of the tool or algorithm that was used to generate the mapping. | matching | the tool or algorithm, as an id | yes |
| `sssom:mapping_tool_version` | property | Version string that denotes the version of the mapping tool used. | matching | commit | yes |
| `sssom:mappings` | property | A list of mapping objects (also known as “mapping records”). Mapping objects within such a list are always independent of each other and,… | core | the list of mappings in a set | yes |
| `sssom:match_string` | property | String that is shared by subj/obj. It is recommended to indicate the fields for the match using the object and subject_match_field slots. | matching | the shared word analyse found | yes |
| `sssom:mirror_from` | property | A URL location from which to obtain a resource, such as a mapping set. | registry |  | no |
| `sssom:object_category` | property | The conceptual category to which the object belongs to. This can be a string denoting the category or a term from a controlled vocabulary… | description | concept group | yes |
| `sssom:object_id` | property | The ID of the object of the mapping. | core | converts the interim `maps_to`/`match` field: concept / match term | yes |
| `sssom:object_label` | property | The label of object of the mapping. | description | the concept's label | yes |
| `sssom:object_match_field` | property | A list of properties, annotations or attributes related to the object that was used to establish the match. This property is recommended … | matching |  | yes |
| `sssom:object_preprocessing` | property | Method of preprocessing applied to the fields of the object. If different preprocessing steps were performed on different fields, it is r… | matching |  | yes |
| `sssom:object_source` | property | URI of vocabulary or identifier source for the object. | description | concepts.toml / mo / … | yes |
| `sssom:object_source_version` | property | Version IRI or version string of the source of the object term. | description |  | yes |
| `sssom:object_type` | property | The type of entity that is being mapped. | description |  | yes |
| `sssom:other` | property | Pipe separated list of key value pairs for properties not part of the SSSOM spec. Can be used to encode additional provenance data. NOTE.… | provenance | escape hatch for non-SSSOM keys | yes |
| `sssom:predicate_id` | property | The ID of the predicate or relation that relates the subject and object of this match. | core | converts the interim `maps_to`/`match` field: relation (same→skos:exactMatch …) | yes |
| `sssom:predicate_label` | property | The label of the predicate/relation of the mapping. | description |  | yes |
| `sssom:predicate_modifier` | property | A modifier for negating the predicate. See https://github.com/mapping-commons/sssom/issues/40 for discussion | core | Not: assert a cue is NOT the main mix, the collisions | yes |
| `sssom:predicate_type` | property | The type of the predicate used to map the subject and object entities. | description |  | yes |
| `sssom:prefix_name` | property |  | core | curie_map key | yes |
| `sssom:prefix_url` | property |  | core | curie_map value | yes |
| `sssom:propagated` | property | Indicates whether a slot can be propagated from a mapping down to individual mappings. | registry | metamodel | no |
| `sssom:property` | property | The property associated with the extension slot. It is intended to provide a non-ambiguous meaning to the slot (contrary to the slot_name… | registry |  | no |
| `sssom:publication_date` | property | The date the mapping was published. This is different from the date the mapping was asserted. | provenance |  | yes |
| `sssom:record_id` | property | A unique identifier for a mapping record, that is for an instance of the Mapping class (in the SSSOM/TSV serialisation, this corresponds … | core | a stable id per mapping, so a run record can cite it | yes |
| `sssom:registry_confidence` | property | This value is set by the creator/maintainer of the mapping registry and reflects the confidence the mapping registry has in the correctne… | registry |  | no |
| `sssom:review_date` | property | The date the mapping was reviewed. This is different from the date the mapping was asserted and published. If this field is used in a map… | provenance | when Tim reviewed it | yes |
| `sssom:reviewer_agreement` | property | A value assigned by the reviewer of the mapping to denote their confidence that the mapping record is correct. A value of 1.0 means the r… | provenance | a reviewer's own confidence; for many reviewers | no |
| `sssom:reviewer_id` | property | Identifies the persons or groups that reviewed and confirmed the mapping. Recommended to be a list of ORCIDs or otherwise identifying URIs. | core | converts the interim `maps_to`/`match` field: status reviewed means Tim reviewed it | yes |
| `sssom:reviewer_label` | property | A string representing the reviewer of this mapping. This should only be used in the absence of a proper semantic identifier (which would … | provenance | name when no id | yes |
| `sssom:see_also` | property | A URL specific for the mapping instance. E.g. for kboom we have a per-mapping image that shows surrounding axioms that drive probability.… | provenance | link to the manual line | yes |
| `sssom:similarity_measure` | property | The measure used for computing a similarity score. This field is meant to be used in conjunction with the similarity_score field, to docu… | matching | StringEquality / token based | yes |
| `sssom:similarity_score` | property | A score between 0 and 1 to denote the similarity between two entities, where 1 denotes equivalence, and 0 denotes disjointness. The score… | matching |  | yes |
| `sssom:slot_name` | property | The name of the extension slot. | registry |  | no |
| `sssom:sssom_version` | property | The version of the SSSOM specification a mapping set is compliant with. | provenance | the spec version a set follows | yes |
| `sssom:subject_category` | property | The conceptual category to which the subject belongs to. This can be a string denoting the category or a term from a controlled vocabular… | description | kind of device term | yes |
| `sssom:subject_id` | property | The ID of the subject of the mapping. | core | converts the interim `maps_to`/`match` field: the vocab term (term) | yes |
| `sssom:subject_label` | property | The label of subject of the mapping. | description | the device's own words | yes |
| `sssom:subject_match_field` | property | A list of properties, annotations or attributes related to the subject that was used to establish the match. This property is recommended… | matching | which label field matched | yes |
| `sssom:subject_preprocessing` | property | Method of preprocessing applied to the fields of the subject. If different preprocessing steps were performed on different fields, it is … | matching | semapv normalisation steps analyse ran | yes |
| `sssom:subject_source` | property | URI of vocabulary or identifier source for the subject. | core | converts the interim `maps_to`/`match` field: the vocab file's device | yes |
| `sssom:subject_source_version` | property | Version IRI or version string of the source of the subject term. | description | the device version the term is from | yes |
| `sssom:subject_type` | property | The type of entity that is being mapped. | description | skos concept, owl class … | yes |
| `sssom:type_hint` | property | Expected type of the values of the extension slot. | registry |  | no |

## 7. semapv terms

The definitions come from `uv run scripts/ontologies.py analyse` on v2026-06-02, cut at 140
characters.

| Term | Kind | Definition | Group | Studio use | Imported |
|---|---|---|---|---|---|
| `semapv:AgentBasedMatching` | class | A matching process in which an autonomous agent plans and executes a multi-step workflow — typically involving tool use, retrieval, inter… | justification | a `mapping_justification` value from SSSOM 1.1 | yes |
| `semapv:BackgroundKnowledgeBasedMatching` | class | A matching process that exploits background knowledge from external resources, commonly referred to as background knowledge resources. Th… | justification | a `mapping_justification` value from SSSOM 1.1 | yes |
| `semapv:BlankNormalisation` | class | A normalization technique replacing all blank characters, such as space, tabulation, carriage return (or sequences of these) into a singl… | preprocessing | a `subject_preprocessing` value | yes |
| `semapv:Blocking` | class | A mapping activity that, given two sets of input entities, produces a reduced set of candidate entity pairs likely to match — favouring r… | pipeline | bulk matching pipelines; no studio use | no |
| `semapv:BoundedPathMatching` | class | A structural matching process based on the comparison of the matched super- and subclass paths (up to a bounded depth) of two candidate e… | justification | a `mapping_justification` value from SSSOM 1.1 | yes |
| `semapv:CardinalityFiltering` | class |  | pipeline | bulk matching pipelines; no studio use | no |
| `semapv:CaseNormalization` | class | A normalization technique converting each alphabetic character in a string to their lower case counterpart. | preprocessing | analyse lower-cases labels | yes |
| `semapv:CompositeMatching` | class | A matching process based on multiple, possibly intertwined, matching approaches. | justification | a `mapping_justification` value in SSSOM 1.0 and 1.1 | yes |
| `semapv:DiacriticsSuppression` | class | A normalization technique replacing diactritic signs (e.g. accents, hats) with their most frequent replacements. | preprocessing | a `subject_preprocessing` value | yes |
| `semapv:DigitSuppression` | class | A normalization technique removing all numbers in a string. | preprocessing | a `subject_preprocessing` value | yes |
| `semapv:EditDistance` | class |  | similarity | a `similarity_measure` value | yes |
| `semapv:EmbeddingBasedBlocking` | class | A blocking process in which entities are encoded independently as vector embeddings and candidate pairs are produced by nearest-neighbour… | pipeline | bulk matching pipelines; no studio use | no |
| `semapv:EmbeddingBasedMatching` | class | A machine learning-based matching process in which matches are identified by comparing learned vector representations (embeddings) of ent… | justification | a `mapping_justification` value from SSSOM 1.1 | yes |
| `semapv:GraphRepresentationLearningBasedMatching` | class | An embedding-based matching process in which matches are identified by comparing learned vector representations that encode the structura… | justification | a `mapping_justification` value from SSSOM 1.1 | yes |
| `semapv:HammingDistance` | class |  | similarity | a `similarity_measure` value | yes |
| `semapv:InstanceBasedMatching` | class | A matching process based on individual representations (or instances). | justification | a `mapping_justification` value from SSSOM 1.1 | yes |
| `semapv:LLMBasedMatching` | class | A machine learning-based matching process in which a large language model determines matches between entities, typically through single-s… | justification | a `mapping_justification` value from SSSOM 1.1 | yes |
| `semapv:LanguageBasedSimilarityMeasure` | class |  | similarity | a `similarity_measure` value | yes |
| `semapv:Lemmatization` | class | The process of reducing the different forms of a word to one single form. | preprocessing | a `subject_preprocessing` value | yes |
| `semapv:LevenshteinEditDistance` | class |  | similarity | a `similarity_measure` value | yes |
| `semapv:LexicalMatching` | class | A matching process based on a lexical comparison between one or more syntactic features of the subject with one or more syntactic feature… | justification | a `mapping_justification` value in SSSOM 1.0 and 1.1 | yes |
| `semapv:LexicalSimilarityThresholdMatching` | class | A lexical matching process based on a minimum threshold of a score from a comparison based on a lexical similarity algorithm. | justification | a `mapping_justification` value in SSSOM 1.0 and 1.1 | yes |
| `semapv:LinkStripping` | class | A normalization technique replacing specific links between words, such as apostrophes, dashes, underscore, etc into dashes or blanks. | preprocessing | a `subject_preprocessing` value | yes |
| `semapv:LogicalConsistencyFiltering` | class |  | pipeline | bulk matching pipelines; no studio use | no |
| `semapv:LogicalReasoning` | class | A matching process based on the inferences made by a logical reasoner. | justification | a `mapping_justification` value in SSSOM 1.0 and 1.1 | yes |
| `semapv:MachineLearningBasedMatching` | class | A matching process in which matches between entities are predicted by machine learning models trained on labelled data or learned represe… | justification | a `mapping_justification` value from SSSOM 1.1 | yes |
| `semapv:ManualMappingCuration` | class | A matching process that is performed by a human agent and is based on human judgement and domain knowledge. | justification | a `mapping_justification` value in SSSOM 1.0 and 1.1 | yes |
| `semapv:Mapping` | class | A triple <s,p,o> comprising a subject entity s, an object entity o and a mapping predicate p. | pipeline | bulk matching pipelines; no studio use | no |
| `semapv:MappingActivity` | class | A process that relates to the creation, confirmation, rejection or curation of a mapping. | pipeline | bulk matching pipelines; no studio use | no |
| `semapv:MappingChaining` | class | A matching process based on the traversing of multiple mappings. | justification | a `mapping_justification` value in SSSOM 1.0 and 1.1 | yes |
| `semapv:MappingInversion` | class | A matching process based on the inverting or flipping of the subject with the object of a mapping in accordance with the semantics of the… | justification | a `mapping_justification` value from SSSOM 1.1 | yes |
| `semapv:MappingReview` | class | A process that is concerned with determining if a mapping “candidate” (otherwise determined) is reasonable/correct. | justification | a `mapping_justification` value in SSSOM 1.0 and 1.1 | yes |
| `semapv:Matching` | class | An process that results in a mapping between a subject and an object entity. | justification | the parent of the justification values | yes |
| `semapv:MatchingPostProcessing` | class | A process applied to a set of mappings, usually with the intention of changing it. | pipeline | bulk matching pipelines; no studio use | no |
| `semapv:MatchingPreprocessing` | class | A preliminary processing of inputs prior to performing matching. | pipeline | bulk matching pipelines; no studio use | no |
| `semapv:Normalization` | class | A family of preprocessing techniques for reducing strings to be compared to a common format. | preprocessing | a `subject_preprocessing` value | yes |
| `semapv:PunctuationElemination` | class | A normalization technique removing all punctation characters from a string. | preprocessing | a `subject_preprocessing` value | yes |
| `semapv:RegexRemoval` | class | A preprocessing method transforming a string by matching a regular expression and then removing that match. | preprocessing | a `subject_preprocessing` value | yes |
| `semapv:RegexReplacement` | class | A preprocessing method transforming a string by matching a regular expression and then replacing that match with a specified substitution… | preprocessing | a `subject_preprocessing` value | yes |
| `semapv:SemanticSimilarityThresholdMatching` | class | A matching process based on a minimum threshold of a score from a comparison based on a semantic similarity algorithm. | justification | a `mapping_justification` value in SSSOM 1.0 and 1.1 | yes |
| `semapv:SimilarityMeasure` | class | A technique for determining a score that characterises the similarity between two entities. | similarity | a `similarity_measure` value | yes |
| `semapv:StableMarriageFiltering` | class |  | pipeline | bulk matching pipelines; no studio use | no |
| `semapv:Stemming` | class | The process of reducing a word to its word stem. | preprocessing | a `subject_preprocessing` value | yes |
| `semapv:StopWordRemoval` | class | A preprocessing method transforming a string by removing a list of stop words. | preprocessing | analyse drops stop words | yes |
| `semapv:StringBasedSimilarityMeasure` | class | A similarity measure based on the comparison of strings. | similarity | a `similarity_measure` value | yes |
| `semapv:StringEquality` | class | A string-based similarity measure which involves determining if two strings associated with mapping entities are equal. | similarity | analyse's exact match | yes |
| `semapv:StructuralMatching` | class | Structural matching does not involve looking at "values" of properties. | justification | a `mapping_justification` value from SSSOM 1.1 | yes |
| `semapv:SubstringSimilarity` | class |  | similarity | a `similarity_measure` value | yes |
| `semapv:SubstringTest` | class |  | similarity | a `similarity_measure` value | yes |
| `semapv:TermExtraction` | class |  | preprocessing | a `subject_preprocessing` value | yes |
| `semapv:ThresholdFiltering` | class |  | pipeline | bulk matching pipelines; no studio use | no |
| `semapv:TokenBasedDistance` | class |  | similarity | close to analyse's shared-word match | yes |
| `semapv:Tokenization` | class |  | preprocessing | analyse splits labels into words | yes |
| `semapv:TransformerBasedMatching` | class | An embedding-based matching process that uses transformer models to produce contextual vector representations of entity features for simi… | justification | a `mapping_justification` value from SSSOM 1.1 | yes |
| `semapv:UnspecifiedMatching` | class | A matching process based on an unspecified comparison. | justification | a `mapping_justification` value in SSSOM 1.0 and 1.1 | yes |
| `semapv:crossSpeciesBroadMatch` | property | A match where the subject is considered analogous to the subject in a different taxonomic grouping, but the object refers to a broader co… | cross-species | biology; no studio use | no |
| `semapv:crossSpeciesCloseMatch` | property | A match where the subject and the object belong in different taxonomic groupings, but refer to concepts similar enough that they can be u… | cross-species | biology; no studio use | no |
| `semapv:crossSpeciesExactMatch` | property | A match where the subject is considered analogous to the object in a different taxonomic grouping. | cross-species | biology; no studio use | no |
| `semapv:crossSpeciesNarrowMatch` | property | A match where the subject is considered analogous to the subject in a different taxonomic grouping, but the object refers to a narrower c… | cross-species | biology; no studio use | no |
| `semapv:isomorphicMatch` | property | A match where the subject is isomorphic to the object, i.e. considered of identical or similar form, shape, or structure. | cross-species | biology; no studio use | no |
| `semapv:nGramSimilarity` | class |  | similarity | a `similarity_measure` value | yes |
| `semapv:nonIsomorphicMatch` | property | A match where the subject cannot be considered isomorphic to the object, i.e. considered of identical or similar form, shape, or structur… | cross-species | biology; no studio use | no |
