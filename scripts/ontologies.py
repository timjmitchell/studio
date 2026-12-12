# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib>=7,<8", "pyyaml>=6,<7"]
# ///
"""Fetch, analyse and extract published ontologies into data/ontologies/.

The registry is data/ontologies/sources.toml, with one [[ontology]] per source. Each source keeps
its original download in data/ontologies/<id>/, beside the terms.toml that `extract` writes from
it. The plan is docs/plans/grounded-capture.md §1, and the skill that drives this script is
.claude/skills/ontology-import/SKILL.md.

Usage:
    uv run scripts/ontologies.py list
        list the registry
    uv run scripts/ontologies.py fetch --url URL --dest DIR
        download a source that isn't registered yet into a new, empty folder (the scratchpad,
        for the analysis); prints the file, its size, its sha256 and the date
    uv run scripts/ontologies.py fetch ID [--replace]
        download a registered source into data/ontologies/<id>/, a fresh folder
    uv run scripts/ontologies.py analyse FILE|ID [FILE|ID ...] [--ns NAMESPACE]
        count what the source holds, list its hierarchy's branches, and match each term's
        labels against docs/ontology/concepts.toml; prints a Markdown report
    uv run scripts/ontologies.py show FILE|ID TERM
        one term, named by local name or exact label: its fields, every chain of parents to the
        top, and its children, each with its label; for drilling into a source's hierarchy
    uv run scripts/ontologies.py compare A B
        compare two copies of one source (a repository's and an archive's) term by term: kind,
        label, parents, definition and an individual's type; exit 1 if they differ
    uv run scripts/ontologies.py extract ID [--scope SCOPE ...] [--run RUN]
        write data/ontologies/<id>/terms.toml for the chosen scope; with no --scope it uses
        the registry's scope. RUN is the run id for wasGeneratedBy. Classes and concepts become
        [[concept]], properties [[property]], and individuals (Keys' CMajor, Chord's min7)
        [[individual]], with their type and their values for the properties in scope
    uv run scripts/ontologies.py extract FILE --scope SCOPE [...]
        a dry run on a download that isn't registered yet: list the terms the scope selects,
        by kind and local name, and write nothing

A source file is RDF (.rdf, .owl, .ttl, …), a LinkML schema (.yaml, .yml), the format the SSSOM
spec publishes, or a MusicBrainz JSON dump (.tar.xz), which publishes no RDF. A LinkML schema is read into the same graph an RDF file gives: classes become
owl:Class, slots become properties named <default prefix>:<slot name>, enums become value lists,
and a URI the schema borrows from another vocabulary (class_uri, slot_uri) is kept as an
owl:equivalentClass or owl:equivalentProperty.

A MusicBrainz JSON dump is read in memory, and only its instrument entity is supported. Each
instrument becomes a skos:Concept at https://musicbrainz.org/instrument/<mbid>: its name the
prefLabel, its English aliases altLabels, its description the definition, its disambiguation a
scopeNote, its Wikidata link an exactMatch, and its `subtype` and `children` relations to other
instruments its broader concepts. The instrument types (Wind instrument, Family, …) become top
concepts at urn:uuid:<type id>, because MusicBrainz publishes no URL for them, and an instrument
with no instrument above it sits under its type. Annotations, tags, genres and ratings are
supplementary data under CC BY-NC-SA 3.0, not the CC0 core data, and are never read.

A scope is a list of these, and a term is in scope if any one selects it:
    all              every term the source defines
    classes          every class or concept
    properties       every property
    terms:A,B,…      the named terms, by local name, or by exact prefLabel when no local name matches
    branch:A         A (named the same way) and every term below it (subClassOf, subPropertyOf, skos:broader)
    not:A,B,…        leave out the named terms, whatever else selects them

The script re-runs itself with python -I before it parses anything, so a downloaded file can
never load code from the current folder.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import json
import re
import sys
import tarfile
import tomllib
import urllib.request
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

if not sys.flags.isolated:
    os.execv(sys.executable, [sys.executable, "-I", *sys.argv])

import yaml  # noqa: E402
from rdflib import OWL, RDF, RDFS, XSD, BNode, Graph, Literal, Namespace, URIRef  # noqa: E402
from rdflib.collection import Collection  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ONTOLOGIES = ROOT / "data/ontologies"
REGISTRY = ONTOLOGIES / "sources.toml"
CONCEPTS = ROOT / "docs/ontology/concepts.toml"

SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
DCT = Namespace("http://purl.org/dc/terms/")
DC = Namespace("http://purl.org/dc/elements/1.1/")
LINKML = Namespace("https://w3id.org/linkml/")
VANN = Namespace("http://purl.org/vocab/vann/")

REGISTRY_FIELDS = ("id", "name", "url", "licence", "version", "fetched", "format", "scope", "prefix")
LINKML_SUFFIXES = {".yaml", ".yml"}
MB_INSTRUMENT = "https://musicbrainz.org/instrument/"
MB_TYPE = "urn:uuid:"
CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"
FORMATS = {".rdf": "xml", ".rdfs": "xml", ".owl": "xml", ".xml": "xml", ".ttl": "turtle", ".nt": "nt", ".jsonld": "json-ld", ".n3": "n3"}
ACCEPT = "application/rdf+xml, text/turtle;q=0.9, application/ld+json;q=0.8, */*;q=0.1"

CLASS_TYPES = {OWL.Class, RDFS.Class}
PROPERTY_TYPES = {RDF.Property, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty,
                  OWL.FunctionalProperty, OWL.InverseFunctionalProperty, OWL.TransitiveProperty,
                  OWL.SymmetricProperty, OWL.AsymmetricProperty, OWL.ReflexiveProperty,
                  OWL.IrreflexiveProperty}
CHARACTERISTICS = {OWL.FunctionalProperty: "functional", OWL.InverseFunctionalProperty: "inverse-functional",
                   OWL.TransitiveProperty: "transitive", OWL.SymmetricProperty: "symmetric",
                   OWL.AsymmetricProperty: "asymmetric", OWL.ReflexiveProperty: "reflexive",
                   OWL.IrreflexiveProperty: "irreflexive"}
META_TYPES = CLASS_TYPES | PROPERTY_TYPES | {OWL.Ontology, SKOS.ConceptScheme, SKOS.Concept, OWL.Restriction}
LABELS = (SKOS.prefLabel, RDFS.label, DCT.title, DC.title)
DEFINITIONS = (SKOS.definition, RDFS.comment, DCT.description, DC.description)
STOPWORDS = {"a", "an", "the", "of", "has", "is", "in", "to", "and", "or", "for", "by", "with"}


# ── Registry ────────────────────────────────────────────────────────────────────────────────

def registry() -> list[dict]:
    if not REGISTRY.exists():
        return []
    return tomllib.loads(REGISTRY.read_text()).get("ontology", [])


def entry(source_id: str) -> dict:
    for e in registry():
        if e["id"] == source_id:
            return e
    sys.exit(f"{source_id}: not in {REGISTRY.relative_to(ROOT)}. Add its [[ontology]] entry first.")


def file_name(url: str) -> str:
    name = url.rstrip("/").rsplit("/", 1)[-1] or "source"
    return name if Path(name).suffix else name + ".rdf"


def local_file(e: dict) -> Path:
    return ONTOLOGIES / e["id"] / file_name(e["url"])


# ── Fetch ───────────────────────────────────────────────────────────────────────────────────

def download(url: str, dest: Path) -> Path:
    req = urllib.request.Request(url, headers={"Accept": ACCEPT, "User-Agent": "studio-ontologies/1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
        final = r.geturl()
    dest.mkdir(parents=True, exist_ok=True)
    path = dest / file_name(url)
    path.write_bytes(data)
    print(f"{url}" + (f" → {final}" if final != url else ""))
    print(f"wrote {path} ({len(data):,} bytes, sha256 {hashlib.sha256(data).hexdigest()[:16]}…) on {date.today()}")
    return path


def cmd_fetch(args) -> int:
    if args.url:
        dest = Path(args.dest).expanduser()
        if dest.exists() and any(dest.iterdir()):
            sys.exit(f"{dest} isn't empty. Downloads go in a new, empty folder.")
        download(args.url, dest)
        return 0
    if not args.id:
        sys.exit("Give a registered ID, or --url and --dest.")
    e = entry(args.id)
    dest = ONTOLOGIES / e["id"]
    if dest.exists() and any(dest.iterdir()) and not args.replace:
        sys.exit(f"{dest.relative_to(ROOT)} isn't empty. Pass --replace to download it again.")
    download(e["url"], dest)
    print(f"Set fetched = {date.today()} in the registry entry for {e['id']}.")
    return 0


# ── Parsing ─────────────────────────────────────────────────────────────────────────────────

def load_graph(paths: list[Path]) -> Graph:
    g = Graph()
    for p in paths:
        if p.suffix.lower() in LINKML_SUFFIXES:
            read_linkml(g, p)
        elif p.name.lower().endswith(".tar.xz"):
            read_musicbrainz(g, p)
        else:
            g.parse(p, format=FORMATS.get(p.suffix.lower()))
    return g


# Prefixes a LinkML schema may use without declaring them (they come from its default CURIE maps).
WELL_KNOWN = {"owl": str(OWL), "rdf": str(RDF), "rdfs": str(RDFS), "xsd": str(XSD),
              "skos": str(SKOS), "dcterms": str(DCT), "linkml": str(LINKML)}
# linkml:types ranges, as XSD datatypes.
LINKML_TYPES = {"string": XSD.string, "integer": XSD.integer, "boolean": XSD.boolean, "float": XSD.float,
                "double": XSD.double, "decimal": XSD.decimal, "date": XSD.date, "datetime": XSD.dateTime,
                "time": XSD.time, "uri": XSD.anyURI, "uriorcurie": XSD.anyURI, "ncname": XSD.NCName}


def camel(name: str) -> str:
    """LinkML's rule for class and enum names: "mapping set" → MappingSet, entity_type_enum → EntityTypeEnum."""
    return "".join(w[:1].upper() + w[1:] for w in re.split(r"[\s_]+", name) if w)


def read_linkml(g: Graph, path: Path) -> None:
    """Add a LinkML schema's classes, slots and enums to g, in the shape an OWL file gives."""
    d = yaml.safe_load(path.read_text())
    prefixes = {**WELL_KNOWN, **{k: (v if isinstance(v, str) else v["prefix_reference"])
                                 for k, v in (d.get("prefixes") or {}).items()}}
    for k, v in prefixes.items():
        g.bind(k, v)
    ns = prefixes[d["default_prefix"]] if d.get("default_prefix") in prefixes else d["id"]

    def expand(curie: str) -> URIRef:
        pre, _, local = curie.partition(":")
        return URIRef(prefixes[pre] + local) if local and pre in prefixes else URIRef(curie)

    onto = URIRef(d["id"])
    g.add((onto, RDF.type, OWL.Ontology))
    g.add((onto, DCT.title, Literal(d.get("title") or d.get("name") or d["id"])))
    if d.get("version"):
        g.add((onto, OWL.versionInfo, Literal(str(d["version"]))))
    if d.get("license"):
        g.add((onto, DCT.license, Literal(d["license"])))

    def describe(node, name, spec):
        g.add((node, RDFS.label, Literal(name)))
        if spec.get("description"):
            g.add((node, RDFS.comment, Literal(spec["description"].strip())))

    def value_list(values: list[str]) -> BNode:
        node = BNode()
        Collection(g, node, [Literal(v) for v in values])
        return node

    classes = {name: URIRef(ns + camel(name)) for name in d.get("classes") or {}}
    enums = {name: URIRef(ns + camel(name)) for name in d.get("enums") or {}}
    types = {name: expand(spec["uri"]) if (spec or {}).get("uri") else URIRef(ns + camel(name))
             for name, spec in (d.get("types") or {}).items()}
    for name, spec in (d.get("enums") or {}).items():
        spec = spec or {}
        g.add((enums[name], OWL.oneOf, value_list([str(v) for v in spec.get("permissible_values") or {}])))

    slots = dict(d.get("slots") or {})
    domains = defaultdict(set)
    for cname, spec in (d.get("classes") or {}).items():
        spec = spec or {}
        node = classes[cname]
        g.add((node, RDF.type, OWL.Class))
        describe(node, cname, spec)
        if spec.get("class_uri") and expand(spec["class_uri"]) != node:
            g.add((node, OWL.equivalentClass, expand(spec["class_uri"])))
        for parent in [spec.get("is_a"), *(spec.get("mixins") or [])]:
            if parent in classes:
                g.add((node, RDFS.subClassOf, classes[parent]))
        for sname in spec.get("slots") or []:
            domains[sname].add(node)
        for sname, sspec in (spec.get("attributes") or {}).items():
            slots.setdefault(sname, sspec or {})
            domains[sname].add(node)

    for sname, spec in slots.items():
        spec = spec or {}
        node = URIRef(ns + sname.replace(" ", "_"))
        g.add((node, RDF.type, RDF.Property))
        describe(node, sname, spec)
        if spec.get("slot_uri") and expand(spec["slot_uri"]) != node:
            g.add((node, OWL.equivalentProperty, expand(spec["slot_uri"])))
        if spec.get("is_a"):
            g.add((node, RDFS.subPropertyOf, URIRef(ns + spec["is_a"].replace(" ", "_"))))
        for c in domains.get(sname, ()):
            g.add((node, RDFS.domain, c))
        rng = spec.get("range") or d.get("default_range")
        target = classes.get(rng) or enums.get(rng) or types.get(rng) or LINKML_TYPES.get(rng)
        if target is not None:
            g.add((node, RDFS.range, target))
        for flag in ("required", "multivalued"):
            if spec.get(flag):
                g.add((node, LINKML[flag], Literal(True)))
        allowed = [a["equals_string"] for a in spec.get("any_of") or [] if "equals_string" in a]
        if allowed:
            g.add((node, LINKML.any_of, value_list(allowed)))


def read_musicbrainz(g: Graph, path: Path) -> None:
    """Add a MusicBrainz JSON dump's instruments to g as SKOS concepts. Reads the archive in memory."""
    with tarfile.open(path, "r:xz") as tf:
        names = tf.getnames()
        dumps = [n for n in names if n.startswith("mbdump/")]
        if dumps != ["mbdump/instrument"]:
            sys.exit(f"{path.name}: holds {dumps}; only the instrument dump is supported.")
        lines = tf.extractfile("mbdump/instrument").read().decode().splitlines()
        stamp = tf.extractfile("TIMESTAMP").read().decode().strip() if "TIMESTAMP" in names else ""
    g.bind("mbi", MB_INSTRUMENT)
    g.bind("mbtype", MB_TYPE)
    g.bind("wd", "http://www.wikidata.org/entity/")
    for ns, title in ((MB_INSTRUMENT, "MusicBrainz instruments"), (MB_TYPE, "MusicBrainz instrument types")):
        onto = URIRef(ns.rstrip("/:"))
        g.add((onto, RDF.type, OWL.Ontology))
        g.add((onto, DCT.title, Literal(title)))
        g.add((onto, DCT.license, Literal(CC0)))
        if stamp:
            g.add((onto, OWL.versionInfo, Literal(f"JSON dump of {stamp}")))
    for line in filter(None, lines):
        d = json.loads(line)
        node = URIRef(MB_INSTRUMENT + d["id"])
        g.add((node, RDF.type, SKOS.Concept))
        g.add((node, SKOS.prefLabel, Literal(d["name"])))
        if d.get("description"):
            g.add((node, SKOS.definition, Literal(d["description"])))
        if d.get("disambiguation"):
            g.add((node, SKOS.scopeNote, Literal(d["disambiguation"])))
        for a in d.get("aliases") or []:
            if a.get("locale") in (None, "en") and a["name"] != d["name"]:
                g.add((node, SKOS.altLabel, Literal(a["name"])))
        parents = set()
        for r in d.get("relations") or []:
            if r.get("target-type") == "instrument" and r["type"] in ("subtype", "children") \
                    and r["direction"] == "backward":
                parents.add(URIRef(MB_INSTRUMENT + r["instrument"]["id"]))
            elif r.get("target-type") == "url" and r["type"] == "wikidata":
                q = r["url"]["resource"].rstrip("/").rsplit("/", 1)[-1]
                g.add((node, SKOS.exactMatch, URIRef("http://www.wikidata.org/entity/" + q)))
        for p in parents - {node}:
            g.add((node, SKOS.broader, p))
        if not parents and d.get("type-id"):
            t = URIRef(MB_TYPE + d["type-id"])
            g.add((t, RDF.type, SKOS.Concept))
            g.add((t, SKOS.prefLabel, Literal(d["type"])))
            g.add((node, SKOS.broader, t))


def resolve(arg: str) -> Path:
    p = Path(arg).expanduser()
    if p.exists():
        return p
    path = local_file(entry(arg))
    if not path.exists():
        sys.exit(f"{arg}: {path.relative_to(ROOT)} doesn't exist. Run fetch first.")
    return path


def split(uri: str) -> tuple[str, str]:
    m = re.match(r"^(.*[#/:])([^#/:]*)$", uri)  # ':' for urn:uuid:<id>
    return (m.group(1), m.group(2)) if m else (uri, "")


def text(g: Graph, s, preds) -> str:
    """The English (or untagged) value of the first predicate that has one."""
    for p in preds:
        vals = [o for o in g.objects(s, p) if isinstance(o, Literal)]
        for v in vals:
            if v.language in (None, "en"):
                return " ".join(str(v).split())
        if vals:
            return " ".join(str(vals[0]).split())
    return ""


class Source:
    """The terms one or more files define, by namespace."""

    def __init__(self, g: Graph, namespaces: list[str] | None = None):
        self.g = g
        typed = {s for s in g.subjects(RDF.type, None) if isinstance(s, URIRef)}
        if namespaces:
            self.ns = namespaces
        else:
            counts = Counter(split(str(s))[0] for s in typed if (s, RDF.type, OWL.Ontology) not in g)
            # Each declared ontology's own namespace, so two files loaded together (SKOS and
            # SKOS-XL) both count. With no declaration, the namespace with the most terms.
            onts = [str(o).rstrip("#/:") for o in g.subjects(RDF.type, OWL.Ontology)]
            self.ns = sorted(n for n in counts if n.rstrip("#/:") in onts)
            if not self.ns and counts:
                self.ns = [counts.most_common(1)[0][0]]
            # A namespace under a chosen one counts too: Chord keeps its notes in chord/note/.
            self.ns = sorted({n for n in counts for m in self.ns if n == m or n.startswith(m.rstrip("#/") + "/")})
        # A default xmlns ("") doesn't count as a prefix: Timeline and Keys bind only that.
        bound = {str(n) for p, n in g.namespaces() if p}
        preferred = {str(o).rstrip("#/:"): str(v) for o in g.subjects(RDF.type, OWL.Ontology)
                     for v in g.objects(o, VANN.preferredNamespacePrefix)}
        for n in self.ns:
            if n not in bound:  # SKOS-XL binds no prefix for itself: skos-xl# → skosxl
                name = re.sub(r"\.(owl|rdfs?|ttl|n3)$", "", n.rstrip("#/").rsplit("/", 1)[-1].lower())
                g.bind(preferred.get(n.rstrip("#/:")) or re.sub(r"[^a-z0-9]", "", name), n, override=True)
        self.terms = sorted(s for s in typed if split(str(s))[0] in self.ns)
        self.kind = {t: self._kind(t) for t in self.terms}
        self.parents = {t: self._parents(t) for t in self.terms}

    def _kind(self, t) -> str:
        types = set(self.g.objects(t, RDF.type))
        if types & CLASS_TYPES:
            return "class"
        if types & PROPERTY_TYPES:
            return "property"
        if SKOS.Concept in types:
            return "concept"
        if SKOS.ConceptScheme in types:
            return "scheme"
        if OWL.Ontology in types:
            return "ontology"
        return "individual"

    def _parents(self, t) -> list:
        preds = {"class": [RDFS.subClassOf], "property": [RDFS.subPropertyOf],
                 "concept": [SKOS.broader]}.get(self.kind[t], [])
        return sorted({o for p in preds for o in self.g.objects(t, p) if isinstance(o, URIRef) and o != t})

    def curie(self, uri) -> str:
        ns, name = split(str(uri))
        for prefix, n in self.g.namespaces():
            if str(n) == ns and prefix:
                return f"{prefix}:{name}"
        return str(uri)

    def depth(self, t, seen=()) -> int:
        inside = [p for p in self.parents[t] if p in self.kind and p not in seen]
        return 1 + max((self.depth(p, (*seen, t)) for p in inside), default=0)

    def children(self) -> dict:
        kids = defaultdict(list)
        for t in self.terms:
            for p in self.parents[t]:
                kids[p].append(t)
        return kids

    def below(self, root) -> set:
        kids, out, todo = self.children(), set(), [root]
        while todo:
            t = todo.pop()
            if t not in out:
                out.add(t)
                todo.extend(kids.get(t, []))
        return out


# ── Analyse ─────────────────────────────────────────────────────────────────────────────────

def words(s: str) -> list[str]:
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", s)
    return [w for w in re.split(r"[^a-z0-9]+", s.lower()) if w]


def tim_terms() -> list[tuple[str, str, str]]:
    """(concept id, the label as written, which field) for every label and alt in concepts.toml."""
    out = []
    for c in tomllib.loads(CONCEPTS.read_text())["concept"]:
        out.append((c["id"], c["label"], "label"))
        out.extend((c["id"], a, "alt") for a in c.get("alt", []))
    return out


def matches(labels: list[str], tim) -> tuple[list[str], list[str]]:
    """Exact label matches, and shared-word matches, against Tim's labels."""
    exact, shared = [], []
    keys = [" ".join(words(x)) for x in labels if x]
    kw = {w for k in keys for w in k.split()} - STOPWORDS
    for cid, lab, field in tim:
        lk = " ".join(words(lab))
        if lk in keys:
            exact.append(f"`{cid}` ({field} “{lab}”)")
        elif kw & (set(lk.split()) - STOPWORDS):
            shared.append(f"`{cid}` ({field} “{lab}”)")
    return exact, shared


def cmd_analyse(args) -> int:
    paths = [resolve(a) for a in args.sources]
    g = load_graph(paths)
    src = Source(g, args.ns)
    tim = tim_terms()
    out = [f"# Analysis of {', '.join(p.name for p in paths)}", ""]
    out.append(f"{len(g):,} triples. Term namespaces: {', '.join(f'`{n}`' for n in src.ns)}.")
    for o in g.subjects(RDF.type, OWL.Ontology):
        meta = {k: text(g, o, [p]) for k, p in (("title", DCT.title), ("version", OWL.versionInfo),
                                                  ("modified", DCT.modified), ("rights", DCT.rights),
                                                  ("license", DCT.license), ("creator", DCT.creator))}
        meta = {k: v for k, v in meta.items() if v}
        out.append(f"Ontology `{o}`: " + "; ".join(f"{k} {v}" for k, v in meta.items()) + ".")
    out += ["", "## Counts", "", "| Kind | Count | Deepest chain |", "|---|---|---|"]
    by_kind = Counter(src.kind.values())
    for k in ("class", "property", "concept", "scheme", "individual", "ontology"):
        if by_kind[k]:
            deep = max((src.depth(t) for t in src.terms if src.kind[t] == k), default=0)
            out.append(f"| {k} | {by_kind[k]} | {deep if k in ('class', 'property', 'concept') else ''} |")
    lists = [*g.subjects(OWL.oneOf, None), *g.subjects(LINKML.any_of, None)]
    out.append(f"| value list (owl:oneOf, LinkML any_of) | {len(lists)} | |")
    chars = Counter(CHARACTERISTICS[c] for t in src.terms for c in g.objects(t, RDF.type) if c in CHARACTERISTICS)
    if chars:
        out += ["", "Property characteristics: " + ", ".join(f"{v} {k}" for k, v in chars.most_common()) + "."]

    out += ["", "## Branches", "", "Each root and the terms below it, by subClassOf, subPropertyOf or "
            "skos:broader inside the source. A parent outside the source is shown after the root.", ""]
    kids = src.children()

    def tree(t, indent, path=()):
        label = text(g, t, LABELS)
        named = f" “{label}”" if label and words(label) != words(split(str(t))[1]) else ""
        out.append(f"{'  ' * indent}- {src.curie(t)}{named} ({src.kind[t]})")
        for c in sorted(kids.get(t, [])):
            if c in path:  # a cycle in the source: show it once, don't recurse
                out.append(f"{'  ' * (indent + 1)}- {src.curie(c)} (cycle)")
            else:
                tree(c, indent + 1, (*path, t))

    for t in src.terms:
        inside = [p for p in src.parents[t] if p in src.kind]
        if not inside and src.kind[t] in ("class", "property", "concept"):
            outside = [src.curie(p) for p in src.parents[t]]
            if kids.get(t) or outside:
                root_line = len(out)
                tree(t, 0)
                if outside:
                    out[root_line] += f" ⊂ {', '.join(outside)}"
    leaves = [src.curie(t) for t in src.terms if src.kind[t] in ("class", "property", "concept")
              and not src.parents[t] and not kids.get(t)]
    out += ["", f"Terms with no parent and no children ({len(leaves)}): {', '.join(leaves)}."]

    out += ["", "## Terms", "", "Exact is a label that matches one of Tim's labels or alt labels in "
            "concepts.toml. Shared word is a label with a word in common with one of them, which is "
            "where a collision is most likely.", "",
            "| Term | Kind | Label | Parent | Definition | Exact | Shared word |", "|---|---|---|---|---|---|---|"]
    for t in src.terms:
        label = text(g, t, LABELS)
        labels = [label, split(str(t))[1], *[str(o) for o in g.objects(t, SKOS.altLabel)]]
        exact, shared = matches(labels, tim)
        definition = text(g, t, DEFINITIONS)
        if len(definition) > 140:
            definition = definition[:137] + "…"
        out.append(f"| {src.curie(t)} | {src.kind[t]} | {label} | {', '.join(src.curie(p) for p in src.parents[t])} "
                   f"| {definition.replace('|', '/')} | {'; '.join(exact)} | {'; '.join(shared)} |")
    in_ns_used = Counter(src.curie(p) for _, p, _ in g if split(str(p))[0] in src.ns)
    out += ["", f"{sum(1 for t in src.terms if any(matches([text(g, t, LABELS), split(str(t))[1]], tim)))} of "
            f"{len(src.terms)} terms have an exact or shared-word match. "
            f"The source uses {len(in_ns_used)} of its own properties on its own terms."]
    print("\n".join(out))
    return 0


def cmd_show(args) -> int:
    g = load_graph([resolve(args.source)])
    src = Source(g)
    t = term_named(src, args.term, f"show {args.term!r}")

    def name(u) -> str:
        label = text(g, u, LABELS)
        return f"{src.curie(u)} “{label}”" if label and words(label) != words(split(str(u))[1]) else src.curie(u)

    print(f"{name(t)} ({src.kind[t]})")
    print(f"  uri: {t}")
    if src.kind[t] == "individual":
        print(f"  type: {', '.join(sorted(name(o) for o in g.objects(t, RDF.type) if isinstance(o, URIRef))) or 'none'}")
    for p in sorted({p for _, p, _ in g.triples((t, None, None))} - {RDF.type}, key=str):
        vals = sorted(str(o) if isinstance(o, Literal) else name(o) for o in g.objects(t, p) if not isinstance(o, BNode))
        if vals and p not in (SKOS.broader, RDFS.subClassOf, RDFS.subPropertyOf):
            print(f"  {src.curie(p)}: {'; '.join(v if len(v) <= 300 else v[:297] + '…' for v in vals)}")

    def chains(u, seen=()) -> list[list]:
        ps = [p for p in src.parents.get(u, []) if p not in seen]
        return [[u]] if not ps else [[u, *c] for p in ps for c in chains(p, (*seen, u))]

    print("  parents, each chain to the top:" if src.parents.get(t) else "  parents: none")
    for c in chains(t):
        if len(c) > 1:
            print("    " + " ⊂ ".join(name(u) for u in c[1:]))
    kids = sorted(src.children().get(t, []), key=lambda u: text(g, u, LABELS).lower())
    print(f"  children ({len(kids)}): " + (", ".join(name(u) for u in kids) or "none"))
    return 0


# ── Extract ─────────────────────────────────────────────────────────────────────────────────

def term_named(src: Source, name: str, s: str):
    """The term with this local name, or else the one term with this exact label."""
    for t in src.terms:
        if split(str(t))[1] == name:
            return t
    labelled = [t for t in src.terms if text(src.g, t, LABELS) == name]
    if len(labelled) == 1:
        return labelled[0]
    if labelled:
        sys.exit(f"{s}: {name!r} labels {len(labelled)} terms; name one by its local name: "
                 + ", ".join(split(str(t))[1] for t in labelled))
    sys.exit(f"{s}: the source defines no term {name!r}")


def in_scope(src: Source, scope: list[str]) -> set:
    def find(name: str, s: str):
        return term_named(src, name, f"scope {s!r}")

    chosen, left_out = set(), set()
    for s in scope:
        kind, _, arg = s.partition(":")
        if kind == "not":
            for name in filter(None, (n.strip() for n in arg.split(","))):
                left_out.add(find(name, s))
        elif s == "all":
            chosen |= set(src.terms)
        elif s == "classes":
            chosen |= {t for t in src.terms if src.kind[t] in ("class", "concept")}
        elif s == "properties":
            chosen |= {t for t in src.terms if src.kind[t] == "property"}
        elif kind in ("terms", "branch"):
            for name in filter(None, (n.strip() for n in arg.split(","))):
                t = find(name, s)
                chosen |= src.below(t) if kind == "branch" else {t}
        else:
            sys.exit(f"unknown scope {s!r}. Use all, classes, properties, terms:A,B, branch:A or not:A,B.")
    return chosen - left_out


def allowed_values(g: Graph, t) -> list[str]:
    """The values a property allows: its range's owl:oneOf list, or a LinkML any_of list."""
    out = []
    for node in [*g.objects(t, RDFS.range), *g.objects(t, LINKML.any_of)]:
        for lst in g.objects(node, OWL.oneOf):
            out += [str(v) for v in Collection(g, lst)]
        if (node, RDF.first, None) in g:
            out += [str(v) for v in Collection(g, node)]
    return out


def toml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def toml_list(xs) -> str:
    return "[" + ", ".join(toml_str(str(x)) for x in xs) + "]"


def dry_run(path: Path, scope: list[str]) -> int:
    """List what a scope selects from an unregistered download, and write nothing."""
    src = Source(load_graph([path]))
    chosen = sorted(in_scope(src, scope), key=lambda t: (src.kind[t], split(str(t))[1]))
    by_kind = Counter(src.kind[t] for t in chosen)
    print(f"{path.name}: scope {scope} selects {len(chosen)} of {len(src.terms)} terms "
          f"({', '.join(f'{n} {k}' for k, n in by_kind.most_common())}). Nothing written.")
    for k in by_kind:
        names = []
        for t in (t for t in chosen if src.kind[t] == k):
            name, label = split(str(t))[1], text(src.g, t, LABELS)
            names.append(f"{name} “{label}”" if label and words(label) != words(name) else name)
        print(f"{k}: {', '.join(names)}")
    return 0


def individual(g: Graph, t, chosen: set) -> list[str]:
    """One [[individual]]: its type, and its values for the properties in scope. A value that is
    an anonymous node (Chord's interval formulas) is left out: only named terms and literals."""
    lines = ["", "[[individual]]", f"uri = {toml_str(t)}",
             f"prefLabel = {toml_str(text(g, t, LABELS) or split(str(t))[1])}"]
    if d := text(g, t, (SKOS.definition, RDFS.comment, DCT.description)):
        lines.append(f"definition = {toml_str(d)}")
    if types := sorted(o for o in g.objects(t, RDF.type) if isinstance(o, URIRef) and o != OWL.NamedIndividual):
        lines.append(f"type = {toml_list(types)}")
    vals = {}
    preds = sorted({p for p in g.predicates(t, None) if p in chosen}, key=str)
    names = Counter(split(str(p))[1] for p in preds)
    for p in preds:
        if v := sorted(str(o) for o in g.objects(t, p) if not isinstance(o, BNode)):
            # Key by local name, or by the full URI when two properties share one.
            vals[split(str(p))[1] if names[split(str(p))[1]] == 1 else str(p)] = v
    if vals:
        lines.append("properties = { " + ", ".join(f"{toml_str(k)} = {toml_list(v)}" for k, v in vals.items()) + " }")
    return lines


def cmd_extract(args) -> int:
    if Path(args.id).expanduser().is_file():
        if not args.scope:
            sys.exit("A dry run on a file needs --scope.")
        return dry_run(Path(args.id).expanduser(), args.scope)
    e = entry(args.id)
    path = local_file(e)
    if not path.exists():
        sys.exit(f"{path.relative_to(ROOT)} doesn't exist. Run fetch first.")
    scope = args.scope or e.get("scope") or []
    if not scope:
        sys.exit(f"{e['id']}: no scope. Give --scope, or set scope in the registry entry.")
    g = load_graph([path])
    src = Source(g)
    chosen = sorted(in_scope(src, scope))
    run = args.run or f"run:ontology-import/{date.today()}-{e['id']}"
    rel = path.relative_to(ROOT)
    lines = [
        f"# {e['name']}: the terms in scope, extracted from {path.name} by",
        f"# `uv run scripts/ontologies.py extract {e['id']}`. Don't edit by hand: change the scope in",
        "# data/ontologies/sources.toml and extract again.",
        f"# Licence: {e['licence']}",
        *(["# See NOTICE in this folder."] if (ONTOLOGIES / e["id"] / "NOTICE").exists() else []),
        "",
        f"id = {toml_str(e['id'])}",
        f"prefix = {toml_str(e.get('prefix', ''))}",
        f"namespace = {toml_list(src.ns)}",
        f"scope = {toml_list(scope)}",
        "",
        "[provenance]",
        f"wasDerivedFrom = {toml_str(e['url'])}",
        f"used = {toml_list([rel])}",
        f"generatedAtTime = {datetime.now().replace(microsecond=0).isoformat()}",
        'wasAttributedTo = "agent:ontology-import"',
        'actedOnBehalfOf = "Tim"',
        f"wasGeneratedBy = {toml_str(run)}",
    ]
    for t in chosen:
        k = src.kind[t]
        if k == "individual":
            lines += individual(g, t, set(chosen))
            continue
        if k not in ("class", "concept", "property"):
            continue
        table = "property" if k == "property" else "concept"
        lines += ["", f"[[{table}]]", f"uri = {toml_str(t)}", f"prefLabel = {toml_str(text(g, t, LABELS) or split(str(t))[1])}"]
        if d := text(g, t, (SKOS.definition, RDFS.comment, DCT.description)):
            lines.append(f"definition = {toml_str(d)}")
        if notes := [str(o) for o in g.objects(t, SKOS.scopeNote) if getattr(o, "language", None) in (None, "en")]:
            lines.append(f"scopeNote = {toml_list(notes)}")
        if alts := sorted(str(o) for o in g.objects(t, SKOS.altLabel) if getattr(o, "language", None) in (None, "en")):
            lines.append(f"altLabel = {toml_list(alts)}")
        parents = src.parents[t]
        if parents:
            lines.append(f"{'subPropertyOf' if k == 'property' else 'broader'} = {toml_list(parents)}")
        if k == "property":
            for field, pred in (("domain", RDFS.domain), ("range", RDFS.range), ("inverseOf", OWL.inverseOf)):
                vals = sorted(o for o in g.objects(t, pred) if isinstance(o, URIRef))
                if vals:
                    lines.append(f"{field} = {toml_list(vals)}")
            chars = sorted(CHARACTERISTICS[c] for c in g.objects(t, RDF.type) if c in CHARACTERISTICS)
            if chars:
                lines.append(f"characteristics = {toml_list(chars)}")
            for field in ("required", "multivalued"):
                if g.value(t, LINKML[field]) is not None:
                    lines.append(f"{field} = true")
            if values := allowed_values(g, t):
                lines.append(f"values = {toml_list(values)}")
        equiv = OWL.equivalentProperty if k == "property" else OWL.equivalentClass
        if same := sorted(o for o in g.objects(t, equiv) if isinstance(o, URIRef)):
            lines.append(f"{'equivalentProperty' if k == 'property' else 'equivalentClass'} = {toml_list(same)}")
        if same := sorted(o for o in g.objects(t, SKOS.exactMatch) if isinstance(o, URIRef) and k == "concept"):
            lines.append(f"exactMatch = {toml_list(same)}")
        disjoint = sorted(o for o in g.objects(t, OWL.disjointWith) if isinstance(o, URIRef))
        if disjoint:
            lines.append(f"disjointWith = {toml_list(disjoint)}")
    out = ONTOLOGIES / e["id"] / "terms.toml"
    out.write_text("\n".join(lines) + "\n")
    tomllib.loads(out.read_text())  # the file must parse
    n = Counter({"property": "property", "individual": "individual"}.get(src.kind[t], "concept") for t in chosen
                if src.kind[t] in ("class", "concept", "property", "individual"))
    print(f"wrote {out.relative_to(ROOT)}: {n['concept']} concepts, {n['property']} properties, "
          f"{n['individual']} individuals, scope {scope}")
    return 0


def cmd_list(_args) -> int:
    for e in registry():
        missing = [f for f in REGISTRY_FIELDS if f not in e]
        print(f"{e['id']:<12} {e.get('version', '?'):<12} fetched {e.get('fetched', '?')}  {e.get('name', '')}"
              + (f"  (missing: {', '.join(missing)})" if missing else ""))
    return 0


def cmd_compare(args) -> int:
    """Two copies of one source, term by term: kind, label, parents, definition and, for an
    individual, its type. Exit 1 if they differ."""
    def rows(path: Path) -> dict:
        g = load_graph([resolve(path)])
        src = Source(g)
        out = {}
        for t in src.terms:
            if src.kind[t] == "ontology":
                continue
            types = sorted(str(o) for o in g.objects(t, RDF.type) if isinstance(o, URIRef)) if src.kind[t] == "individual" else []
            out[str(t)] = {"kind": src.kind[t], "label": text(g, t, LABELS), "parents": [str(p) for p in src.parents[t]],
                           "definition": " ".join(text(g, t, DEFINITIONS).split()), "type": types}
        return out
    a, b = rows(args.a), rows(args.b)
    only_a, only_b = sorted(a.keys() - b.keys()), sorted(b.keys() - a.keys())
    changed = {t: [f for f in a[t] if a[t][f] != b[t][f]] for t in sorted(a.keys() & b.keys())}
    changed = {t: fs for t, fs in changed.items() if fs}
    print(f"{len(a)} terms in {args.a}, {len(b)} in {args.b}; {len(a.keys() & b.keys()) - len(changed)} the same")
    for t in only_a:
        print(f"  only in the first: {t}")
    for t in only_b:
        print(f"  only in the second: {t}")
    for t, fs in changed.items():
        for f in fs:
            print(f"  {t} {f}:\n    first:  {str(a[t][f])[:200]}\n    second: {str(b[t][f])[:200]}")
    return 1 if only_a or only_b or changed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    f = sub.add_parser("fetch")
    f.add_argument("id", nargs="?")
    f.add_argument("--url")
    f.add_argument("--dest")
    f.add_argument("--replace", action="store_true")
    a = sub.add_parser("analyse")
    a.add_argument("sources", nargs="+")
    a.add_argument("--ns", action="append", help="a term namespace, if the guess is wrong")
    sh = sub.add_parser("show")
    sh.add_argument("source")
    sh.add_argument("term")
    c = sub.add_parser("compare")
    c.add_argument("a")
    c.add_argument("b")
    x = sub.add_parser("extract")
    x.add_argument("id")
    x.add_argument("--scope", action="append")
    x.add_argument("--run")
    args = ap.parse_args()
    if args.cmd == "fetch" and args.url and not args.dest:
        ap.error("--url needs --dest")
    return {"list": cmd_list, "fetch": cmd_fetch, "analyse": cmd_analyse, "extract": cmd_extract, "show": cmd_show,
            "compare": cmd_compare}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
